"""Decide whether to make a reel now, and fetch the match bundle if yes."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from cricbuzz import pick_match, match_bundle, recent_matches, upcoming_big, pick_india_throwback

MAX_PER_DAY = int(os.environ.get("MAX_REELS_PER_DAY", "1"))


def ist_now():
    return time.gmtime(time.time() + 19800)


def main():
    os.makedirs("build", exist_ok=True); os.makedirs("state", exist_ok=True)
    posted = json.load(open("state/posted.json")) if os.path.exists("state/posted.json") else []
    failed = json.load(open("state/failed.json")) if os.path.exists("state/failed.json") else {}
    posted = posted + [k for k, n in failed.items() if n >= 2]
    hist = json.load(open("state/history.json")) if os.path.exists("state/history.json") else []
    today = time.strftime("%Y-%m-%d", ist_now())
    done_today = sum(1 for h in hist if h.get("date", "").startswith(today))
    try:
        json.dump(upcoming_big(), open("state/schedule.json", "w"), ensure_ascii=False, indent=1)
    except Exception as e:
        print("schedule fetch failed", e)
    forced = os.environ.get("MATCH_ID", "").strip()
    if forced:
        mi = next((m for m in recent_matches() if str(m["matchId"]) == forced), None)
        throwback = False
        if not mi:  # 6 Dec: older India match (throwback) can be forced too
            from cricbuzz import india_results
            mi = next((m for m in india_results() if str(m["matchId"]) == forced), None); throwback = bool(mi)
        if not mi: sys.exit(f"Match {forced} not in recent matches")
    else:
        if done_today >= MAX_PER_DAY:
            print("daily cap reached"); open("build/skip", "w").write("cap"); return
        # India's latest completed match if it ended within ~36 h (IST) and isn't posted yet -> normal match analysis
        mi = pick_match(set(map(str, posted)), max_age_h=36, fallback=False, india_only=True)
        throwback = False
        if not mi:
            # ⭐ user rule 6 Dec 2026 (from 7 Dec): every reel = the LATEST Team India (senior men) update. No throwbacks
            # (pick_india_throwback is kept but no longer used). -> newest unposted Team India story / next-match preview.
            from news import pick_news
            story_ids = {h.get("story_id") for h in hist if h.get("story_id")}
            nb = pick_news(set(map(str, posted)), story_ids)
            if nb:
                json.dump(nb, open("build/news.json", "w"), ensure_ascii=False, indent=1)
                json.dump(nb, open("build/match.json", "w"), ensure_ascii=False, indent=1)  # downstream steps read match.json
                print("Picked NEWS:", nb["mode"], nb["post_key"], "-", nb["headline"]); return
    if not mi:
        print("NO_NEW_MATCH (no India match and no unposted Team India story)"); open("build/skip", "w").write("none"); return
    b = match_bundle(mi)
    if throwback:
        b["throwback"] = True
        b["match_date_ist"] = time.strftime("%d %b %Y", time.gmtime(int(mi.get("startDate", 0)) / 1000 + 19800))
    json.dump(b, open("build/match.json", "w"), ensure_ascii=False, indent=1)
    print("Picked:", b["team1"], "vs", b["team2"], b["desc"], "-", b["status"])


if __name__ == "__main__":
    main()
