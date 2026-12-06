import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, glow, TEKO, ORB, NOTO} from './theme';
import {ReelProps} from './Reel';
import {badgeText} from './scenes/Scenes';

// Reel cover / thumbnail: hero player cut-in, giant hook text, score badge.
export const Thumb: React.FC<ReelProps & {thumb?: {top?: string; big?: string; player?: string}}> = (p) => {
  const t = p.thumb || {};
  const hero = (t.player && p.images.players[t.player]) || Object.values(p.images.players)[0];
  return (
    <AbsoluteFill style={{background: C.bg, overflow: 'hidden'}}>
      {p.images.match ? <Img src={staticFile(p.images.match)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(6px) brightness(0.45) saturate(1.4)', transform: 'scale(1.15)'}} /> : null}
      <AbsoluteFill style={{background: `radial-gradient(circle at 50% 38%, ${C.pink}55, transparent 55%), linear-gradient(180deg, transparent 40%, #05060f 85%)`}} />
      {hero ? (
        <div style={{position: 'absolute', top: 260, left: 140, width: 800, height: 800, borderRadius: '50%', overflow: 'hidden', border: `10px solid ${C.gold}`, boxShadow: `${glow(C.gold, 1.2)}, inset 0 0 80px #000`}}>
          <Img src={staticFile(hero)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'contrast(1.2) saturate(1.25)'}} />
        </div>
      ) : null}
      <div style={{position: 'absolute', top: 70, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
        <div style={{fontFamily: ORB, fontWeight: 900, fontSize: 54, color: '#fff', background: C.red, padding: '12px 40px', borderRadius: 14, boxShadow: glow(C.red, 0.8), letterSpacing: 4}}>
          {badgeText(p.match)}
        </div>
      </div>
      {t.top ? <div style={{position: 'absolute', top: 1080, left: 40, right: 40, textAlign: 'center', fontFamily: NOTO, fontWeight: 900, fontSize: 78, color: C.gold, textShadow: '0 6px 0 #000, ' + glow(C.gold, 0.5)}}>{t.top}</div> : null}
      <div style={{position: 'absolute', top: 1200, left: 30, right: 30, textAlign: 'center', fontFamily: TEKO, fontWeight: 700, fontSize: 250, lineHeight: 0.9, color: '#fff', textShadow: `0 10px 0 #000, ${glow(C.pink, 1.3)}`}}>{t.big}</div>
      <div style={{position: 'absolute', bottom: 70, left: 0, right: 0, textAlign: 'center', fontFamily: ORB, fontWeight: 900, fontSize: 46, color: C.cyan, textShadow: glow(C.cyan, 0.6), letterSpacing: 6}}>{p.match.mode === 'news' || p.match.mode === 'preview' ? 'CRICVANA NEWS' : 'CRICVANA ANALYSIS'}</div>
    </AbsoluteFill>
  );
};
