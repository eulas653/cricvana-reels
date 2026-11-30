"""Hindi voice-over with edge-tts (Microsoft neural voices, free, no GPU) + word timings for captions."""
import asyncio, json, os, subprocess, edge_tts

VOICE = os.environ.get("TTS_VOICE", "hi-IN-MadhurNeural")
RATE = os.environ.get("TTS_RATE", "+10%")
PITCH = os.environ.get("TTS_PITCH", "+0Hz")


async def speak(text, path):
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
    s = json.load(open("build/script.json"))
    os.makedirs("video/public/voice", exist_ok=True)
    timeline = []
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
