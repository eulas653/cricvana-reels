"""Send the finished reel, its thumbnail and ready-to-copy title/description/hashtags to Telegram."""
import json, os, sys, requests, html

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]; CHAT = os.environ["TELEGRAM_CHAT_ID"]
API = f"https://api.telegram.org/bot{TOKEN}"


def call(method, **kw):
    r = requests.post(f"{API}/{method}", timeout=300, **kw)
    if not r.ok: print(method, r.status_code, r.text[:300])
    r.raise_for_status(); return r.json()


def main():
    s = json.load(open("build/script.json")); m = json.load(open("build/match.json"))
    head = f"🏏 {m['team1']} vs {m['team2']} • {m['desc']}"
    with open("video/out/thumb.jpg", "rb") as t:
        call("sendPhoto", data={"chat_id": CHAT, "caption": f"🖼 Thumbnail / Cover\n{head}"}, files={"photo": t})
    with open("video/out/reel.mp4", "rb") as v, open("video/out/thumb.jpg", "rb") as t:
        call("sendVideo", data={"chat_id": CHAT, "supports_streaming": "true", "width": 1080, "height": 1920,
                                "caption": f"🎬 Reel ready • {head}"}, files={"video": v, "thumbnail": t})
    # each part as its own message, wrapped in <code> so one tap copies it
    parts = [("📌 TITLE", s["title"]), ("📝 DESCRIPTION", s["description"]), ("#️⃣ HASHTAGS", " ".join(s["hashtags"]))]
    for label, text in parts:
        call("sendMessage", data={"chat_id": CHAT, "parse_mode": "HTML", "text": f"<b>{label}</b>\n<code>{html.escape(text)}</code>"})
    credit = "📸 Photos: Cricbuzz"
    call("sendMessage", data={"chat_id": CHAT, "parse_mode": "HTML", "text": f"<b>📸 PHOTO CREDIT</b>\n<code>{credit}</code>"})
    full = f"{s['title']}\n\n{s['description']}\n\n{credit}\n\n{' '.join(s['hashtags'])}"
    call("sendMessage", data={"chat_id": CHAT, "parse_mode": "HTML", "text": f"<b>✅ FULL CAPTION (copy-paste)</b>\n<code>{html.escape(full)}</code>"})
    print("sent to telegram")


def notify(text):
    try: call("sendMessage", data={"chat_id": CHAT, "text": text})
    except Exception as e: print("notify failed", e)


if __name__ == "__main__":
    if len(sys.argv) > 1: notify(" ".join(sys.argv[1:]))
    else: main()
