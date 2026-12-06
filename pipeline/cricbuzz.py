"""Fetch match data from Cricbuzz public pages (no API key needed)."""
import json, re, time, requests

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
BASE = "https://www.cricbuzz.com"
IMG = "https://static.cricbuzz.com/a/img/v1/{size}/i1/c{id}/i.jpg"


def _next_text(url):
    html = requests.get(url, headers=UA, timeout=30).text
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', html, re.S)
    out = []
    for c in chunks:
        try:
            out.append(json.loads('"' + c + '"'))
        except Exception:
            pass
    return "".join(out)


def _objects_after(txt, key):
    """Yield every JSON object that follows "key": in txt."""
    dec = json.JSONDecoder()
    for m in re.finditer(r'"%s":' % re.escape(key), txt):
        try:
            obj, _ = dec.raw_decode(txt, m.end())
            yield obj
        except Exception:
            continue


def recent_matches():
    txt = _next_text(BASE + "/cricket-match/live-scores/recent-matches")
    seen, out = set(), []
    for mi in _objects_after(txt, "matchInfo"):
        if not isinstance(mi, dict) or "matchId" not in mi or mi["matchId"] in seen:
            continue
        seen.add(mi["matchId"])
        out.append(mi)
    return out


def is_mens(mi):
    name = (mi["team1"]["teamName"] + " | " + mi["team2"]["teamName"] + " | " + mi.get("seriesName", "")).lower()
    if re.search(r"women|\bwmn\b|u19|u-19|under.?19|\bu23\b", name): return False
    return True


def is_a_team(mi):
    return bool(re.search(r"\b(a|xi|emerging)\b", (mi["team1"]["teamName"] + " " + mi["team2"]["teamName"]).lower())) \
        or "unofficial" in mi.get("matchDesc", "").lower()


BIG_LEAGUES = ["indian premier league", "ipl", "big bash", "sa20", "ilt20", "international league t20", "pakistan super league",
               "caribbean premier league", "the hundred", "major league cricket"]


def is_big(mi):
    """Men's senior internationals and the big franchise leagues."""
    if not is_mens(mi) or is_a_team(mi): return False
    ser = mi.get("seriesName", "").lower()
    return mi.get("matchType") == "International" or any(l in ser for l in BIG_LEAGUES)


def score_match(mi):
    """Higher = more viral for an Indian cricket audience."""
    name = (mi["team1"]["teamName"] + " " + mi["team2"]["teamName"]).lower()
    ser = mi.get("seriesName", "").lower()
    s = 0
    if "india" in name: s += 100
    if mi.get("matchType") == "International": s += 40
    if "indian premier league" in ser or "ipl" in ser: s += 70
    elif any(l in ser for l in BIG_LEAGUES): s += 15
    if "final" in mi.get("matchDesc", "").lower(): s += 25
    big = ["australia", "england", "pakistan", "south africa", "new zealand"]
    s += 10 * sum(b in name for b in big)
    age_h = (time.time() * 1000 - int(mi.get("endDate", 0))) / 3.6e6
    s -= max(0, age_h - 12) * 1.5
    return s


def post_key(mi):
    """Completed match -> its id. Running India Test -> id + date, so each day gets its own reel."""
    if mi.get("state") == "Complete":
        return str(mi["matchId"])
    return f'{mi["matchId"]}-{time.strftime("%Y%m%d", time.gmtime(time.time() + 19800))}'


def _india_test_day_done(mi):
    name = (mi["team1"]["teamName"] + mi["team2"]["teamName"]).lower()
    return ("india" in name and is_big(mi) and mi.get("matchFormat") == "TEST"
            and "stumps" in (mi.get("state", "") + mi.get("status", "")).lower())


def is_india_senior_men(mi):
    """User rule (30 Nov 2026): only the senior India men's team (no India A, U19, women)."""
    return is_mens(mi) and not is_a_team(mi) and "India" in (mi["team1"]["teamName"], mi["team2"]["teamName"])


def india_results():
    """Senior India men's completed matches, newest first (Cricbuzz team results page)."""
    txt = _next_text(BASE + "/cricket-team/india/2/results")
    seen, out = set(), []
    for mi in _objects_after(txt, "matchInfo"):
        if not isinstance(mi, dict) or "matchId" not in mi or mi["matchId"] in seen: continue
        seen.add(mi["matchId"])
        if not is_india_senior_men(mi) or mi.get("state") != "Complete": continue
        st = (mi.get("status") or "").lower(); ser = (mi.get("seriesName") or "").lower()
        if "abandon" in st or "no result" in st or "sixes" in ser: continue
        out.append(mi)
    return out


def pick_india_throwback(posted_ids):
    """User rule (6 Dec 2026): reels ONLY about Team India. On days with no new India match,
    pick the newest India senior men's match not yet made into a reel."""
    cands = [mi for mi in india_results() if post_key(mi) not in posted_ids][:6]
    if not cands: return None
    try:  # most viral first: India win, close finish, India players' exceptional feats
        from write_script import viral_moments
        def score(mi):
            st = (mi.get("status") or "").lower(); v = viral_moments(match_bundle(mi))
            return 4 * st.startswith("india won") + 3 * any(x.startswith("close finish") for x in v) + 2 * sum("(India)" in x or "bowling at New" in x or "India" not in x for x in v) - cands.index(mi) * 0.5
        return max(cands, key=score)
    except Exception as e:
        print("throwback scoring failed", e); return cands[0]


def series_video_images(mi):
    """Extra real match photos: thumbnails of this match's highlight videos on the series videos page."""
    try:
        sid = mi.get("seriesId"); slug = re.sub(r"[^a-z0-9]+", "-", mi.get("seriesName", "").lower()).strip("-")
        h = requests.get(f"https://www.cricbuzz.com/cricket-series/{sid}/{slug}/videos", headers=UA, timeout=20).text.replace('\\"', '"')
        t1, t2 = (re.sub(r"[^a-z0-9]+", "-", mi[k]["teamName"].lower()) for k in ("team1", "team2"))
        short = [mi[k].get("teamSName", "").lower() for k in ("team1", "team2")]
        out, seen = [], set()
        for m in re.finditer(r"c(1\d{6})/([a-z0-9-]+)", h):
            cid, sl = m.groups()
            if cid in seen: continue
            seen.add(cid)
            d = re.sub(r"[^a-z0-9]+", "-", mi.get("matchDesc", "").lower()).strip("-")
            both = t1 in sl and t2 in sl
            if not (both or (d and d in sl and (t1 in sl or t2 in sl or re.search(r"-vs-", sl)))): continue
            if "highlights" in sl and "full" in sl: continue
            out.append({"img": f"https://static.cricbuzz.com/a/img/v1/1080x608/i1/c{cid}/i.jpg", "caption": sl.replace("-", " ")})
        return out[:6]
    except Exception as e:
        print("series images failed", e); return []


def pick_match(posted_ids, max_age_h=36, fallback=False, india_only=True):
    """Pick the best new men's match. fallback=True also allows other men's senior matches (domestic/leagues)."""
    now = time.time() * 1000
    cands = []
    for m in recent_matches():
        if post_key(m) in posted_ids or not is_mens(m):
            continue
        if india_only and not is_india_senior_men(m):
            continue
        fresh = (now - int(m.get("endDate", 0))) / 3.6e6 < max_age_h
        if m.get("state") == "Complete" and fresh and (is_big(m) or (fallback and not is_a_team(m))):
            cands.append((score_match(m), m))
        elif _india_test_day_done(m):
            cands.append((score_match(m) + 20, m))
    if not cands:
        return None
    cands.sort(key=lambda x: x[0], reverse=True)
    return cands[0][1]


def upcoming_big(days=7):
    txt = _next_text(BASE + "/cricket-match/live-scores/upcoming-matches")
    seen, out = set(), []
    for mi in _objects_after(txt, "matchInfo"):
        if not isinstance(mi, dict) or "matchId" not in mi or mi["matchId"] in seen: continue
        seen.add(mi["matchId"])
        st = int(mi.get("startDate", 0)) / 1000
        if is_big(mi) and st - time.time() < days * 86400 and mi.get("state") in ("Preview", "Upcoming", "Toss", "In Progress", "Stumps"):
            out.append(dict(id=mi["matchId"], match=f'{mi["team1"]["teamName"]} vs {mi["team2"]["teamName"]}', desc=mi.get("matchDesc"),
                            format=mi.get("matchFormat"), start_ist=time.strftime("%Y-%m-%d %H:%M", time.gmtime(st + 19800)), state=mi.get("state")))
    return sorted(out, key=lambda x: x["start_ist"])


_SC_CACHE = {}


def scorecard(match_id):
    txt = _next_text(f"{BASE}/live-cricket-scorecard/{match_id}/x")
    _SC_CACHE[match_id] = txt
    header = next(_objects_after(txt, "matchHeader"), {})
    innings = []
    cards = next((o for o in _objects_after(txt, "scoreCard") if isinstance(o, list)), [])
    for inn in cards:
        bt = inn.get("batTeamDetails", {}); bw = inn.get("bowlTeamDetails", {}); sd = inn.get("scoreDetails", {})
        bats = [dict(id=b.get("batId"), name=b.get("batName"), runs=b.get("runs", 0), balls=b.get("balls", 0),
                     fours=b.get("fours", 0), sixes=b.get("sixes", 0), sr=b.get("strikeRate", 0),
                     out=b.get("outDesc", ""), captain=b.get("isCaptain", False))
                for b in bt.get("batsmenData", {}).values() if b.get("balls", 0) or b.get("outDesc")]
        bowls = [dict(id=b.get("bowlerId"), name=b.get("bowlName"), overs=b.get("overs", 0), runs=b.get("runs", 0),
                      wickets=b.get("wickets", 0), econ=b.get("economy", 0), maidens=b.get("maidens", 0))
                 for b in bw.get("bowlersData", {}).values()]
        fow = [dict(name=w.get("batName"), score=w.get("wktRuns"), over=w.get("wktOver"), n=w.get("wktNbr"))
               for w in inn.get("wicketsData", {}).values()]
        pp = [p.get("runsScored") for p in inn.get("ppData", {}).values()]
        allparts = [dict(wicket=int(k.split("_")[1]), pair=f'{x.get("bat1Name")} & {x.get("bat2Name")}', runs=x.get("totalRuns"), balls=x.get("totalBalls"))
                    for k, x in inn.get("partnershipsData", {}).items()]
        allparts.sort(key=lambda x: x["wicket"])
        parts = sorted(allparts, key=lambda x: -(x["runs"] or 0))[:2]
        innings.append(dict(team=bt.get("batTeamName"), short=bt.get("batTeamShortName"), runs=sd.get("runs"),
                            wickets=sd.get("wickets"), overs=sd.get("overs"), run_rate=sd.get("runRate"),
                            extras=inn.get("extrasData", {}).get("total"), powerplay_runs=pp[:1],
                            batting=bats, bowling=bowls, fall_of_wickets=fow, top_partnerships=parts, partnerships=allparts))
    return header, innings


def player_face(player_id):
    try:
        txt = _next_text(f"{BASE}/profiles/{player_id}/x")
        m = re.search(r'"faceImageId":(\d+)', txt)
        return int(m.group(1)) if m else None
    except Exception:
        return None


def img_url(image_id, size="400x400"):
    return IMG.format(size=size, id=image_id)


def _clean(h):
    h = re.sub(r"<[^>]+>", "", h or "")
    h = re.sub(r"B\d\$", "", h)
    return re.sub(r"\s+", " ", h).strip()


def key_moments(match_id, limit=14):
    """Wickets, milestones, big overs and the expert wrap-up from Cricbuzz live commentary."""
    try:
        txt = _next_text(f"{BASE}/live-cricket-scores/{match_id}/x")
        mc = next(_objects_after(txt, "matchCommentary"), {})
    except Exception as e:
        print("commentary fail", e); return [], ""
    items = sorted(mc.values(), key=lambda o: -int(o.get("timestamp", 0) or 0))
    wrap, moments = "", []
    for o in items:
        ev = o.get("event") or []
        ev = ev if isinstance(ev, list) else [ev]
        t = _clean(o.get("commText"))
        if not t or t.startswith("$") or len(t) < 25:
            continue
        if not wrap and o.get("overNumber") is None and "none" in ev and len(t) > 200 and " to " not in t[:60] and not re.match(r"^\w+ \d/\d:", t):
            wrap = t[:900]; continue
        if any(e in ev for e in ("wicket", "fifty", "hundred", "six", "over-break")) and " to " in t[:60]:
            moments.append(t[:260])
        if len(moments) >= limit:
            break
    return moments, wrap


def match_bundle(mi):
    header, innings = scorecard(mi["matchId"])
    # key performers: top 3 bats by runs, top 2 bowlers by wickets
    bats = sorted([b | {"team": i["team"]} for i in innings for b in i["batting"]], key=lambda b: (-b["runs"], b["balls"]))
    bowls = sorted([b | {"team_bowled_at": i["team"]} for i in innings for b in i["bowling"]], key=lambda b: (-b["wickets"], b["runs"]))
    potm = header.get("playersOfTheMatch", [])
    key_ids = []
    for p in potm: key_ids.append((p["id"], p["name"], p.get("faceImageId")))
    # 6 Dec (user: jis khiladi ki baat ho uski photo dikhao): up to 10 players, India first
    notable = [b for b in bats if b["runs"] >= 25][:6] + [b for b in bowls if b["wickets"] >= 2][:5] + bats[:3] + bowls[:2]
    notable.sort(key=lambda b: 0 if (b.get("team") == "India" or (b.get("team_bowled_at") and b.get("team_bowled_at") != "India")) else 1)
    for b in notable:
        if b["id"] not in [k[0] for k in key_ids]:
            key_ids.append((b["id"], b["name"], None))
    players = []
    for pid, name, face in key_ids[:10]:
        face = face or player_face(pid)
        players.append(dict(id=pid, name=name, face=img_url(face) if face else None))
    moments, wrap = key_moments(mi["matchId"])
    action = []
    for v in next((o for o in _objects_after(_SC_CACHE.get(mi["matchId"], ""), "videos") if isinstance(o, list)), []):
        iid = v.get("imageId") or v.get("imageID")
        if iid: action.append(dict(img=img_url(iid, "1080x608"), caption=_clean(v.get("headline") or v.get("title") or "")[:200]))
    return dict(
        key_moments=moments, expert_summary=wrap, action_images=(action + series_video_images(mi))[:18],
        match_id=mi["matchId"], post_key=post_key(mi), state=mi.get("state"), live_status=mi.get("status"), series=mi.get("seriesName"), desc=mi.get("matchDesc"), format=mi.get("matchFormat"),
        team1=mi["team1"]["teamName"], team2=mi["team2"]["teamName"],
        team1_short=mi["team1"]["teamSName"], team2_short=mi["team2"]["teamSName"],
        team1_img=mi["team1"].get("imageId"), team2_img=mi["team2"].get("imageId"),
        venue=f'{mi.get("venueInfo", {}).get("ground")}, {mi.get("venueInfo", {}).get("city")}',
        status=header.get("status") or mi.get("status"),
        toss=header.get("tossResults"), potm=[p["name"] for p in potm],
        match_image=img_url(mi["matchImageId"], "1080x608") if mi.get("matchImageId") else None,
        innings=innings, top_batters=bats[:5], top_bowlers=bowls[:4], players=players)
