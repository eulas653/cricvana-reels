import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, random} from 'remotion';
import {C} from '../theme';
import {OrbsBackground} from './Craft';

// Neon perspective grid floor + drifting particles + light sweeps: the "3D arena" look.
// theme 0: neon arena grid (original); theme 1 (odd grade): 'studio depth' glossy orbs + twisting particle grid (2 Dec 2026)
export const Background: React.FC<{accent: string; theme?: number}> = ({accent, theme = 0}) => {
  const f = useCurrentFrame();
  if (theme % 2 === 1) return <OrbsBackground accent={accent} />;
  const gridShift = (f * 6) % 120;
  const particles = new Array(46).fill(0).map((_, i) => {
    const x = random(`x${i}`) * 1080;
    const speed = 0.6 + random(`s${i}`) * 2.2;
    const y = 1920 - ((f * speed * 3 + random(`y${i}`) * 1920) % 2100);
    const size = 2 + random(`z${i}`) * 5;
    const col = [C.cyan, C.pink, accent, C.white][i % 4];
    return <div key={i} style={{position: 'absolute', left: x, top: y, width: size, height: size, borderRadius: size,
      background: col, boxShadow: `0 0 ${size * 4}px ${col}`, opacity: 0.35 + random(`o${i}`) * 0.6}} />;
  });
  const sweep = interpolate((f % 150) / 150, [0, 1], [-600, 1700]);
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 30%, #16206b 0%, ${C.navy} 35%, ${C.bg} 75%)`, overflow: 'hidden'}}>
      {/* perspective grid */}
      <div style={{position: 'absolute', left: -1080, right: -1080, bottom: -200, height: 1100, perspective: 900}}>
        <div style={{position: 'absolute', inset: 0, transform: 'rotateX(68deg)', transformOrigin: '50% 100%',
          backgroundImage: `linear-gradient(${accent}aa 2px, transparent 2px), linear-gradient(90deg, ${accent}aa 2px, transparent 2px)`,
          backgroundSize: '120px 120px', backgroundPosition: `0 ${gridShift}px`,
          maskImage: 'linear-gradient(to top, black 10%, transparent 85%)', WebkitMaskImage: 'linear-gradient(to top, black 10%, transparent 85%)'}} />
      </div>
      {/* horizon glow */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1040, height: 6, background: accent, boxShadow: `0 0 60px 20px ${accent}66`, opacity: 0.7}} />
      {particles}
      {/* diagonal light sweep */}
      <div style={{position: 'absolute', top: -400, left: sweep, width: 220, height: 2800, transform: 'rotate(25deg)',
        background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.08), transparent)'}} />
      {/* scanlines + vignette */}
      <AbsoluteFill style={{backgroundImage: 'repeating-linear-gradient(0deg, rgba(255,255,255,0.025) 0 2px, transparent 2px 5px)'}} />
      <AbsoluteFill style={{boxShadow: 'inset 0 0 260px 60px #000'}} />
    </AbsoluteFill>
  );
};
