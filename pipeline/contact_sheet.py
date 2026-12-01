"""QA contact sheet: 2 frames per scene (start+0.7s, middle) tiled into qa/contact.jpg, committed so the daily check can look for overlapping text/elements."""
import json, os, subprocess
tl = json.load(open("build/timeline.json")); PAD = 0.12
os.makedirs("qa", exist_ok=True); os.makedirs("build/cs", exist_ok=True)
t0, k = 0.0, 0
for sc in tl:
    d = sc["dur"] + PAD
    for t in (t0 + 0.7, t0 + d / 2):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", "video/out/reel.mp4", "-frames:v", "1",
                        "-vf", "scale=270:480", f"build/cs/{k:03d}.jpg"], check=True); k += 1
    t0 += d
cols = 8
subprocess.run(["ffmpeg", "-y", "-v", "error", "-pattern_type", "glob", "-i", "build/cs/*.jpg",
                "-vf", f"tile={cols}x{(k + cols - 1) // cols}:padding=4:color=white", "-frames:v", "1", "-q:v", "3", "qa/contact.jpg"], check=True)
print("contact sheet", k, "frames")
