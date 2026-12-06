// After-Effects style motion toolkit (added 1 Dec 2026, daily upgrade task).
// Techniques learned from: SalimEdits "Kinetic Edit Breakdown" (line transition, beat glitch cuts, wiggle shake
// with an amplitude envelope 0 -> peak -> 0) and Paper Puppet Network "Code Gets a Camera" (stressed words land on
// the voice, mask reveals from inside the frame, parallax depth planes, data staged on breathing cards).
// Only technique is reused, never anyone's footage/graphics.
import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, Easing, random, spring, useVideoConfig} from 'remotion';
import {noise2D} from '@remotion/noise';
import {C, glow, TEKO} from '../theme';

const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};

// ---- Wiggle camera shake with eased amplitude envelope (AE: wiggle(freq, slider), slider keyed 0 -> amp -> 0)
export const useShake = (start = 0, amp = 26, len = 16, freq = 0.45, seed = 'sh') => {
  const f = useCurrentFrame() - start;
  if (f < 0 || f > len) return {x: 0, y: 0, r: 0};
  const env = f < 3 ? interpolate(f, [0, 3], [0, 1], {easing: Easing.out(Easing.cubic)}) : interpolate(f, [3, len], [1, 0], {easing: Easing.in(Easing.quad), ...clamp});
  return {
    x: noise2D(seed + 'x', f * freq, 0) * amp * env,
    y: noise2D(seed + 'y', 0, f * freq) * amp * 0.7 * env,
    r: noise2D(seed + 'r', f * freq, f * freq) * 1.4 * env,
  };
};

export const Shake: React.FC<{children: React.ReactNode; start?: number; amp?: number; len?: number; seed?: string}> = ({children, start = 0, amp = 26, len = 16, seed = 'sh'}) => {
  const s = useShake(start, amp, len, 0.45, seed);
  return <AbsoluteFill style={{transform: `translate(${s.x}px, ${s.y}px) rotate(${s.r}deg)`}}>{children}</AbsoluteFill>;
};

// ---- Line (streak) transition: horizontal light lines grow 0 -> 100 -> 0 around the cut, glow, eased
export const LineTransition: React.FC<{color?: string; len?: number; seed?: string}> = ({color = C.cyan, len = 10, seed = 'ln'}) => {
  const f = useCurrentFrame();
  if (f > len) return null;
  const k = interpolate(f, [0, len * 0.35, len], [1, 0.85, 0], {easing: Easing.bezier(0.7, 0, 0.3, 1), ...clamp});
  const lines = new Array(18).fill(0).map((_, i) => {
    const y = random(`${seed}y${i}`) * 1920;
    const h = 3 + random(`${seed}h${i}`) * 18;
    const w = (0.25 + random(`${seed}w${i}`) * 0.9) * 1080 * k;
    const x = random(`${seed}x${i}`) * 1080 - w / 2;
    const col = i % 5 === 0 ? color : '#ffffff';
    return <div key={i} style={{position: 'absolute', left: x, top: y, width: w, height: h, background: col, boxShadow: `0 0 18px ${color}`, opacity: 0.4 + 0.45 * k}} />;
  });
  return <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: 'screen'}}>
    <AbsoluteFill style={{background: '#000', opacity: 0.25 * k, mixBlendMode: 'normal'}} />
    {lines}
  </AbsoluteFill>;
};

// ---- Slice glitch cut: frame split into horizontal slices offset sideways + RGB split, only for a few frames
export const SliceGlitch: React.FC<{children: React.ReactNode; frames?: number[]; seed?: string}> = ({children, frames = [0, 1, 2, 3, 4], seed = 'sg'}) => {
  const f = useCurrentFrame();
  const on = frames.includes(f);
  if (!on) return <AbsoluteFill>{children}</AbsoluteFill>;
  const cuts = [0, 0.18, 0.33, 0.52, 0.64, 0.81, 1];
  return (
    <AbsoluteFill>
      {cuts.slice(0, -1).map((a, i) => {
        const b = cuts[i + 1];
        const dx = (random(`${seed}${f}_${i}`) - 0.5) * 120;
        return <AbsoluteFill key={i} style={{clipPath: `inset(${a * 100}% 0 ${(1 - b) * 100}% 0)`, transform: `translateX(${dx}px)`,
          filter: i % 2 ? 'drop-shadow(8px 0 0 #ff0040) drop-shadow(-8px 0 0 #00e5ff)' : undefined}}>{children}</AbsoluteFill>;
      })}
    </AbsoluteFill>
  );
};

// ---- Whip-pan entry: content flies in sideways with directional (motion) blur, expo ease-out
export const WhipPan: React.FC<{children: React.ReactNode; dir?: 1 | -1; len?: number}> = ({children, dir = 1, len = 8}) => {
  const f = useCurrentFrame();
  const k = interpolate(f, [0, len], [1, 0], {easing: Easing.out(Easing.exp), ...clamp});
  const blur = k * 18;
  return <AbsoluteFill style={{transform: `translateX(${dir * 700 * k}px) skewX(${-dir * 8 * k}deg)`, filter: blur > 0.5 ? `blur(${blur}px)` : undefined}}>{children}</AbsoluteFill>;
};

// ---- Kinetic typography: word by word, alternating directions, the stressed word (number / key word) lands bigger in accent
export const KineticText: React.FC<{text: string; size: number; color?: string; accent?: string; delay?: number; stagger?: number; font?: string; weight?: number}> =
  ({text, size, color = '#fff', accent = C.gold, delay = 0, stagger = 4, font = TEKO, weight = 700}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const words = text.split(/\s+/).filter(Boolean);
  // stressed word: one with a digit, else the longest
  let stress = words.findIndex((w) => /[0-9०-९]/.test(w));
  if (stress < 0) stress = words.reduce((bi, w, i) => (Array.from(w).length > Array.from(words[bi]).length ? i : bi), 0);
  return (
    <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'baseline', gap: `0 ${size * 0.22}px`, lineHeight: 1.05}}>
      {words.map((w, i) => {
        const s = spring({frame: f - delay - i * stagger, fps, config: {damping: i === stress ? 9 : 14, stiffness: 170}});
        const dirs = [[0, 1], [-1, 0], [0, -1], [1, 0]][i % 4];
        const off = (1 - s) * size * 0.9;
        const big = i === stress;
        return <span key={i} style={{display: 'inline-block', fontFamily: font, fontWeight: weight, fontSize: big ? size * 1.18 : size,
          color: big ? accent : color, opacity: Math.min(1, s * 1.6),
          transform: `translate(${dirs[0] * off}px, ${dirs[1] * off}px) scale(${interpolate(s, [0, 1], [big ? 1.8 : 0.6, 1])})`,
          textShadow: big ? glow(accent, 0.7) : '0 6px 0 #000, 0 0 24px #000a'}}>{w}</span>;
      })}
    </div>
  );
};

// ---- Mask / wipe reveal: text rises from inside a mask while an accent bar sweeps across
export const MaskReveal: React.FC<{children: React.ReactNode; delay?: number; color?: string; dur?: number}> = ({children, delay = 0, color = C.cyan, dur = 14}) => {
  const f = useCurrentFrame() - delay;
  const k = interpolate(f, [0, dur], [0, 1], {easing: Easing.bezier(0.16, 1, 0.3, 1), ...clamp});
  const bar = interpolate(f, [0, dur * 0.6, dur * 1.2], [0, 1, 1], clamp);
  const barOut = interpolate(f, [dur * 0.6, dur * 1.2], [0, 1], clamp);
  return (
    <div style={{position: 'relative', overflow: 'hidden', padding: '6px 10px'}}>
      <div style={{transform: `translateY(${(1 - k) * 110}%)`, opacity: f < 0 ? 0 : 1}}>{children}</div>
      <div style={{position: 'absolute', top: 0, bottom: 0, left: `${barOut * 100}%`, width: `${(bar - barOut) * 100}%`, background: color, boxShadow: glow(color, 0.5)}} />
    </div>
  );
};

// ---- Split-letter stagger (Latin names only: Devanagari must never be split into letters)
export const SplitLetters: React.FC<{text: string; size: number; color?: string; delay?: number; font?: string}> = ({text, size, color = C.lime, delay = 0, font = TEKO}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (/[\u0900-\u097F]/.test(text)) return <div style={{fontFamily: font, fontSize: size, color: '#fff', textShadow: glow(color, 0.8), textAlign: 'center'}}>{text}</div>;
  const letters = Array.from(text);
  return (
    <div style={{display: 'flex', justifyContent: 'center', perspective: 800, fontFamily: font, fontWeight: 700, fontSize: size, lineHeight: 1, color: '#fff'}}>
      {letters.map((ch, i) => {
        const s = spring({frame: f - delay - i * 1.6, fps, config: {damping: 13, stiffness: 160}});
        return <span key={i} style={{display: 'inline-block', whiteSpace: 'pre', opacity: Math.min(1, s * 1.5), textShadow: glow(color, 0.8),
          transform: `translateY(${(1 - s) * 60}px) rotateX(${(1 - s) * 90}deg)`}}>{ch}</span>;
      })}
    </div>
  );
};

// ---- Light sweep / sheen passing once over an element (AE: CC Light Sweep)
export const LightSweep: React.FC<{delay?: number; dur?: number; radius?: number | string}> = ({delay = 10, dur = 22, radius = 0}) => {
  const f = useCurrentFrame() - delay;
  if (f < 0 || f > dur) return null;
  const x = interpolate(f, [0, dur], [-40, 140], {easing: Easing.inOut(Easing.cubic)});
  return <div style={{position: 'absolute', inset: 0, borderRadius: radius, pointerEvents: 'none', mixBlendMode: 'screen',
    background: `linear-gradient(105deg, transparent ${x - 18}%, rgba(255,255,255,0.55) ${x}%, transparent ${x + 18}%)`}} />;
};

// ---- Corner brackets that draw on (shape/line reveal), broadcast framing
export const Brackets: React.FC<{w: number; h: number; color: string; delay?: number; arm?: number}> = ({w, h, color, delay = 4, arm = 90}) => {
  const f = useCurrentFrame() - delay;
  const k = interpolate(f, [0, 14], [0, 1], {easing: Easing.out(Easing.cubic), ...clamp});
  const breathe = 1 + Math.sin(Math.max(0, f) / 14) * 0.004;
  const L = arm * 2;
  const p = (d: string, i: number) => <path key={i} d={d} fill="none" stroke={color} strokeWidth={7} strokeLinecap="round" strokeDasharray={L} strokeDashoffset={L * (1 - k)} style={{filter: `drop-shadow(0 0 10px ${color})`}} />;
  const o = 6;
  return (
    <svg width={w + 2 * o} height={h + 2 * o} style={{position: 'absolute', left: -o, top: -o, overflow: 'visible', transform: `scale(${breathe})`, pointerEvents: 'none'}}>
      {[`M ${o} ${o + arm} L ${o} ${o} L ${o + arm} ${o}`, `M ${w + o - arm} ${o} L ${w + o} ${o} L ${w + o} ${o + arm}`,
        `M ${w + o} ${h + o - arm} L ${w + o} ${h + o} L ${w + o - arm} ${h + o}`, `M ${o + arm} ${h + o} L ${o} ${h + o} L ${o} ${h + o - arm}`].map(p)}
    </svg>
  );
};

// ---- Foreground bokeh plane (parallax: moves faster than the photo plane behind)
export const ForegroundBokeh: React.FC<{color: string; seed?: string}> = ({color, seed = 'bk'}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{pointerEvents: 'none'}}>
    {new Array(5).fill(0).map((_, i) => {
      const size = 160 + random(`${seed}s${i}`) * 220;
      const x = ((random(`${seed}x${i}`) * 1400 - f * (3 + i)) % 1500 + 1500) % 1500 - 210;
      const y = 200 + random(`${seed}y${i}`) * 1250;
      return <div key={i} style={{position: 'absolute', left: x, top: y, width: size, height: size, borderRadius: '50%',
        background: `radial-gradient(circle, ${i % 2 ? color : '#ffffff'}55, transparent 68%)`, filter: 'blur(14px)', opacity: 0.55}} />;
    })}
  </AbsoluteFill>;
};

// ---- Broadcast ticker (marquee) with real match facts
export const Ticker: React.FC<{text: string; color: string; opacity: number; globalFrame: number; total: number; tag?: string}> = ({text, color, opacity, globalFrame, total, tag = 'MATCH'}) => {
  if (opacity <= 0) return null;
  const item = `${text}   •   `;
  // no modulo wrap (a wrap would jump): scroll continuously, with enough copies for the whole reel
  const copies = Math.min(60, Math.ceil((total * 3.2 + 1400) / Math.max(200, item.length * 14)) + 1);
  const x = -(globalFrame * 3.2);
  return (
    <div style={{position: 'absolute', top: 172, left: 0, right: 0, height: 54, overflow: 'hidden', opacity,
      transform: `translateY(${(1 - opacity) * -30}px)`, background: 'linear-gradient(90deg, #05060fee, #0a1030dd, #05060fee)',
      borderTop: `2px solid ${color}`, borderBottom: `2px solid ${color}55`, boxShadow: `0 0 24px ${color}44`}}>
      <div style={{position: 'absolute', left: x + 140, top: 4, whiteSpace: 'nowrap', fontFamily: TEKO, fontWeight: 600, fontSize: 40, color: '#fff', letterSpacing: 1}}>
        {new Array(copies).fill(item).join('')}
      </div>
      <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, padding: '0 18px', display: 'flex', alignItems: 'center', background: color,
        fontFamily: TEKO, fontWeight: 700, fontSize: 36, color: '#05060f', letterSpacing: 2}}>{tag}</div>
    </div>
  );
};

// ---- Colour grade per reel (CSS "LUT"): 0 original punchy, 1 teal-orange film, 2 cool steel, 3 warm golden hour
export const GRADES = [
  'contrast(1.25) saturate(1.3) brightness(0.8)',
  'contrast(1.22) saturate(1.18) brightness(0.84) sepia(0.18) hue-rotate(-12deg)',
  'contrast(1.3) saturate(1.05) brightness(0.82) hue-rotate(10deg)',
  'contrast(1.18) saturate(1.35) brightness(0.86) sepia(0.28)',
];
export const GradeCtx = React.createContext(0);

// wicket / turning-point detector for automatic style choice
export const isWicket = (s: {headline?: string; narration?: string}) =>
  /विकेट|आउट|बोल्ड|कैच|स्टंप|wicket|\bout\b|bowled|lbw|stump|caught|run out/i.test(`${s.headline || ''} ${s.narration || ''}`);
