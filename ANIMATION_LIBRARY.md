# Cricvana animation library (⭐ user rule, 1 Dec 2026)
Har reel banne se pehle check: script ke scene types ke liye niche ki animations available hain aur style premium/consistent hai.
Status: [x] = repo me hai, [ ] = banana hai (11 AM task roz jitni ho sake utni banaye; har animation scene type/data ke hisaab se jahan fit ho wahan auto-use).

## ⭐ Design rules (har change aur har janch me follow karo — user rules, 1 Dec 2026)
1. Har cheez animated: koi bhi element static nahi — har text, card, photo, number, bar, logo ka entry + subtle idle motion + exit (easing ke saath, jhatka nahi).
2. Look clean + stylish: ek scene me max 2-3 text elements, bada saaf typography, consistent color theme, khali jagah (breathing room) rakho; style rich ho par bheed nahi.
3. Koi overlap nahi: captions zone (y ~1560-1700) me scene ka koi element nahi; har element apne safe zone me (top 120-1500 scene content, bottom 260 px Facebook UI ke liye khali); exit hone se pehle agla element usi jagah na aaye.
4. Voice gaps: scenes ke beech 0.12 s, andar ki lambi chuppi 0.3 s tak compress; voice kabhi overlap na ho (har scene apni audio ke baad hi khatam).
5. Har reel ke baad contact sheet check: https://raw.githubusercontent.com/eulas653/cricvana-reels/main/qa/contact.jpg (har scene ke 2 frames) ko download karke read_file se dekho — overlap, kata text, galat Devanagari, static/khali frame mile to code fix karo aur STATUS.md me likho.

6. Hook: पहला frame ही धमाकेदार — बड़ा नंबर/चेहरा + impact SFX + zoom-punch, 0.3 s के अंदर motion; कोई intro/logo screen पहले नहीं. Top progress bar/timer कभी नहीं (user rule) ताकि लोग reel दोबारा देखें.
7. SFX अच्छे से: हर transition पर whoosh, wicket/बड़े नंबर पर impact/boom, twist से पहले riser, counter पर tick, card आने पर swoosh; music voice के नीचे duck (voice हमेशा साफ), SFX voice से तेज़ नहीं, हर 1-2 s पर नहीं — सिर्फ जहाँ पल है. Sirf free-commercial SFX (Mixkit/Pixabay).

8. Human-edited feel: har scene ki timing aur cut alag (ek jaisa robotic rhythm nahi), beat par cut, cut/zoom voice ke ज़ोर वाले शब्द पर, voice me commentator jaisa utaar-chadhaav, template jaisa repeat look nahi. (Facebook ka AI label ON hi rahega — wo policy hai, quality ka sawal nahi.)

## Text
- [x] Word-pop captions  - [x] Typewriter  - [x] Highlight-box  (Captions.tsx, captionStyle per reel)
- [x] Kinetic typography — `KineticText` (fx/Motion.tsx): word-by-word land, stressed word (number/longest) bada + accent. Kahan: hook headline (variant 1), twist headline (odd variant), partnership title.
- [x] Mask/wipe text reveal — `MaskReveal`: text mask ke andar se uthta hai + accent bar sweep. Kahan: hook (variant 2), scorecard/worm/VS titles.
- [x] Number counter roll-up — `CountUp` (fx/Neon.tsx). Kahan: scoreboard scores, player stat, stats bars, VS card, column chart, partnership.
- [x] Split-letter stagger — `SplitLetters` (sirf Latin; Devanagari kabhi split nahi). Kahan: player name (odd variant).
- [x] Text scroll / marquee ticker — `Ticker`: asli match facts (series, scores, result, venue). Kahan: moment/stats/scoreboard scenes (hook/player/twist/cta clean).

## Cricket data graphics (scenes/Data.tsx — sirf data ke asli numbers)
- [x] Scorecard scroll — `ScorecardScroll`: har innings header + top 3 batters + top 2 bowlers, rows slide-in, top scorer gold highlight, content lamba ho to vertical scroll. Kahan: scoreboard scene (variant 1, aur variant 2 jab worm possible na ho).
- [x] Worm chart — `WormChart`: (0,0) → har fall of wicket (over, score) → final total, line draw-on, wicket dots. Kahan: scoreboard scene variant 2, sirf limited-overs (≤2 innings, FOW data ho).
- [x] Partnership bar fill — `PartnershipBars`: 10/25-run segments light up + counter. Kahan: stats scene jiske title/label me साझेदारी/partnership/stand ho.
- [x] VS / head-to-head split card — `VsCard`: diagonal split, flag/face agar label team/player se match kare, VS badge spin + light sweep, aage wale par ▲. Kahan: stats scene with exactly 2 values (even variant+index).
- [x] Column chart — `ColumnChart`: 3-4 values vertical bars spring se. Kahan: stats with 3-4 values (odd variant+index). (Asli Manhattan nahi — uske liye over-by-over data chahiye.)
- [x] Runs-source donut — `RunsDonut` (scenes/Data2.tsx): har innings ke runs: चौके/छक्के/दौड़कर/एक्स्ट्रा, trim-path segment draw-on + counter + burst. Data check: 4s*4+6s*6+extras ≤ total, warna skip. Kahan: scoreboard scene (looks rotation).
- [x] Chase meter / required ring — `ChaseMeter`: 2nd innings runs vs target (inn1+1) radial gauge + ticks + counter, jeet par gold burst. Sirf limited-overs, aur result text se exact reconcile (DLS/tie/no-result skip). Kahan: scoreboard scene (looks rotation).
- [x] Partnership ladder — `PartnershipLadder`: innings ki saari partnerships (1st-10th) bars, narration wali highlight gold + light sweep + pair name. Sirf jab scene ka number us innings ki asli partnership ho. Kahan: partnership stats scene (odd variant; even = purana PartnershipBars).
- Scoreboard looks ab data ke hisaab se list: classic / scroll / worm / donut / chase → `(variant+grade) % looks` (har reel alag).
- [ ] Over-by-over Manhattan bars (needs per-over runs from Cricbuzz overs API)  - [ ] Wagon wheel lines (needs shot data)
- [ ] Live score bug / lower third  - [ ] Required-rate meter / win-probability swing  - [ ] Ball-by-ball timeline of final over (needs commentary data)

## Motion / After Effects style (fx/Motion.tsx)
- [x] 3D player card  - [x] Neon/glow  - [x] Slow pan on photo (Ken Burns)
- [x] Light sweep — `LightSweep`: moment photo, scorecard headers, VS badge, column bars.
- [x] Glitch & RGB split cut — `SliceGlitch` (slices + RGB) + purana `Glitch`. Kahan: wicket moments (auto `isWicket`: विकेट/आउट/बोल्ड/कैच/LBW…), hook/twist text.
- [x] Whip-pan / motion blur entry — `WhipPan`. Kahan: player scenes.
- [x] Line (streak) transition — `LineTransition`. Kahan: stats/scoreboard cuts, non-wicket moments har dusre cut par.
- [x] Camera shake on wicket — `useShake` (wiggle + 0→peak→0 envelope). Kahan: wicket moments, twist.
- [x] Parallax depth — bg action photo (slow pan) + 3D card + `ForegroundBokeh` (fast). Kahan: player scenes with action photo. [ ] photo cut-out layers (needs segmentation).
- [x] Shape/line reveal — `Brackets` corner draw-on. Kahan: har moment photo frame.
- [x] Color grade per theme — `GRADES` (4 CSS grades) via `grade` prop = (n//3)%4, variant = n%3 → 12 alag combos.
- [x] Speed ramp on key photo — `rampScale` (fx/Craft.tsx): fast push-in 1.5→1.12 phir slow creep. Kahan: hook photo (har reel), wicket moments.
- [x] Radial burst lines (trim-path) — `BurstLines`. Kahan: player stat number land, donut total, chase complete.
- [x] Marching dashed frame — `DashFrame` (draw-on phir dashes ghoomte). Kahan: CTA question box (odd variant+grade).
- [x] Range-selector text reveal — `RangeReveal`: shabd mask ke neeche se uthte, blur→sharp, tracking tight hoti (Devanagari kabhi letter-split nahi). Kahan: CTA headline (odd), chase meter result line.
- [x] New background theme "studio depth" — `OrbsBackground`: glossy orbs wiggle drift + twisting particle grid + vignette. Kahan: odd `grade` reels (even = purana neon grid arena).
- [ ] Particle swarm / morph  - [ ] Score bug lower third

## Auto-choice map (scene → style)
hook → zoom-punch + (glitch neon | kinetic | mask reveal) by variant · moment → wipe + brackets + light sweep; wicket → shake + slice glitch · player → whip-pan + parallax + 3D card + (neon | split letters) · stats → partnership bars | VS card | column chart | bars (data se) · scoreboard → classic | scorecard scroll | worm · twist → wiggle shake + (neon | kinetic) · cta → follow pulse.
Local still test: `LD_LIBRARY_PATH=/workspace/work/libs/root/usr/lib/aarch64-linux-gnu node video/_stills.mjs <props> <outdir> 20,80` (4 missing chrome libs extracted from Debian .debs, no root needed).
