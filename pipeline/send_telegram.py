"""Send the finished reel, its thumbnail and ready-to-copy title/description/hashtags to Telegram."""
import json, os, subprocess, sys, requests

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]; CHAT = os.environ["TELEGRAM_CHAT_ID"]
API = f"https://api.telegram.org/bot{TOKEN}"


def call(method, **kw):
    r = requests.post(f"{API}/{method}", timeout=300, **kw)
    if not r.ok: print(method, r.status_code, r.text[:300])
    r.raise_for_status(); return r.json()


def main():
    s = json.load(open("build/script.json")); m = json.load(open("build/match.json"))
    # one message, ready to post: video + full caption (like the Cricvana Poster posts)
    caption = f"{s['description'].strip()}\n\n{' '.join(s['hashtags'][:4])}\n\nPhoto: Cricbuzz"
    if len(caption) > 1024:  # Telegram caption limit
        caption = f"{s['description'].strip()[:1024 - 80].rsplit(' ', 1)[0]}…\n\n{' '.join(s['hashtags'][:4])}\n\nPhoto: Cricbuzz"
    path = "video/out/reel.mp4"
    # 6 Dec: Bot API upload limit is 50 MB (5 Dec reel failed 413). Re-encode to fit ~46 MB if needed.
    size = os.path.getsize(path)
    if size > 48_000_000:
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).decode().strip())
        vk = max(1500, int(46_000_000 * 8 / dur / 1000) - 192)
        subprocess.run(["ffmpeg", "-y", "-i", path, "-c:v", "libx264", "-preset", "slow", "-b:v", f"{vk}k", "-maxrate", f"{vk}k",
                        "-bufsize", f"{2*vk}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                        "video/out/reel_tg.mp4"], check=True)
        path = "video/out/reel_tg.mp4"; print("compressed", size, "->", os.path.getsize(path))
    with open(path, "rb") as v, open("video/out/thumb.jpg", "rb") as t:
        call("sendVideo", data={"chat_id": CHAT, "supports_streaming": "true", "width": 1080, "height": 1920,
                                "caption": caption}, files={"video": v, "thumbnail": t})
    print("sent to telegram")


def notify(text):
    try: call("sendMessage", data={"chat_id": CHAT, "text": text})
    except Exception as e: print("notify failed", e)


if __name__ == "__main__":
    if len(sys.argv) > 1: notify(" ".join(sys.argv[1:]))
    else: main()
