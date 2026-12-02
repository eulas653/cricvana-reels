import React from 'react';
import {useCurrentFrame, interpolate, spring, useVideoConfig, random} from 'remotion';
import {C, glow, TEKO, ORB} from '../theme';

// Neon tube flicker-on text.
export const NeonText: React.FC<{text: string; color?: string; size?: number; delay?: number; font?: string; style?: React.CSSProperties}> =
  ({text, color = C.cyan, size = 140, delay = 0, font = TEKO, style}) => {
  const f = useCurrentFrame() - delay;
  const flick = f < 0 ? 0 : f < 14 ? (random(`fl${Math.floor(f / 2)}${text}`) > 0.45 ? 1 : 0.15) : 1;
  const breathe = 0.85 + 0.15 * Math.sin(f / 6);
  return (
    <div style={{fontFamily: font, fontSize: size, fontWeight: 700, lineHeight: 0.95, color: '#fff', textAlign: 'center',
      textShadow: glow(color, 1.1 * breathe), opacity: flick, letterSpacing: 1, ...style}}>
      {text}
    </div>
  );
};

// Number that counts up with a spring.
export const CountUp: React.FC<{value: number; delay?: number; size?: number; color?: string; suffix?: string; decimals?: number}> =
  ({value, delay = 0, size = 180, color = C.lime, suffix = '', decimals = 0}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f - delay, fps, config: {damping: 30, mass: 1.2}, durationInFrames: 40});
  const v = (value * p).toFixed(decimals);
  return <span style={{fontFamily: ORB, fontWeight: 900, fontSize: size, color: '#fff', textShadow: glow(color, 1)}}>{v}{suffix}</span>;
};

// RGB-split glitch wrapper.
export const Glitch: React.FC<{children: React.ReactNode; intensity?: number}> = ({children, intensity = 1}) => {
  const f = useCurrentFrame();
  const on = random(`g${Math.floor(f / 3)}`) > 0.7;
  const dx = on ? (random(`gx${f}`) - 0.5) * 30 * intensity : 0;
  return (
    <div style={{position: 'relative'}}>
      <div style={{position: 'absolute', inset: 0, transform: `translateX(${dx}px)`, mixBlendMode: 'screen', filter: 'drop-shadow(6px 0 0 #ff0040)', opacity: on ? 0.9 : 0}}>{children}</div>
      <div style={{position: 'absolute', inset: 0, transform: `translateX(${-dx}px)`, mixBlendMode: 'screen', filter: 'drop-shadow(-6px 0 0 #00ffff)', opacity: on ? 0.9 : 0}}>{children}</div>
      <div style={{transform: `translateX(${dx / 3}px)`}}>{children}</div>
    </div>
  );
};

// Entrance: pop + slide.
export const usePop = (delay = 0, from = 80) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f - delay, fps, config: {damping: 12, stiffness: 140}});
  return {transform: `translateY(${interpolate(s, [0, 1], [from, 0])}px) scale(${interpolate(s, [0, 1], [0.6, 1])})`, opacity: Math.min(1, s * 1.5)};
};
