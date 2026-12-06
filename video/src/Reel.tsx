import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, interpolate, Img} from 'remotion';
import {C, glow, ORB, TEKO, FPS} from './theme';
import {Background} from './fx/Background';
import {Captions, Word} from './Captions';
import {LineTransition, WhipPan, Ticker, GradeCtx, isWicket} from './fx/Motion';
import {Hook, Scoreboard, Player, Stats, Twist, Cta, Moment, Scene, MatchInfo, Imgs, badgeText} from './scenes/Scenes';

export type ReelProps = {
  match: MatchInfo;
  scenes: Scene[];
  timeline: {file: string; dur: number; words: Word[]}[];
  images: Imgs;
  music?: string;
  sfx?: {whoosh?: string | string[]; hit?: string | string[]; tick?: string; glitch?: string};
  captionStyle?: number;
  hue?: number;
  variant?: number;
  grade?: number;
};

const PAD = 0.12; // seconds of breathing room after each scene's voice
export const sceneFrames = (p: ReelProps) => p.timeline.map((t) => Math.ceil((t.dur + PAD) * FPS));
export const totalFrames = (p: ReelProps) => sceneFrames(p).reduce((a, b) => a + b, 0) + 10;

const ACCENTS: Record<string, string> = {hook: C.pink, scoreboard: C.cyan, player: C.lime, stats: C.cyan, twist: C.red, cta: C.pink, moment: C.gold};

const TopBar: React.FC<{m: MatchInfo; progress: number}> = ({m, progress}) => (
  <>
    {/* progress bar removed (user, 1 Dec 2026): no hint of how long the reel is, so people rewatch */}
    <div style={{position: 'absolute', top: 60, left: 50, right: 50, display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
        <Img src={staticFile('brand/logo.png')} style={{width: 92, height: 92, borderRadius: 46, border: `3px solid ${C.red}`, boxShadow: glow(C.red, 0.5)}} />
        <div style={{fontFamily: ORB, fontWeight: 900, fontSize: 44, color: '#fff', letterSpacing: 4, textShadow: glow(C.red, 0.5)}}>CRICVANA</div>
      </div>
      <div style={{fontFamily: TEKO, fontSize: 48, color: '#fff', padding: '4px 24px', borderRadius: 14, border: `2px solid ${C.cyan}`, background: '#05060faa', boxShadow: `0 0 20px ${C.cyan}66`}}>
        {badgeText(m)}
      </div>
    </div>
  </>
);

// Soft coloured light leak sweeping across the frame (film-style).
const LightLeak: React.FC<{i: number}> = ({i}) => {
  const f = useCurrentFrame();
  const x = interpolate(f % 120, [0, 120], [-60, 160]);
  const col = [C.pink, C.cyan, C.gold, C.lime][i % 4];
  return <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: 'screen', opacity: 0.18,
    background: `radial-gradient(ellipse 40% 60% at ${x}% ${30 + (i % 3) * 20}%, ${col}, transparent 70%)`}} />;
};

// Flash + zoom-blur transition at each cut.
const Transition: React.FC = () => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 3, 8], [0.9, 0.5, 0], {extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{background: `radial-gradient(circle, #fff 0%, ${C.cyan}88 40%, transparent 75%)`, opacity: o, pointerEvents: 'none'}} />;
};

const SceneView: React.FC<{s: Scene; p: ReelProps; i: number; dur: number}> = ({s, p, i, dur}) => {
  const accent = ACCENTS[s.type] || C.cyan;
  const f = useCurrentFrame();
  const enter = interpolate(f, [0, 8], [1.15, 1], {extrapolateRight: 'clamp'});
  // keep visuals moving: a zoom "punch" every ~1.5s, slow camera drift and sway
  const beat = f % 45;
  const punch = f > 10 ? interpolate(beat, [0, 3, 14], [1.045, 1.0, 1.0], {extrapolateRight: 'clamp'}) : 1;
  const drift = 1 + f * 0.0006;
  const sway = Math.sin(f / 40 + i) * 0.6;
  const pick = (x: any, k: number) => (Array.isArray(x) ? x[k % x.length] : x);
  const whoosh = pick(p.sfx?.whoosh, i), hit = pick(p.sfx?.hit, i);
  const words = p.timeline[i].words;
  let body: React.ReactNode = null;
  switch (s.type) {
    case 'hook': body = <Hook s={s} img={p.images} variant={p.variant || 0} />; break;
    case 'scoreboard': body = !p.match.innings.length ? <Twist s={s} variant={(p.variant || 0) + i} /> : <Scoreboard s={s} m={p.match} img={p.images} variant={(p.variant || 0) + (p.grade || 0)} dur={dur} />; break;
    case 'player': body = <Player s={s} img={p.images} i={i} accent={i % 2 ? C.lime : C.gold} variant={p.variant || 0} />; break;
    case 'moment': body = <Moment s={s} img={p.images} accent={[C.gold, C.cyan, C.pink][i % 3]} variant={(p.variant || 0) + i} />; break;
    case 'stats': body = <Stats s={s} accent={accent} variant={(p.variant || 0) + i} m={p.match} img={p.images} />; break;
    case 'twist': body = <Twist s={s} variant={(p.variant || 0) + i} />; break;
    case 'cta': body = <Cta s={s} variant={(p.variant || 0) + (p.grade || 0)} />; break;
    default: body = <Hook s={s} img={p.images} />;
  }
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', inset: 0, filter: `hue-rotate(${p.hue || 0}deg)`}}><Background accent={accent} theme={p.grade || 0} /></div>
      <AbsoluteFill style={{transform: `scale(${enter * punch * drift}) rotate(${sway}deg)`}}>
        {s.type === 'player' && i > 0 ? <WhipPan dir={i % 2 ? 1 : -1}>{body}</WhipPan> : body}
      </AbsoluteFill>
      <LightLeak i={i} />
      <Captions sceneType={s.type} words={words} style={p.captionStyle || 0} accent={[C.lime, C.gold, C.cyan][(p.captionStyle || 0) % 3]} />
      <Audio src={staticFile(p.timeline[i].file)} />
      {whoosh && i > 0 ? <Audio src={staticFile(whoosh)} volume={0.45} /> : null}
      {hit && ['twist', 'hook', 'moment'].includes(s.type) ? <Sequence from={2}><Audio src={staticFile(hit)} volume={0.5} /></Sequence> : null}
      {p.sfx?.glitch && s.type === 'twist' ? <Audio src={staticFile(p.sfx.glitch)} volume={0.3} /> : null}
      {p.sfx?.tick && p.captionStyle === 1 ? words.map((w, k) => <Sequence key={k} from={Math.round(w.t * FPS)} durationInFrames={10}><Audio src={staticFile(p.sfx!.tick!)} volume={0.12} /></Sequence>) : null}
      {/* transition picked by scene type: data scenes get the light-line cut, wicket moments get the slice glitch (inside Moment), others the flash or line cut */}
      {i === 0 ? null : (s.type === 'stats' || s.type === 'scoreboard' || (s.type === 'moment' && !isWicket(s) && ((p.variant || 0) + i) % 2 === 1))
        ? <LineTransition color={accent} seed={'lt' + i} /> : <Transition />}
    </AbsoluteFill>
  );
};

// Broadcast ticker: real match facts only, shown on data/moment scenes (never on hook, player, twist, cta: keeps them clean)
const TICKER_SCENES = ['moment', 'stats', 'scoreboard'];
const tickerText = (m: ReelProps['match']) =>
  [m.desc && m.series ? `${m.desc}, ${m.series}` : m.desc || m.series, ...m.innings.map((i) => `${i.short} ${i.runs}/${i.wickets} (${i.overs} ov)`), m.status, m.venue]
    .filter(Boolean).join('   •   ');
const tickerOpacity = (p: ReelProps, f: number) => {
  const frames = sceneFrames(p);
  let start = 0;
  for (let i = 0; i < frames.length; i++) {
    const end = start + frames[i];
    if (f < end) {
      if (!TICKER_SCENES.includes(p.scenes[i].type)) return 0;
      const prevOn = i > 0 && TICKER_SCENES.includes(p.scenes[i - 1].type);
      const nextOn = i + 1 < frames.length && TICKER_SCENES.includes(p.scenes[i + 1].type);
      const a = prevOn ? 1 : Math.min(1, (f - start) / 8);
      const b = nextOn ? 1 : Math.min(1, (end - f) / 8);
      return Math.max(0, Math.min(a, b));
    }
    start = end;
  }
  return 0;
};

export const Reel: React.FC<ReelProps> = (p) => {
  const f = useCurrentFrame();
  const frames = sceneFrames(p);
  const total = totalFrames(p);
  let start = 0;
  return (
    <AbsoluteFill style={{background: C.bg}}>
      {p.scenes.map((s, i) => {
        const from = start; start += frames[i];
        return <Sequence key={i} from={from} durationInFrames={frames[i] + (i === p.scenes.length - 1 ? 10 : 0)}><GradeCtx.Provider value={p.grade || 0}><SceneView s={s} p={p} i={i} dur={frames[i]} /></GradeCtx.Provider></Sequence>;
      })}
      {p.music ? <Audio src={staticFile(p.music)} volume={(fr) => interpolate(fr, [0, 15, total - 30, total], [0, 0.13, 0.13, 0], {extrapolateRight: 'clamp'})} loop /> : null}
      <TopBar m={p.match} progress={f / total} />
      <Ticker text={tickerText(p.match)} color={[C.cyan, C.gold, C.lime][(p.variant || 0) % 3]} opacity={tickerOpacity(p, f)} globalFrame={f} total={total} tag={p.match.mode ? 'NEWS' : 'MATCH'} />
    </AbsoluteFill>
  );
};
