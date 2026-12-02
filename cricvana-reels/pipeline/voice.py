"""Hindi voice-over with edge-tts (Microsoft neural voices, free, no GPU) + word timings for captions."""
import asyncio, json, os, subprocess, edge_tts

VOICE = os.environ.get("TTS_VOICE", "hi-IN-MadhurNeural")
RATE = os.environ.get("TTS_RATE", "+10%")
PITCH = os.environ.get("TTS_PITCH", "+0Hz")


EL_KEY = os.environ.get("ELEVENLABS_API_KEY")
EL_VOICE = os.environ.get("ELEVENLABS_VOICE_ID") or "pNInz6obpgDQGcFmaJgB"
EL_MODEL = os.environ.get("ELEVENLABS_MODEL") or "eleven_multilingual_v2"


def speak_eleven(text, path):
    """Human-sounding voice via ElevenLabs, with character timings turned into word timings for captions."""
    import base64, requests
    r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{EL_VOICE}/with-timestamps?output_format=mp3_44100_128",
                      headers={"xi-api-key": EL_KEY}, timeout=120,
                      json={"text": text, "model_id": EL_MODEL, "language_code": "hi",
                            "voice_settings": {"stability": 0.4, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True}})
    r.raise_for_status()
    j = r.json()
    open(path, "wb").write(base64.b64decode(j["audio_base64"]))
    a = j["alignment"]; words, cur, st, en = [], "", None, None
    for ch, t0, t1 in zip(a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]):
        if ch.isspace():
            if cur: words.append(dict(t=round(st, 3), d=round(en - st, 3), w=cur))
            cur, st = "", None
        else:
            if st is None: st = t0
            cur += ch; en = t1
    if cur: words.append(dict(t=round(st, 3), d=round(en - st, 3), w=cur))
    return words


def eleven_credits_left():
    import requests
    try:
        j = requests.get("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": EL_KEY}, timeout=20).json()
        return j["character_limit"] - j["character_count"]
    except Exception as e:
        print("credit check failed:", e); return 0


async def speak(text, path):
    if EL_KEY:
        try:
            return speak_eleven(text, path)
        except Exception as e:
            print("elevenlabs failed, falling back to edge-tts:", e)
    from omni import overs_spoken
    text = overs_spoken(text)
    c = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
    words = []
    with open(path, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append(dict(t=round(ch["offset"] / 1e7, 3), d=round(ch["duration"] / 1e7, 3), w=ch["text"]))
    return words


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout
    return float(out.strip())


async def main():
    global EL_KEY
    s = json.load(open("build/script.json"))
    if EL_KEY:
        need = sum(len(sc["narration"]) for sc in s["scenes"]) + 100
        left = eleven_credits_left()
        print(f"elevenlabs credits left {left}, reel needs {need}")
        if left < need:   # never run out mid-reel: whole reel falls back to edge-tts so the voice stays consistent
            print("not enough ElevenLabs credits, using edge-tts for this reel"); EL_KEY = None
    os.makedirs("video/public/voice", exist_ok=True)
    timeline = []
    # 1) cloned narrator (OmniVoice). Whole reel or nothing, so the voice never switches mid-video.
    if os.environ.get("NARRATOR", "omni") == "omni" and os.path.exists("voice/NARRATOR_VOICE_ref.wav"):
        try:
            import time
            from omni import speak_omni
            t0 = time.time()
            for i, sc in enumerate(s["scenes"]):
                if time.time() - t0 > 100 * 60: raise RuntimeError("narrator too slow, over 100 min")
                p = f"video/public/voice/s{i}.mp3"
                for attempt in range(2):
                    try:
                        words = speak_omni(sc["narration"], p); break
                    except Exception as e:
                        print("omnivoice retry", i, e)
                        if attempt == 1: raise
                timeline.append(dict(file=f"voice/s{i}.mp3", dur=duration(p), words=words))
                print(f"scene {i} {sc['type']}: {timeline[-1]['dur']:.1f}s (narrator)")
        except Exception as e:
            print("OmniVoice failed, falling back to edge-tts for the whole reel:", e); timeline = []
    if timeline:
        json.dump(timeline, open("build/timeline.json", "w"), ensure_ascii=False)
        print("total voice", round(sum(t["dur"] for t in timeline), 1), "s"); return
    for i, sc in enumerate(s["scenes"]):
        p = f"video/public/voice/s{i}.mp3"
        for attempt in range(3):
            try:
                words = await speak(sc["narration"], p); break
            except Exception as e:
                print("tts retry", i, e); await asyncio.sleep(3)
        # trim edge silence so scenes flow without gaps
        lead = words[0]["t"] - 0.05 if words else 0
        tmp = p.replace(".mp3", "_t.mp3")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(max(0, lead)), "-i", p,
                        "-af", "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,loudnorm=I=-14:TP=-1.5",
                        "-ar", "44100", "-b:a", "192k", tmp], check=True)
        os.replace(tmp, p)
        for w in words: w["t"] = round(w["t"] - max(0, lead), 3)
        timeline.append(dict(file=f"voice/s{i}.mp3", dur=duration(p), words=words))
        print(f"scene {i} {sc['type']}: {timeline[-1]['dur']:.1f}s")
    json.dump(timeline, open("build/timeline.json", "w"), ensure_ascii=False)
    print("total voice", round(sum(t["dur"] for t in timeline), 1), "s")

asyncio.run(main())
