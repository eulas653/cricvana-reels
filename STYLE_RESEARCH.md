# Cricvana style research (daily 11 AM task)
Rule: sirf style/technique seekhna — kisi ka footage, music ya graphics package copy nahi. Assets sirf free-commercial (Google Fonts, Mixkit/Pixabay).

## Tracked editors / channels (rotate 2-3 per day, pick NEW videos)
| Source | Kya seekhna | Last checked |
|---|---|---|
| SalimEdits (YouTube) — sports "kinetic edit" breakdowns | transitions, glitch, shake | 2026-12-01 |
| Paper Puppet Network (YouTube) — Remotion motion techniques | kinetic type, parallax, data staging | 2026-12-01 |
| MoSidd (YouTube) — Remotion Vox-style data chart/timeline | data charts, timelines | (next) |
| Ag Motion Designs (YouTube) — AE text/kinetic typography | text animators, easing | 2026-12-02 |
| Denys_Motion (YouTube) — AE typography range-selector reveals | tracking/opacity reveals | 2026-12-02 |
| Ben Marriott (YouTube) — AE motion design fundamentals | easing, shape layers | (next) |
| ICC / IPL / Star Sports broadcast packages (YouTube highlights) | score bug, lower thirds, wipes | (next) |
| SVG (sportsvideo.org) scorebug/broadcast design articles | hierarchy, legibility, motion-as-function | 2026-12-02 |
| Sky Sports Cricket graphics | data graphics, worm/Manhattan | (next) |
| RenderComp blog — Remotion sports broadcast graphics | stats cards, rankings | (next) |
| Matt Penny (Applied AI) — "Stop AI motion graphics looking like slop" | iteration loop, inspiration refs | (next) |

Note: sandbox se YouTube download (yt-dlp) 403 deta hai. Kaam karne wala raasta: analyze_video tool se transcript + moderncreator.app breakdown pages ke frame JPGs (modcreator-cdn.b-cdn.net/<slug>/frames/frame_00NN.jpg) download karke read_file se dekhna.

## Learned (sirf nayi premium cheezein, date + source)

### 2026-12-01
- **Line (streak) transition** — cut par horizontal light lines 0 → 100 → 0 grow, B&W + glow, har keyframe extreme ease (graph editor handles end tak). ~8-10 frames. Source: SalimEdits, "The Kinetic Edit Breakdown" https://www.youtube.com/watch?v=HufBgs--Fzg (breakdown: https://moderncreator.app/2026-03-23-salimedits-the-kinetic-edit-breakdown-4-after-effects-techniques-behind-sports-highlight-transitions). → `LineTransition` (data scenes ke cut par).
- **Beat glitch cut** — 1-frame duplicate clips + inverted masks (slices) beat par; footage ka look nahi badalta. Same source. → `SliceGlitch` (wicket moments).
- **Wiggle camera shake with envelope** — wiggle(freq, slider), slider 0 → 70 → 0 keyframed + eased, impact par hi shake. Same source. → `useShake`/`Shake` (wicket, twist).
- **Stressed words land on the voice** — kinetic type me har word fade nahi, "land" hota hai; ek stressed word bada/accent. Mask se phrase frame ke andar se aata hai. Source: Paper Puppet Network, "Code Gets a Camera: 12 Motion Graphics Techniques in Remotion" https://www.youtube.com/watch?v=U9xnR84ZX98 → `KineticText`, `MaskReveal`.
- **Parallax depth planes** — alag planes alag speed (foreground fast, bg slow), movement chhota taaki edges na dikhein; soft foreground shape lens ke paas se guzarti hai. Same source. → `ForegroundBokeh` + bg photo pan + card (player scenes).
- **Data staged, not pasted** — cards breathing at different depths, real numbers. Same source. → Scorecard scroll / VS card / column chart.
- **Art-direction register** — palette + material + typography + motion ek saath badlo (sirf filter nahi). Same source. → per-reel colour grade (`GRADES`) + variant rotation.
- Trends (week of 25-30 Nov 2026): transition akela ab extra views nahi deta (Blossom data, https://blossai.com/blog/are-transition-videos-dead) → 1-2 transition styles per reel, clean; key moment ko "land" hone do (hold), har cut par kuch naya ho (https://mahsan.app/library/motion/short-form-video-editing/). Safe zone reels: 90-990 px horizontal, 250-1480 px vertical (https://przemyslawfilipiak.com/en/blog/instagram-reels-safe-zone-captions-and-plates).

### 2026-12-02
- **Range-selector reveal** — Position + Tracking animator, Range Selector offset sweep, cropped window, easy-ease speed graph; text window ke neeche se uthta, tracking tight hoti. Source: Denys_Motion "Cinematic Text Reveal in After Effects" https://www.youtube.com/watch?v=Kbgqekh_oK0 → `RangeReveal` (word-level, Devanagari safe).
- **Glossy orb depth background** — gradient ramp + bevel-wale soft orbs wiggle() pe, kuch text ke peeche kuch aage; CC Ball Action particle grid twist = time*2 + lens blur; curves se rich colour. Same source. → `OrbsBackground` theme.
- **Trim-path everything** — strokes end 0→100 draw-on, layers me offset stagger, dashed stroke ka offset animate (marching), centre se burst lines (stroke size/width keyed), lambi soft drop shadow depth ke liye. Source: Ag Motion Designs "Creative Animation in After Effects" https://www.youtube.com/watch?v=hKCKFus75WY → donut/chase ring draw-on, `BurstLines`, `DashFrame`, card shadows.
- **Broadcast data hierarchy** — sabse zaroori number pehle aur sabse bada, tabular numerals (aligned), legibility > decoration, motion functional (temporary hierarchy). Source: SVG "Designing the Modern Scorebug" https://www.sportsvideo.org/2026/06/09/designing-the-modern-scorebug-how-broadcast-graphics-teams-are-rethinking-the-most-important-element-on-screen/ → donut/chase/ladder me tabular-nums, ek hero number.
- Trends (week of 1 Dec 2026): "all-or-nothing editing" — ya raw yapping ya fully polished cinematic, beech wala sabse kam views; cinematic me 2-second rule (har ~2 s kuch badle) (https://www.socialmediaexaminer.com/reels-edits-tiktok-conversion-features-and-industry-news/). Graphic tab aaye jab shabd bola jaye, ek samay me ek moving cheez (https://makemoonshot.co/blog/motion-graphics-for-reels). Cricvana = fully polished side.
