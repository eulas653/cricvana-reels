"""Send the finished reel, its thumbnail and ready-to-copy title/description/hashtags to Telegram."""
import json, os, sys, requests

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
    with open("video/out/reel.mp4", "rb") as v, open("video/out/thumb.jpg", "rb") as t:
        call("sendVideo", data={"chat_id": CHAT, "supports_streaming": "true", "width": 1080, "height": 1920,
                                "caption": caption}, files={"video": v, "thumbnail": t})
    print("sent to telegram")


def notify(text):
    try: call("sendMessage", data={"chat_id": CHAT, "text": text})
    except Exception as e: print("notify failed", e)


if __name__ == "__main__":
    if len(sys.argv) > 1: notify(" ".join(sys.argv[1:]))
    else: main()
