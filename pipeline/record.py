"""After a successful send: remember the match, title, hook and images so nothing repeats."""
import json, os, time
m = json.load(open("build/match.json")); s = json.load(open("build/script.json"))
os.makedirs("state", exist_ok=True)
posted = json.load(open("state/posted.json")) if os.path.exists("state/posted.json") else []
posted.append(m["post_key"]); json.dump(posted[-300:], open("state/posted.json", "w"))
hist = json.load(open("state/history.json")) if os.path.exists("state/history.json") else []
used = json.load(open("build/used_images.json")) if os.path.exists("build/used_images.json") else []
hist.append(dict(date=time.strftime("%Y-%m-%d %H:%M", time.gmtime(time.time() + 19800)), key=m["post_key"],
                 match=(f'NEWS: {m.get("headline")}' if m.get("mode") in ("news", "preview") else f'{m["team1"]} vs {m["team2"]} {m["desc"]}'),
                 story_id=m.get("story_id"), mode=m.get("mode", "match"), title=s["title"], hook=s["scenes"][0]["narration"], images=used,
                 look=json.load(open("build/look.json")) if os.path.exists("build/look.json") else None))
json.dump(hist[-200:], open("state/history.json", "w"), ensure_ascii=False, indent=1)
print("recorded", m["post_key"])
