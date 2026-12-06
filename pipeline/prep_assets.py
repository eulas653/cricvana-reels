import time
"""Download match/player images, synthesize music + SFX, and write video/props.json for Remotion."""
import json, os, re, wave, requests, numpy as np
from cricbuzz import UA, IMG

PUB = "video/public"
SR = 44100


def dl(url, rel):
    if not url: return None
    try:
        r = requests.get(url, headers=UA, timeout=30)
        if r.ok and r.headers.get("content-type", "").startswith("image") and len(r.content) > 3000:
            os.makedirs(os.path.dirname(f"{PUB}/{rel}"), exist_ok=True)
            open(f"{PUB}/{rel}", "wb").write(r.content); return rel
    except Exception as e:
        print("img fail", url, e)
    return None


def write_wav(path, x):
    x = np.clip(x, -1, 1); x = (x * 32767).astype(np.int16)
    st = np.stack([x, x], 1).ravel()
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())


def synth():
    os.makedirs(f"{PUB}/sfx", exist_ok=True)
    rng = np.random.default_rng(7)
    # whoosh: band-swept noise
    n = int(SR * 0.6); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    env = np.sin(np.pi * t / t[-1]) ** 2
    sweep = np.cumsum(noise) ; sweep -= np.convolve(sweep, np.ones(40) / 40, "same")
    write_wav(f"{PUB}/sfx/whoosh.wav", 0.5 * env * sweep / np.abs(sweep).max())
    # hit: sub boom + click
    n = int(SR * 1.2); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (45 + 80 * np.exp(-t * 25)) * t) * np.exp(-t * 3.5)
    click = rng.standard_normal(n) * np.exp(-t * 60) * 0.4
    write_wav(f"{PUB}/sfx/hit.wav", 0.9 * (boom + click))
    # music: 128 bpm driving electro pulse, 16 bars loop
    bpm = 128; beat = 60 / bpm; bars = 16; n = int(SR * beat * 4 * bars); t = np.arange(n) / SR
    out = np.zeros(n)
    kick_len = int(SR * 0.35); kt = np.arange(kick_len) / SR
    kick = np.sin(2 * np.pi * (50 + 120 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 9)
    hat = rng.standard_normal(int(SR * 0.05)) * np.exp(-np.arange(int(SR * 0.05)) / SR * 90) * 0.25
    roots = [55.0, 43.65, 49.0, 41.2]  # A1 F1 G1 E1
    for b in range(bars * 4):
        s = int(b * beat * SR)
        out[s:s + kick_len] += kick[: max(0, min(kick_len, n - s))]
        h = int((b + 0.5) * beat * SR); out[h:h + len(hat)] += hat[: max(0, min(len(hat), n - h))]
        root = roots[(b // 8) % 4]
        for k in range(2):  # 8th-note bass
            s2 = int((b + k * 0.5) * beat * SR); L = int(beat * 0.5 * SR); tt = np.arange(min(L, n - s2)) / SR
            saw = 2 * ((tt * root * 2) % 1) - 1
            out[s2:s2 + len(tt)] += 0.22 * saw * np.exp(-tt * 6) * (0.6 if k else 1)
    # pad
    pad = np.zeros(n)
    for b in range(bars):
        root = roots[(b // 2) % 4] * 4; s = int(b * beat * 4 * SR); L = int(beat * 4 * SR); tt = np.arange(min(L, n - s)) / SR
        ch = sum(np.sin(2 * np.pi * root * r * tt + np.sin(2 * np.pi * 0.3 * tt)) for r in (1, 1.2, 1.5, 2))
        pad[s:s + len(tt)] += 0.05 * ch * np.minimum(1, tt * 4)
    out += pad
    out /= np.abs(out).max() * 1.1
    write_wav(f"{PUB}/sfx/music.wav", out)


def innings_props(i):
    """Innings for the video: totals + top 3 batters, top 2 bowlers, fall of wickets (all straight from Cricbuzz data)."""
    out = {k: i[k] for k in ["team", "short", "runs", "wickets", "overs"]}
    try:
        bat = sorted([b for b in i.get("batting", []) if isinstance(b.get("runs"), (int, float))], key=lambda b: (-b["runs"], b.get("balls", 0)))[:3]
        out["batting"] = [{"name": b["name"], "runs": int(b["runs"]), "balls": int(b.get("balls", 0))} for b in bat]
        bowl = sorted([b for b in i.get("bowling", []) if isinstance(b.get("wickets"), (int, float))], key=lambda b: (-b["wickets"], b.get("runs", 0)))[:2]
        out["bowling"] = [{"name": b["name"], "overs": b.get("overs", 0), "runs": int(b.get("runs", 0)), "wickets": int(b["wickets"])} for b in bowl]
        out["fow"] = [{"over": float(w["over"]), "score": int(w["score"])} for w in i.get("fall_of_wickets", []) if w.get("over") is not None and w.get("score") is not None]
    except Exception as e:  # never block a reel on the extra graphics data
        print("innings extras skipped:", e)
    try:  # 2 Dec 2026: runs-source donut (4s/6s/extras) + partnership ladder; only when the data is complete and adds up
        allbat = i.get("batting", [])
        if allbat and all(isinstance(b.get("fours"), int) and isinstance(b.get("sixes"), int) for b in allbat) and isinstance(i.get("extras"), int):
            fours, sixes = sum(b["fours"] for b in allbat), sum(b["sixes"] for b in allbat)
            if 0 <= i["runs"] - 4 * fours - 6 * sixes - i["extras"]:
                out.update(fours=fours, sixes=sixes, extras=int(i["extras"]))
        ps = [{"wicket": int(p["wicket"]), "runs": int(p["runs"]), "balls": int(p.get("balls", 0)), "pair": str(p.get("pair", ""))}
              for p in i.get("partnerships", []) if isinstance(p.get("runs"), int) and isinstance(p.get("wicket"), int)]
        if len(ps) >= 3 and sum(p["runs"] for p in ps) <= i["runs"]:
            out["partnerships"] = ps[:10]
    except Exception as e:
        print("donut/ladder data skipped:", e)
    return out


def main():
    m = json.load(open("build/match.json")); s = json.load(open("build/script.json")); tl = json.load(open("build/timeline.json"))
    images = {"players": {}, "flags": {}}
    images["match"] = dl(m.get("match_image"), "img/match.jpg")
    for p in m["players"]:
        slug = re.sub(r"\W+", "_", p["name"]).lower()
        r = dl(p.get("face"), f"img/p_{slug}.jpg")
        if r: images["players"][p["name"]] = r
    for k, tid in (("team1", m.get("team1_img")), ("team2", m.get("team2_img"))):
        if tid:
            r = dl(IMG.format(size="200x200", id=tid), f"img/flag_{k}.jpg")
            if r: images["flags"][m[k]] = r
    # action photos (real match moments): one per moment scene, never reused, never from recent videos
    hist = json.load(open("state/history.json")) if os.path.exists("state/history.json") else []
    used_before = {u for h in hist[-30:] for u in h.get("images", [])}
    action = [a for a in m.get("action_images", []) if a["img"] not in used_before]
    files = {}
    for k, a in enumerate(action):
        r = dl(a["img"], f"img/act_{k}.jpg")
        if r: files[k] = (r, a)
    taken, used_now = set(), []
    def take(pref=None, player=None):
        order = ([pref] if isinstance(pref, int) else []) + list(files)
        if player:
            sur = player.split()[-1].lower()
            order = [k for k in files if sur in files[k][1]["caption"].lower()] + order
        for k in order:
            if k in files and k not in taken:
                taken.add(k); used_now.append(files[k][1]["img"]); return files[k][0]
        return None
    def take_player(player):
        if not player: return None
        sur = player.split()[-1].lower()
        for k in files:
            if k not in taken and sur in files[k][1]["caption"].lower():
                taken.add(k); used_now.append(files[k][1]["img"]); return files[k][0]
        return None
    for sc in s["scenes"]:
        if sc["type"] == "player":
            r = take_player(sc.get("player"))
            if r: sc["img"] = r
    for sc in s["scenes"]:
        if sc["type"] == "moment":
            sc["img"] = take(sc.get("photo"), sc.get("player")) or images["match"]
    hook_img = take()
    if hook_img: images["match_hook"] = hook_img
    if images.get("match"): used_now.append(m.get("match_image"))
    json.dump(used_now, open("build/used_images.json", "w"))
    synth()
    n = len(hist)
    # 3 Dec 2026 (user: "har bar alag template/style"): every reel gets a fresh look.
    # Every dimension differs from the previous reel and the full combo never repeats in the last 12 reels.
    import random, itertools
    rng = random.Random(m.get("post_key", "") + time.strftime("%Y-%m-%d"))
    last = (hist[-1].get("look") if hist else None) or {}
    recent = [tuple(sorted((h.get("look") or {}).items())) for h in hist[-12:]]
    dims = dict(hue=[0, 35, 160, 300, 200, 90, 250], variant=[0, 1, 2], grade=[0, 1, 2, 3], captionStyle=[0, 1, 2], whoosh=[0, 1, 2, 3])
    combos = [dict(zip(dims, c)) for c in itertools.product(*dims.values())]
    rng.shuffle(combos)
    look = next((c for c in combos if all(c[k] != last.get(k) for k in c) and tuple(sorted(c.items())) not in recent), combos[0])
    json.dump(look, open("build/look.json", "w")); print("look:", look)
    props = dict(match={k: (m.get(k) or "") for k in ["team1", "team2", "team1_short", "team2_short", "desc", "series", "status", "venue", "format"]} |
                 {"innings": [innings_props(i) for i in m.get("innings") or []]} | ({"mode": m["mode"]} if m.get("mode") else {}),
                 scenes=s["scenes"], timeline=tl, images=images, music="sfx/music.wav",
                 sfx={"whoosh": ["sfxlib/m1491.mp3", "sfxlib/m1490.mp3", "sfxlib/m1714.mp3", "sfx/whoosh.wav"][look["whoosh"]:] + ["sfxlib/m1491.mp3", "sfxlib/m1490.mp3"],
                      "hit": ["sfxlib/m2182.mp3", "sfxlib/m2198.mp3"], "tick": "sfxlib/m1119.mp3", "glitch": "sfxlib/m2596.mp3"},
                 hue=look["hue"], variant=look["variant"], grade=look["grade"], captionStyle=look["captionStyle"], thumb=s.get("thumb", {}))
    json.dump(props, open("video/props.json", "w"), ensure_ascii=False)
    print("props ready:", len(images["players"]), "player photos, match img:", bool(images["match"]))


if __name__ == "__main__":
    main()
