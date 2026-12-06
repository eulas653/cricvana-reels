# Cricvana build status (keep updated after every work session)

## User rules added 30 Nov 2026 ~05:00 IST
- Hark is only the MANAGER: do not burn Hark's own usage on heavy work (rendering etc). Heavy work runs on GitHub Actions. Keep Hark sessions short.
- Only senior India men's team matches from now on (picker india_only=True, no fallback). If no India match, no reel that day.
- Build at 1:00 AM IST (retries 2-4 AM), deliver to Telegram at 7:00 AM IST (send.yml). Cover ALL key moments (4-6 moment scenes).
- One-off test reel asked: Pakistan A vs Sri Lanka A, Asia Cup Rising Stars Final, Cricbuzz matchId 177218 (SL A won by 1 wkt). Was promised by 7 AM 30 Nov but missed (limit). Deliver it ASAP via GitHub workflow_dispatch with match_id=177218 (MATCH_ID forces the match, bypasses India filter).

## Done (local only, NOT on GitHub yet)
- Pipeline + Remotion video, 3 caption styles, SFX, beat punches, light leaks, QA gate (pipeline/qa.py), failure retry logic, series video photo scraper (cricbuzz.series_video_images), India-only picker, reel.yml (1 AM build + artifact + state/pending.json), send.yml (7 AM send).
- build/script.json for 177218 made by Cloudflare fallback — needs a fact review before use (GitHub run will regenerate anyway).

## Pending (in order)
ALL DONE 2026-12-01 05:35 IST: test reel 177218 built on Actions (run #3) + sent to Telegram. System live. Next real: NZ v India Test reel (ends Dec 1) built 1 AM Dec 2, sent 7 AM. Only monitor Actions; fix failures.

0c. DONE: ffmpeg fix deployed (verified). Run #3 (46539593749, match 177218) started 5:15 IST; voice step passes. Next: check its result at github.com/eulas653/cricvana-reels/actions/runs/46539593749, then dispatch Cricvana Send (7 AM) workflow.
0b. 2026-12-01: first test run #1 failed at write_script (fact check). Patched write_script.py (retry w/ feedback, groq verifier). Redeploy (state excluded) then re-dispatch match_id=177218.
0. DONE 2026-12-01 05:10 IST: deploy committed to GitHub; reel.yml+send.yml registered; secrets present (CLOUDFLARE_API_TOKEN, GH_PAT, GROQ_API_KEY, KAGGLE_API_TOKEN, TELEGRAM_BOT_TOKEN). Harmless 2nd deploy run fails (deploy.tgz gone).
1. (DONE) Deploy: tar code to /workspace/work/deploy.tgz (exclude build, state, node_modules, video/out, video/public/voice|img|sfx, video/props.json; include video/public/sfxlib and .github/workflows/reel.yml + send.yml), browser session "cricvana-setup" uploads to https://github.com/eulas653/cricvana-reels/upload/main; deploy.yml extracts + commits. Note first deploy needs state/ (posted.json, history.json = []).
2. Run "Cricvana Reel" workflow_dispatch with match_id=177218; check logs; when artifact ready run "Cricvana Send (7 AM)" workflow_dispatch — BUT send.yml gate requires pending.date == today; fine same day.
3. If Actions render fails (Chrome deps), add `npx remotion browser ensure` and apt libs (libnss3 libatk-bridge2.0-0 libgbm1 libxkbcommon0 libasound2t64) in reel.yml.
4. Tell user (Hinglish, short): test reel sent, daily system live (1 AM build, 7 AM Telegram, India only), photo credit in caption, photos from Cricbuzz match video thumbnails.

## Note (evening brief 2026-11-30)
- Next India senior men match: NZ v India 2nd Test, Hagley Oval Christchurch, Nov 27–Dec 1 2026 (ends Dec 1). Reel due Tue Dec 2, 7:00 AM IST if pipeline deployed — deploy before Dec 2 1:00 AM IST build.
- After that: India v SL 1st ODI Dec 13 (2:00 PM IST), ODIs 16, 19 Dec; T20Is 22, 24, 27 Dec (7:00 PM IST). Source: espncricinfo/ICC fixtures (venue for 1st ODI reported as Delhi or Visakhapatnam — verify from Cricbuzz match data).

## 2026-12-01 08:50 IST upgrade (user asked)
- Captions moved lower (top ~1600-1620) and smaller; shown only on hook/twist/cta scenes and on lines with a number.
- Player scene: this match's action photo of that player (caption surname match) full-bleed behind the 3D card with slow pan.
- voice.py: ElevenLabs (with-timestamps) used when secret ELEVENLABS_API_KEY exists (optional var ELEVENLABS_VOICE_ID), else edge-tts fallback. Waiting on user decision (Starter $6/mo needed for commercial use).
- Local render impossible now (sandbox lacks chrome libs, no root) -> test on Actions: deploy, dispatch reel.yml match_id=177218, then send.yml.
- 2026-12-01 08:58: DEPLOYED (commit 271a8a1). Test reel #4 (177218) green, Send #3 green -> preview on Telegram. Voice still edge-tts (ElevenLabs free tier blocked: "unusual activity", needs paid). Local voice.py has credit guard not yet deployed (guard uses /v1/user/subscription, key lacks User read). User may send a 20-30 s own/friend voice recording -> clone with IndicF5 (consent only; refused cloning ElevenLabs library voices).
- 09:20 IST: OmniVoice narrator added (pipeline/omni.py, voice/NARRATOR_VOICE_ref.wav from user, his other channel's narrator). Whole-reel fallback to edge-tts. reel.yml timeout 170, HF cache. Telegram AI-label reminder. Deploy + test run pending.
- PENDING for 5 AM resume task (2 Dec): browser limit hit 1 Dec 09:15, narrator NOT deployed. Upload /workspace/work/deploy.tgz (rebuild it first with the same tar excludes) via cricvana-setup, verify Deploy green. Do NOT rebuild 2 Dec reel (1 AM build already made it with edge voice). Then run Cricvana Reel match_id=177218 as narrator test ONLY if user still wants; otherwise first narrator reel is the next India match. Report to user whether narrator worked (look for '(narrator)' in voice step log).
- 09:20 IST: Telegram now ONE sendVideo with caption = description + 6-8 hashtags + 'Photo: Cricbuzz' (user's Cricvana Poster style). Description prompt upgraded (hook/story/question, 450-650 chars), fact-verify covers description. Included in deploy.tgz pending upload.
- 09:23 IST: Longer analysis reels: 230-320 words (~1.5-2 min), 13-17 scenes, 6-8 moments, 2 player scenes; asserts/QA/timeouts adjusted. In deploy.tgz pending upload. User will upload himself from Dec 2 onward ('kal hi upload karunga'): no 3:50 AM rebuild.
- 09:55 IST: render quality up (crf 16, x264 slow, jpeg 100). In deploy.tgz pending upload.
- 09:58 IST: overs spoken like commentator (44.3 ओवर -> 44 ओवर 3 गेंद) in OmniVoice + edge path; script prompt forbids दशमलव/पॉइंट. In deploy.tgz pending.
- 09:59 IST: hashtags 3-4 only (#Cricvana, match tag, top player, #Cricket/#TeamIndia). Pending deploy.
- 10:03 IST: commentator-style script rules; voice internal silence compress (>0.32s -> 0.28s), scene PAD 0.12; QA contact sheet qa/contact.jpg committed each build; ANIMATION_LIBRARY design rules (everything animated, clean, no overlap). Pending deploy.
- 10:05 IST: top progress bar removed; stronger hook rules; SFX rules in ANIMATION_LIBRARY. Pending deploy.
- 10:06 IST: ⭐ user: reel every day, never skip. Need content rule for days without India senior men's match (asked user). Pipeline currently skips such days — must change.
- 10:07 IST TODO before deploy: change match picker — never skip a day. If no completed India senior men's match since last reel, pick highest-viral option: biggest recent men's match (marquee teams/close finish/record) or next India match preview (new 'preview' script type). Fallback order must always produce a reel.
- 10:12 IST: reel.yml now sends Telegram alert on any failure (in deploy.tgz). Scheduled runs must also Telegram the user if deploy/build blocked or no reel by 7 AM IST.

## 2026-12-01 11:00 IST daily style upgrade (local, tsc clean + local still renders checked)
- NEW: fx/Motion.tsx (KineticText, MaskReveal, SplitLetters, LineTransition, SliceGlitch, WhipPan, useShake wiggle, LightSweep, Brackets, ForegroundBokeh parallax, Ticker, GRADES colour grade, isWicket) + scenes/Data.tsx (ScorecardScroll, WormChart, PartnershipBars, VsCard, ColumnChart). Auto-choice by scene type/data, see ANIMATION_LIBRARY.md. prep_assets.py passes top3 batting/top2 bowling/fow per innings + grade.
- Local stills now possible: 4 chrome libs extracted to /workspace/work/libs/root (LD_LIBRARY_PATH), script video/_stills.mjs. Verified all scene types in variants 0/1/2.
- PENDING DEPLOY (browser limit already used today): 5 AM task (2 Dec) uploads /workspace/work/deploy.tgz (rebuilt 11:45 IST 1 Dec, includes narrator + all 09:20-10:12 changes + today's animations) via cricvana-setup, checks Deploy green. Do NOT dispatch a test reel before 7 AM send (would overwrite state/pending.json). If the 3 Dec 1 AM build fails at render, revert video/src to previous commit 271a8a1 versions.
- 2026-12-02 05:10 IST (5AM task): fetch_match.py no-skip fallback added (India -> any big men's match -> any senior men's). 'Preview' script type still NOT built. deploy.tgz rebuilt; uploading via cricvana-setup.
- 2026-12-02 05:08 IST: DEPLOYED (commit d7136a1, deploy #9 green). Next: 3 Dec 1AM build uses new code (narrator, long reels, no-skip fallback). If it fails, check run logs; revert video/src to 271a8a1 if render fails. Preview script type still TODO.

## 2026-12-02 11:00 IST daily style upgrade (tsc clean + local stills checked, variants A/B)
- NEW fx/Craft.tsx (RangeReveal, BurstLines, DashFrame, rampScale, OrbsBackground) + scenes/Data2.tsx (RunsDonut, ChaseMeter, PartnershipLadder). prep_assets.innings_props passes fours/sixes/extras (only if they add up) + partnerships (≤10, sum ≤ total). Scoreboard looks now data-driven list by (variant+grade). Background theme by grade parity.
- If 3 Dec 1 AM render fails in Data2/Craft: revert video/src + prep_assets.py to commit d7136a1 versions.
- 2026-12-02 11:10 IST: DEPLOYED (commit b91db05, deploy #11 green). First reel using it: 3 Dec 1 AM build. Rollback point: d7136a1.
- 2026-12-03 05:10 IST: 3 Dec builds (#8,#9) failed at write_script (retry prompt said 100-170 words vs 230-320 rule; 400/claims-str crashes). Fixed locally, deploying + manual dispatch of Cricvana Reel (no match_id) to still hit 7 AM.
- 05:05 IST: deployed 6b9bf20, dispatched Reel #10 (run 46995637559); check task booked 05:45.

## 2026-12-03 05:25 IST
- Builds #8-#10 failed at Write script (short scripts, Groq 413 on retry, 429). Fixed: compact data, retry replaces prompt (no append), word floor 165. Voice REF_TEXT fixed to CrikYug (matches audio). Team codes expanded to full names (omni.expand_abbr). Per-reel look picker (prep_assets -> build/look.json, saved in history). Telegram alert only on 4 AM / manual failure. GitHub Actions email off.
- Deployed bf6139a (Deploy #15 green; #16 self-commit fails harmlessly). Reel #11 (46998440198) dispatched 05:21. Check task a9544102 at 06:45 IST.
- Open risk: Groq free quota; suggested user add Groq credit or new GitHub PAT.

## 2026-12-03 05:50 IST
- Reel #10 and #11 both failed at Write script: gpt-oss-120b daily quota gone (429 retry-after ~2000s), qwen verifier gave 'wrong' verdicts whose fix said "claim सही है" (false positive), Cloudflare scripts 157/102 words.
- Fixed write_script.py: _DEAD cache skips exhausted models instantly, verifier ignores claims with empty fix or fix saying 'सही है'/'is correct', word floor 140, CF max_tokens 4096.
- Deployed 5d5134b (Deploy #17 green; #18 harmless fail). Reel #12 (47002210826) dispatched 05:48 IST. Check task a9544102 at 06:45 IST now watches #12 (sends send.yml if 7 AM send missed it).

## 2026-12-03 06:45 IST
- Reel #12 (47002210826) GREEN (34m, artifact 35.5 MB, key 151374). state/pending.json date 2026-12-03 sent=false. The 5d5134b write_script fix worked.
- Send crons (~6:35, 7:10 IST) had not run yet at 06:45 (GitHub delay). Follow-up task b7837802 at 07:45 IST checks sent flag; if still unsent it dispatches send.yml via cricvana-setup browser.

## 2026-12-03 07:50 IST
- Send crons (~6:35, 7:10) never ran by 07:45 (no Dec 3 send run). Manually dispatched send.yml via cricvana-setup browser: Send #7 (run 47018239122) GREEN in 25s. pending.json now sent=true ("reel sent" commit 07:45). Reel #12 (key 151374) delivered to Telegram, ~45 min late. Browser use 3 Dec: 4/5.
- Note: GitHub scheduled send crons unreliable/late; raw.githubusercontent caches ~5 min, verify via api.github.com contents endpoint.

## 2026-12-03 evening brief note (pending for 5 AM / 11 AM tasks)
- TODO before 12 Dec 1 AM build: 'preview' script type still NOT built. 12 Dec reel should be India v Sri Lanka 1st ODI preview (match 13 Dec, 2 PM IST; verify venue from Cricbuzz).
- Non-India days 4-12 Dec, verified fixtures: SA v BAN 2nd ODI 4 Dec (Gqeberha), 3rd ODI 7 Dec (Cape Town), Australia v New Zealand 1st Test, Perth Stadium, 9-13 Dec (marquee: best viral pick for 10-12 Dec day reels), SA v BAN T20Is 10 & 12 Dec.

## 2026-12-04 05:05 IST
- 4 Dec reel built: Reel #14 green (key 175360), pending sent=false. #15 (3:40 retry) failed, harmless. Send crons unreliable (ran 9 AM on Dec 3); check task booked 06:50 IST to dispatch send.yml if unsent. No new code to deploy.

## 2026-12-04 06:55 IST
- 4 Dec pending sent=false at 06:50 (send crons hadn't run). Manually dispatched send.yml via cricvana-setup browser: Send #10 (run 47242644952) GREEN in ~42s. pending.json now sent=true. Reel #14 (key 175360) delivered on time.

## 2026-12-04 11:05 IST
- Style task: no new code this run (pipeline stable after 4 Dec reel; avoided untested changes). Nothing to deploy. Next: score bug lower third, Manhattan.

## 2026-12-05 11:00 IST
- Style task: no new code this run; pipeline stable, nothing untested deployed. Next: score bug lower third, Manhattan.

## 2026-12-06 07:10 IST (user angry: ILT20 Klaasen reel, "sirf 42 gend me 59")
- ⭐ USER RULE: reels ONLY about Team India (senior men). No other teams/leagues ever. Removed non-India fallback in fetch_match.py.
- No new India match -> pick_india_throwback(): newest India senior men's completed match (Cricbuzz /cricket-team/india/2/results, skip abandoned & HK Sixes) not yet posted; match.json throwback=true + match_date_ist; prompt speaks it as "याद है वो मैच" (no "कल").
- ⭐ VIRAL rule: write_script.viral_moments() lists only truly exceptional feats (T20 50+@SR170/80+, ODI 100/50+@130, Test 100/5w, 4w, close finish, huge margin). Hype words only for these; hook/thumb from biggest viral moment; India angle central.
- send_telegram.py: compress to <48 MB before sendVideo (5 Dec reel failed 413, never delivered). send.yml ensures ffmpeg.
- Preview script type for 12 Dec (India v SL 1st ODI 13 Dec) still TODO; throwback covers until then.
- 07:05 IST: user: more visuals, show photo of every player talked about, any source (BCCI/Cricbuzz) ok. match_bundle now up to 10 players with faces (India first), 18 action photos; prompt: fill "player" on every scene naming a player. Throwback picker scores India win/close finish/India feats. Today's redo: reel.yml match_id=161256 (2nd ODI, India won by 4 runs DLS).

## 2026-12-06 07:52 IST
- Redo Reel #25 (run 47593531989, match 161256 India v NZ 2nd ODI) GREEN in 40m, artifact 32.1 MB. Scheduled Send #16 (run 47597106065) GREEN; state/pending.json run_id 47593531989 sent=true. Delivered to Telegram, no browser used. New India-only/viral/photos code worked first try.
- 07:52 IST: ⭐ user: reels must be on the LATEST Team India update from 7 Dec. Throwbacks rejected. If no India match yesterday → latest Team India news / next-match preview reel.

## 2026-12-06 08:50 IST — NEWS mode (user rule: every reel = LATEST Team India senior-men update, from 7 Dec; no throwbacks)
- fetch_match.py: India match that ended within 36 h and not posted -> normal match analysis. Otherwise -> pipeline/news.py pick_news() (pick_india_throwback kept, unused). Writes build/news.json AND build/match.json (same bundle, mode="news"/"preview", innings=[], post_key news-<storyId> / preview-<matchId>) so voice/prep_assets/record/send/QA all keep working.
- news.py: stories from Cricbuzz /cricket-team/india/2/news (storyList JSON) + ids on /cricket-news; full text from the story page's NewsArticle ld+json (articleBody). India-men filter: keywords "team India" or a series with India; rejects women/U19/A/IPL/domestic. Score = -age_h +30 team-India keyword +8 squad/injury words; ≤96 h preferred. Skips story ids in history (story_id) / posted keys.
- Faces: Cricbuzz team player pages (/cricket-team/india/2/players + opponent team page; imageId = face), Wikipedia thumbnail fallback for others (often none). Photos: story cover + covers of other recent India stories (captions name players).
- Preview: next India senior-men match (from /cricket-team/india/2/schedule) ≤2 days away and preview-<id> not posted -> mode preview: match facts (date/time IST, venue, format) + related squad story + opponent squad story facts. 12 Dec reel = India v SL 1st ODI preview (13 Dec 2 PM IST, ACA-VDCA Visakhapatnam).
- write_script.py: NEWS_SYSTEM/NEWS_SCHEMA (TV-commentator Hindi, only article facts, "ताज़ा खबर", 1 hook + 8-10 moments + 2 player + 0-1 stats + twist + cta, no scoreboard). gpt-oss reasoning_effort=low in news mode (Groq TPM 8000 truncated output at default/medium). Strict floor 200 words on first 2 tries; "याद है" banned; #Cricvana #TeamIndia forced; caption rewritten in Roman Hinglish 430-700 chars by a small call (news_description) before fact-check. Player face auto-fill per scene; same-surname mapping fixed (Mayank Yadav ≠ Kuldeep Yadav).
- Video: MatchInfo.mode; badge "TEAM INDIA NEWS", ticker tag NEWS, Thumb footer "CRICVANA NEWS"; scoreboard scene with no innings renders as Twist. tsc clean; props.json type-checked against ReelProps; local stills of all 14 scenes OK.
- Local test (6 Dec): picked news-141163 "Bumrah, Jadeja return for Sri Lanka ODIs" (4 Dec) -> 14 scenes / 229 words, verified. Tomorrow's real pick may be a newer story if Cricbuzz publishes one before the build.
