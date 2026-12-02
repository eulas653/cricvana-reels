// Motion craft pack 2 (added 2 Dec 2026, daily upgrade task).
// Techniques learned (technique only, no footage/graphics copied):
//  - Denys_Motion "Cinematic Text Reveal in After Effects" (youtube.com/watch?v=Kbgqekh_oK0): text animator with Position +
//    Tracking driven by a Range Selector inside a cropped window, easy-ease speed graph; gradient background with soft glossy
//    orbs drifting on wiggle(), some in front and some behind; a slowly twisting particle grid with lens blur; curves for richness.
//  - Ag Motion Designs "Creative Animation in After Effects" (youtube.com/watch?v=hKCKFus75WY): shape strokes drawn with Trim Paths
//    (end 0 -> 100, offset stagger between layers), dashed strokes with an animated Trim/offset ("marching" dashes),
//    radial burst lines (stroke size + width keyed), soft long drop shadow for depth.
//  - SVG scorebug article (sportsvideo.org, 9 Jun 2026): hierarchy first, tabular numbers, motion as function.
import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, Easing, random} from 'remotion';
import {noise2D} from '@remotion/noise';
import {C, glow, NOTO} from '../theme';

const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
// AE easy-ease with a strong "speed graph" (fast out, long soft landing)
const EXPO = Easing.bezier(0.12, 0.9, 0.18, 1);

// ---- Range-selector reveal: whole words (never split Devanagari) rise from below a mask while tracking tightens
export const RangeReveal: React.FC<{text: string; size: number; color?: string; accent?: string; delay?: number; stagger?: number; font?: string}> =
  ({text, size, color = '#fff', accent = C.cyan, delay = 0, stagger = 3, font = NOTO}) => {
  const f = useCurrentFrame() - delay;
  const words = text.split(/\s+/).filter(Boolean);
  const all = interpolate(f, [0, 10 + words.length * stagger], [0, 1], {easing: EXPO, ...clamp});
  const gap = interpolate(all, [0, 1], [0.7, 0.24]); // tracking tightens as the range sweeps
  return (
    <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: `${gap}em`, rowGap: '0.05em', fontFamily: font, fontWeight: 800,
      fontSize: size, lineHeight: 1.12, color, textAlign: 'center'}}>
      {words.map((w, i) => {
        const k = interpolate(f, [i * stagger, i * stagger + 14], [0, 1], {easing: EXPO, ...clamp});
        const blur = (1 - k) * 8;
        return (
          <span key={i} style={{display: 'inline-block', overflow: 'hidden', padding: '0.08em 0.04em 0.14em'}}>
            <span style={{display: 'inline-block', transform: `translateY(${(1 - k) * 105}%)`, filter: blur > 0.3 ? `blur(${blur}px)` : undefined,
              textShadow: `0 10px 30px #000c, ${glow(accent, 0.35)}`}}>{w}</span>
          </span>
        );
      })}
    </div>
  );
};

// ---- Radial burst lines (trim-path draw: end runs out, start chases it), for a number landing
export const BurstLines: React.FC<{size?: number; color?: string; delay?: number; count?: number; seed?: string}> =
  ({size = 520, color = C.lime, delay = 0, count = 14, seed = 'bl'}) => {
  const f = useCurrentFrame() - delay;
  if (f < 0 || f > 26) return null;
  const R = size / 2;
  const end = interpolate(f, [0, 12], [0.28, 1], {easing: Easing.out(Easing.cubic), ...clamp});
  const start = interpolate(f, [5, 24], [0.28, 1], {easing: Easing.inOut(Easing.cubic), ...clamp});
  const w = interpolate(f, [0, 8, 24], [2, 9, 1], clamp);
  return (
    <svg width={size} height={size} style={{position: 'absolute', left: '50%', top: '50%', marginLeft: -R, marginTop: -R, overflow: 'visible', pointerEvents: 'none'}}>
      {new Array(count).fill(0).map((_, i) => {
        const a = (i / count) * Math.PI * 2 + random(seed + i) * 0.2;
        const len = 0.75 + random(seed + 'l' + i) * 0.25;
        const r1 = R * start * len, r2 = R * end * len;
        return <line key={i} x1={R + Math.cos(a) * r1} y1={R + Math.sin(a) * r1} x2={R + Math.cos(a) * r2} y2={R + Math.sin(a) * r2}
          stroke={i % 3 === 0 ? '#fff' : color} strokeWidth={w} strokeLinecap="round" style={{filter: `drop-shadow(0 0 8px ${color})`}} />;
      })}
    </svg>
  );
};

// ---- Dashed frame: draws on (trim path 0 -> 100) then the dashes march around the box
export const DashFrame: React.FC<{color: string; radius?: number; delay?: number; width?: number}> = ({color, radius = 30, delay = 0, width = 4}) => {
  const f = useCurrentFrame() - delay;
  const draw = interpolate(f, [0, 16], [0, 100], {easing: Easing.inOut(Easing.cubic), ...clamp});
  const dashed = interpolate(f, [16, 24], [0, 1], clamp);
  const common = {x: width / 2, y: width / 2, rx: radius, ry: radius, fill: 'none', stroke: color, strokeWidth: width, pathLength: 100,
    style: {width: `calc(100% - ${width}px)`, height: `calc(100% - ${width}px)`, filter: `drop-shadow(0 0 10px ${color})`}} as any;
  return (
    <svg style={{position: 'absolute', inset: 0, width: '100%', height: '100%', overflow: 'visible', pointerEvents: 'none'}}>
      <rect {...common} strokeDasharray={`${draw} 100`} opacity={1 - dashed} />
      <rect {...common} strokeDasharray="2.2 1.3" strokeDashoffset={-Math.max(0, f) * 0.12} opacity={dashed} />
    </svg>
  );
};

// ---- Speed ramp for a key photo: fast push-in that brakes into a slow creep (time-remap feel)
export const rampScale = (f: number) => (f < 12
  ? interpolate(f, [0, 12], [1.5, 1.12], {easing: Easing.out(Easing.exp), ...clamp})
  : 1.12 + (f - 12) * 0.0009);

// ---- "Studio depth" background: gradient + glossy orbs on wiggle (front/back planes) + twisting particle grid
export const OrbsBackground: React.FC<{accent: string}> = ({accent}) => {
  const f = useCurrentFrame();
  const cols = [accent, C.cyan, C.pink, accent, C.gold, C.cyan];
  const orbs = cols.map((col, i) => {
    const size = 260 + random('os' + i) * 380;
    const bx = random('ox' + i) * 1080, by = 120 + random('oy' + i) * 1500;
    const x = bx + noise2D('owx' + i, f / 90, 0) * 70 - size / 2;
    const y = by + noise2D('owy' + i, 0, f / 90) * 90 - size / 2;
    return <div key={i} style={{position: 'absolute', left: x, top: y, width: size, height: size, borderRadius: '50%', opacity: 0.5,
      background: `radial-gradient(circle at 35% 30%, #ffffff66 0%, ${col}aa 18%, ${col}33 45%, transparent 70%)`}} />;
  });
  // particle grid twisting around the centre (AE: CC Ball Action, twist angle = time*2)
  const tw = f * 0.004;
  const dots = [] as React.ReactNode[];
  for (let gx = 0; gx < 9; gx++) for (let gy = 0; gy < 15; gy++) {
    const x0 = gx * 135 - 540 + 67, y0 = gy * 135 - 960 + 67;
    const r = Math.hypot(x0, y0), a = Math.atan2(y0, x0) + tw * (1 - r / 1400);
    const x = 540 + Math.cos(a) * r, y = 960 + Math.sin(a) * r;
    const s = 3 + random(`d${gx}_${gy}`) * 4;
    dots.push(<div key={`${gx}_${gy}`} style={{position: 'absolute', left: x, top: y, width: s, height: s, borderRadius: s,
      background: '#fff', opacity: 0.18 + random(`do${gx}_${gy}`) * 0.3, boxShadow: `0 0 ${s * 3}px ${accent}`}} />);
  }
  return (
    <AbsoluteFill style={{background: `linear-gradient(160deg, #0b1240 0%, ${C.bg} 55%, #120622 100%)`, overflow: 'hidden'}}>
      {orbs}
      {dots}
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 40%, transparent 30%, #05060fcc 85%)`}} />
      <AbsoluteFill style={{boxShadow: 'inset 0 0 240px 50px #000'}} />
    </AbsoluteFill>
  );
};
