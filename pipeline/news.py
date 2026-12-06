"""NEWS / PREVIEW mode (user rule 6 Dec 2026): every reel is about the LATEST Team India (senior men) update.
No new India match -> newest Team India story from Cricbuzz (or a preview when the next India match is <= 2 days away).
Writes a match.json-compatible bundle with mode="news"/"preview", innings=[] and facts taken only from the article."""
import html as _html, json, re, time, requests
from cricbuzz import _next_text, _objects_after, BASE, UA, img_url

TEAM_IDS = {"Sri Lanka": (5, "sri-lanka", "SL"), "Australia": (4, "australia", "AUS"), "England": (9, "england", "ENG"),
            "New Zealand": (13, "new-zealand", "NZ"), "South Africa": (11, "south-africa", "SA"), "Pakistan": (3, "pakistan", "PAK"),
            "West Indies": (10, "west-indies", "WI"), "Bangladesh": (6, "bangladesh", "BAN"), "Afghanistan": (96, "afghanistan", "AFG"),
            "Zimbabwe": (12, "zimbabwe", "ZIM"), "Ireland": (27, "ireland", "IRE"), "Netherlands": (24, "netherlands", "NED")}
NOT_SENIOR = re.compile(r"women|\bwmn\b|u19|u-19|under.?19|india a\b|\ba team|emerging|premier league|\bipl\b|ranji|vijay hazare|mushtaq|duleep|irani|deodhar|wpl|legends", re.I)
WIKI_H = {"User-Agent": "CricvanaBot/1.0 (eulas653@holurful.com)"}


def ist(ts_ms):
    return time.gmtime(int(ts_ms) / 1000 + 19800)


def team_page_stories():
    """Story cards from the Cricbuzz Team India news page (id, hline, intro, pubTime, context, coverImage)."""
    t = _next_text(BASE + "/cricket-team/india/2/news")
    seen, out = set(), []
    for s in _objects_after(t, "story"):
        if isinstance(s, dict) and "hline" in s and s.get("id") not in seen:
            seen.add(s["id"]); out.append(s)
    return out


def general_news_ids():
    try:
        h = requests.get(BASE + "/cricket-news", headers=UA, timeout=30).text
        return list(dict.fromkeys(int(x) for x in re.findall(r'href="/cricket-news/(\d+)/', h.replace('\\"', '"'))))
    except Exception as e:
        print("general news list failed", e); return []


def _strip(h):
    h = re.sub(r"<[^>]+>", " ", h or "")
    return re.sub(r"\s+", " ", _html.unescape(h)).strip()


def story(sid):
    """Full story: headline, body text, keywords, publish time, cover image."""
    u = _next_text(f"{BASE}/cricket-news/{sid}/x")
    d = None
    for m in re.finditer(r'\{"@context":"https://schema\.org","@type":"NewsArticle"', u):
        try:
            d, _ = json.JSONDecoder().raw_decode(u, m.start()); break
        except Exception:
            continue
    if not d or not d.get("articleBody"): return None
    imgs = []
    for im in d.get("image", []) or []:
        mm = re.search(r"/c(\d+)/", im.get("url", ""))
        if mm: imgs.append(dict(img=img_url(mm.group(1), "1080x608"), caption=im.get("caption", "")))
    pub = d.get("datePublished", "")
    mm = re.search(r"(\d{4}-\d{2}-\d{2}) (\d+):(\d+) (AM|PM)", pub)
    ts = None
    if mm:
        hh = int(mm.group(2)) % 12 + (12 if mm.group(4) == "PM" else 0)
        import calendar; ts = calendar.timegm(time.strptime(f"{mm.group(1)} {hh}:{mm.group(3)}", "%Y-%m-%d %H:%M")) - 19800
    return dict(id=int(sid), headline=d.get("headline", ""), intro=d.get("backstory", ""), context=d.get("abstract", ""),
                keywords=d.get("keywords", []) or [], body=_strip(d["articleBody"]), url=d.get("url", f"{BASE}/cricket-news/{sid}"),
                published=pub, pub_ts=ts, images=imgs)


def is_india_men(st):
    kw = [k.lower() for k in st.get("keywords", [])]
    txt = " ".join(kw) + " | " + st.get("context", "") + " | " + st.get("headline", "")
    if NOT_SENIOR.search(txt): return False
    return "team india" in kw or any(k.startswith("series") and "india" in k for k in kw)


def player_index(opponents=()):
    """name -> {id, face} from Cricbuzz team player pages (India + the opponents in the story)."""
    idx = {}
    pages = [(2, "india")] + [TEAM_IDS[o][:2] for o in opponents if o in TEAM_IDS]
    for tid, slug in pages:
        try:
            t = _next_text(f"{BASE}/cricket-team/{slug}/{tid}/players")
            for pid, _, name, iid in re.findall(r'"href":"/profiles/(\d+)/([a-z0-9-]+)","title":"([^"]+)".{0,600}?"imageId":"(\d+)"', t):
                idx.setdefault(name, dict(id=int(pid), face=img_url(iid), team="India" if tid == 2 else slug))
        except Exception as e:
            print("player page failed", slug, e)
    return idx


def wiki_face(name):
    try:
        r = requests.get("https://en.wikipedia.org/w/api.php", headers=WIKI_H, timeout=20, params=dict(
            action="query", format="json", prop="pageimages|description", piprop="thumbnail", pithumbsize=500,
            generator="search", gsrsearch=name + " cricketer", gsrlimit=1)).json()
        for p in r.get("query", {}).get("pages", {}).values():
            if name.split()[-1].lower() in p.get("title", "").lower() and re.search(r"cricket|coach", p.get("description", ""), re.I):
                return p.get("thumbnail", {}).get("source")
    except Exception as e:
        print("wiki face failed", name, e)
    return None


def players_in(st, idx, limit=16):
    """Every player the article names (full-name match), ordered by first mention; faces from Cricbuzz, Wikipedia fallback."""
    body = st["headline"] + " . " + st["body"]
    top = st["headline"] + " . " + st.get("intro", "")
    found = []
    for name, p in idx.items():
        pos = [m.start() for m in re.finditer(r"\b" + re.escape(name) + r"\b", body)]
        for alt in (name.replace("Mohammed ", "Mohammad "), " ".join(name.split()[::len(name.split()) - 1]) if len(name.split()) == 3 else name):
            if not pos and alt != name: pos = [m.start() for m in re.finditer(r"\b" + re.escape(alt) + r"\b", body)]
        if pos: found.append((0 if (name in top or name.split()[-1] in st["headline"]) else 1, -len(pos), pos[0], name, p))
    found.sort()
    out = [dict(id=p["id"], name=n, face=p["face"]) for _, _, _, n, p in found]
    # names Cricbuzz tags as players or lists in a squad line, not on the team pages -> Wikipedia photo
    top_extra = re.findall(r"\b([A-Z][a-z]+ (?:[A-Z][a-z]+ )?[A-Z][a-z]+)\b", st.get("intro", ""))
    extra = list(top_extra)
    extra += [k[7:] for k in st.get("keywords", []) if k.lower().startswith("player ")]
    for sq in re.findall(r"squad:\s*([^.]+?)(?=\s(?:With|India|The|As|Sri)\b|$)", st["body"]):
        extra += [re.sub(r"\[.*?\]", "", x).strip() for x in sq.split(",")]
    known = {p["name"] for p in out}
    for n in dict.fromkeys(extra):
        if len(out) >= limit + 6 and n not in top_extra: continue
        if not n or n in known or len(n.split()) < 2 or len(n) > 30: continue
        if any(n.split()[-1] == k.split()[-1] and n.split()[0][0] == k.split()[0][0] for k in known): continue
        out.append(dict(id=None, name=n, face=wiki_face(n))); known.add(n)
    # India players first, keep article order otherwise
    out.sort(key=lambda p: 0 if (p["name"] in idx and idx[p["name"]].get("team") == "India") or p["id"] is None else 1)
    return [p for p in out if p["face"]][:limit] + [p for p in out if not p["face"]][:2]


def next_india_match():
    t = _next_text(BASE + "/cricket-team/india/2/schedule")
    now, best = time.time() * 1000, None
    for mi in _objects_after(t, "matchInfo"):
        if not isinstance(mi, dict) or "matchId" not in mi: continue
        names = (mi["team1"]["teamName"], mi["team2"]["teamName"])
        if "India" not in names or NOT_SENIOR.search(" ".join(names) + " " + mi.get("seriesName", "") + " " + mi.get("matchDesc", "")): continue
        st = int(mi.get("startDate", 0))
        if st > now and (best is None or st < int(best["startDate"])): best = mi
    return best


def facts_of(st, max_chars=3800):
    sents = re.split(r"(?<=[.!?])\s+(?=[A-Z\"'‘“])", st["body"])
    out, n = [], 0
    for s in sents:
        s = s.strip()
        if len(s) < 15: continue
        if n + len(s) > max_chars: break
        out.append(s); n += len(s)
    return out


def match_facts(mi):
    v = mi.get("venueInfo", {})
    t = ist(mi["startDate"])
    return [f'Next match: {mi["team1"]["teamName"]} vs {mi["team2"]["teamName"]}, {mi.get("matchDesc")}, {mi.get("seriesName")}',
            f'Date and time: {time.strftime("%d %B %Y, %I:%M %p", t)} IST',
            f'Venue: {v.get("ground")}, {v.get("city")}', f'Format: {mi.get("matchFormat")}']


def pick_news(posted, posted_story_ids, preview_days=2.0, max_age_h=96):
    """Return the news/preview bundle for today, or None."""
    now = time.time()
    cards = []
    try: cards = team_page_stories()
    except Exception as e: print("team news page failed", e)
    ids = [int(c["id"]) for c in cards] + [i for i in general_news_ids() if i not in {int(c["id"]) for c in cards}]
    stories = []
    for sid in ids[:22]:
        if sid in posted_story_ids or f"news-{sid}" in posted: continue
        try: st = story(sid)
        except Exception as e: print("story fail", sid, e); continue
        if not st or not is_india_men(st): continue
        card = next((c for c in cards if int(c["id"]) == sid), {})
        if card.get("pubTime"): st["pub_ts"] = int(card["pubTime"]) / 1000
        if card.get("coverImage", {}).get("id") and not st["images"]:
            st["images"] = [dict(img=img_url(card["coverImage"]["id"], "1080x608"), caption=card["coverImage"].get("caption", ""))]
        stories.append(st)
    for st in stories:
        age = (now - (st["pub_ts"] or now)) / 3600
        st["_score"] = -age + 30 * ("team india" in [k.lower() for k in st["keywords"]]) + 8 * bool(re.search(r"squad|return|ruled out|captain|injur|named|dropped", st["headline"], re.I))
        st["_age_h"] = age
    nm = None
    try: nm = next_india_match()
    except Exception as e: print("schedule failed", e)
    mode, pick, second = "news", None, []
    if nm and (int(nm["startDate"]) / 1000 - now) / 86400 <= preview_days and f'preview-{nm["matchId"]}' not in posted:
        ser = (nm.get("seriesName") or "").lower()
        rel = [s for s in stories if any(ser and ser.split(",")[0] in k.lower() for k in s["keywords"])]
        if not rel:  # the squad story may already be posted: still fine as the preview's fact source
            for sid in ids[:22]:
                try: s2 = story(sid)
                except Exception: continue
                if s2 and is_india_men(s2) and any(ser.split(",")[0] in k.lower() for k in s2["keywords"]): rel.append(s2)
                if len(rel) >= 2: break
        if rel:
            mode = "preview"; pick = max(rel, key=lambda s: s.get("_score", 0) + 20 * bool(re.search(r"squad", s["headline"] + s["context"], re.I)))
            second = [s for s in rel if s["id"] != pick["id"]][:1]  # e.g. the opponent's squad story: extra preview facts
    if pick is None:
        fresh = [s for s in stories if s["_age_h"] <= max_age_h] or stories
        if not fresh: return None
        pick = max(fresh, key=lambda s: s["_score"])
    # opponents named in the story (for the opponent's player page) + the next match opponent
    opps = [t for t in TEAM_IDS if any(t.lower() in k.lower() for k in pick["keywords"]) or t in pick["headline"]]
    if nm:
        o = nm["team2"]["teamName"] if nm["team1"]["teamName"] == "India" else nm["team1"]["teamName"]
        if mode == "preview" and o not in opps: opps.insert(0, o)
    idx = player_index(opps[:2])
    players = players_in(pick, idx)
    facts = ([pick["intro"]] if pick.get("intro") else []) + facts_of(pick, 2600 if mode == "preview" else 3800)
    if mode == "preview":
        facts = match_facts(nm) + facts
        for s2 in second:
            facts += ["(" + s2["headline"] + ") " + f for f in facts_of(s2, 1500)]
            players += [p for p in players_in(s2, idx, 6) if p["name"] not in {q["name"] for q in players}][:4]
    # visuals: the story's own photo first, then photos of other recent Team India stories (real photos, captions name the players)
    images = list(pick["images"])
    for c in cards:
        cid = (c.get("coverImage") or {}).get("id")
        if cid and int(c["id"]) != pick["id"]:
            images.append(dict(img=img_url(cid, "1080x608"), caption=(c["coverImage"].get("caption") or c.get("hline", ""))[:200]))
    opp = opps[0] if opps else ""
    v = (nm or {}).get("venueInfo", {})
    date_ist = time.strftime("%d %b %Y", time.gmtime((pick["pub_ts"] or now) + 19800))
    b = dict(mode=mode, story_id=pick["id"], post_key=(f'preview-{nm["matchId"]}' if mode == "preview" else f'news-{pick["id"]}'),
             headline=pick["headline"], intro=pick["intro"], url=pick["url"], date=date_ist, context=pick["context"],
             keywords=pick["keywords"], facts=facts, players=players, images=images[:12],
             next_match=(dict(id=nm["matchId"], match=f'{nm["team1"]["teamName"]} vs {nm["team2"]["teamName"]}', desc=nm.get("matchDesc"),
                              series=nm.get("seriesName"), format=nm.get("matchFormat"), start_ist=time.strftime("%d %b %Y %I:%M %p IST", ist(nm["startDate"])),
                              venue=f'{v.get("ground")}, {v.get("city")}') if nm else None),
             # match.json-compatible fields so voice/prep_assets/record/send keep working
             match_id=(nm["matchId"] if mode == "preview" else None), state="News", live_status="", series=pick["context"] or "Team India",
             desc=("Match Preview" if mode == "preview" else "Latest News"), format=(nm.get("matchFormat") if mode == "preview" and nm else ""),
             team1="India", team2=opp, team1_short="IND", team2_short=(TEAM_IDS[opp][2] if opp in TEAM_IDS else ""),
             team1_img=None, team2_img=None, venue=(f'{v.get("ground")}, {v.get("city")}' if mode == "preview" and nm else ""),
             status=pick["headline"], toss=None, potm=[], match_image=(images[0]["img"] if images else None),
             key_moments=[], expert_summary="", action_images=images[:12], innings=[], top_batters=[], top_bowlers=[])
    return b
