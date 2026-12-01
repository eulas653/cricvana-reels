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
