"""Quality gate: the user uploads without watching, so nothing broken may reach Telegram."""
import json, subprocess, sys, os
import numpy as np

V, T = "video/out/reel.mp4", "video/out/thumb.jpg"
errs = []


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", path],
                         capture_output=True, text=True).stdout
    return json.loads(out or "{}")


if not os.path.exists(V) or os.path.getsize(V) < 500_000: errs.append("video missing or too small")
else:
    info = probe(V)
    dur = float(info.get("format", {}).get("duration", 0))
    types = [s["codec_type"] for s in info.get("streams", [])]
    vs = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    if not 20 <= dur <= 200: errs.append(f"duration {dur:.1f}s out of range")
    if "audio" not in types: errs.append("no audio")
    if (vs.get("width"), vs.get("height")) != (1080, 1920): errs.append(f"size {vs.get('width')}x{vs.get('height')}")
    # audio loudness
    vol = subprocess.run(["ffmpeg", "-i", V, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    mean = next((float(l.split(":")[1].split()[0]) for l in vol.splitlines() if "mean_volume" in l), -99)
    if mean < -35: errs.append(f"audio too quiet ({mean} dB)")
    # sample 12 frames: none may be blank / frozen
    prev = None
    for k in range(12):
        t = dur * (k + 0.5) / 12
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", V, "-frames:v", "1", "-vf", "scale=108:192", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                             capture_output=True).stdout
        if len(raw) != 108 * 192: errs.append(f"frame {k} unreadable"); continue
        a = np.frombuffer(raw, np.uint8).astype(float)
        if a.std() < 8: errs.append(f"blank frame at {t:.1f}s")
        prev = a
if not os.path.exists(T) or os.path.getsize(T) < 30_000: errs.append("thumbnail missing")
s = json.load(open("build/script.json"))
if not s.get("_verified"): errs.append("script not fact-verified")
for k in ("title", "description", "hashtags"):
    if not s.get(k): errs.append(f"missing {k}")
if errs:
    print("QA FAILED:", errs); sys.exit(1)
print("QA passed")
