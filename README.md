# Cricvana Reels 🏏

Automatic Hindi cricket analysis reels for the **Cricvana** Facebook page.

Every hour GitHub Actions checks Cricbuzz. When a new men's match (India first, then other internationals and big leagues) finishes — or an India Test day reaches stumps — it:

1. pulls the full scorecard, key moments, expert wrap-up and action photos (`pipeline/cricbuzz.py`)
2. writes a hook → key moments → twist → CTA script with Groq, then fact-checks every claim against the data (`pipeline/write_script.py`)
3. records a natural Hindi voice-over with edge-tts (`pipeline/voice.py`)
4. renders a neon motion-graphics 9:16 reel + thumbnail with Remotion (`video/`)
5. sends video, thumbnail, title, description and hashtags to Telegram (`pipeline/send_telegram.py`)
6. remembers the match, title, hook and photos so nothing repeats (`state/`)

Max 2 reels a day; if no big match finished by 9 pm IST, it picks the best men's match of the day.
Run manually: Actions → Cricvana Reel → Run workflow (optionally with a Cricbuzz match id).
