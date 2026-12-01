import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, interpolate, spring, useVideoConfig} from 'remotion';
import {C, glow, TEKO, NOTO, ORB} from '../theme';
import {NeonText, CountUp, Glitch, usePop} from '../fx/Neon';

export type Scene = {type: string; narration: string; headline?: string; sub?: string; player?: string; stat?: string; label?: string;
  title?: string; bars?: {label: string; value: number; suffix?: string}[]; question?: string; over?: string; photo?: number; img?: string};
export type MatchInfo = {team1: string; team2: string; team1_short: string; team2_short: string; desc: string; series: string; status: string; venue: string; format: string;
  innings: {team: string; short: string; runs: number; wickets: number; overs: number}[]};
export type Imgs = {match?: string; players: Record<string, string>; flags?: Record<string, string>; action?: string[]};

const Photo: React.FC<{src?: string; tint: string; style?: React.CSSProperties; zoom?: boolean; crop?: boolean}> = ({src, tint, style, zoom = true, crop = false}) => {
  const f = useCurrentFrame();
  if (!src) return null;
  const s = zoom ? 1.08 + f * 0.0012 : 1;
  return (
    <div style={{position: 'absolute', overflow: 'hidden', ...style}}>
      <Img src={staticFile(src)} style={{width: '100%', height: crop ? '118%' : '100%', objectFit: 'cover', objectPosition: 'center top', transformOrigin: 'center top', transform: `scale(${s})`, filter: 'contrast(1.25) saturate(1.3) brightness(0.8)'}} />
      <div style={{position: 'absolute', inset: 0, background: `linear-gradient(180deg, ${tint}55 0%, transparent 40%, #05060fee 100%)`, mixBlendMode: 'normal'}} />
      <div style={{position: 'absolute', inset: 0, background: tint, mixBlendMode: 'color', opacity: 0.35}} />
    </div>
  );
};

// shrink big titles so they never touch the frame edge
export const fit = (t: string, max: number, width = 980) => Math.min(max, Math.floor(width / Math.max(1, Array.from(t).length * 0.42)));

// ---------- HOOK ----------
export const Hook: React.FC<{s: Scene; img: Imgs}> = ({s, img}) => {
  const f = useCurrentFrame();
  const shake = f < 18 ? Math.sin(f * 2.3) * (18 - f) * 0.9 : 0;
  const zoom = interpolate(f, [0, 10], [2.4, 1], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill>
      <Photo crop={!!(img as any).match_hook} src={(img as any).match_hook || img.match} tint={C.pink} style={{left: 0, right: 0, top: 180, height: 900, maskImage: 'linear-gradient(transparent, black 20%, black 70%, transparent)', WebkitMaskImage: 'linear-gradient(transparent, black 20%, black 70%, transparent)'}} />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', transform: `translateX(${shake}px)`, top: -120}}>
        <div style={{transform: `scale(${zoom})`, padding: '0 50px'}}>
          <Glitch intensity={1.2}><NeonText text={s.headline || ''} color={C.pink} size={fit(s.headline || '', 210)} /></Glitch>
        </div>
        {s.sub ? <div style={{...usePop(14), marginTop: 30, fontFamily: NOTO, fontWeight: 800, fontSize: 56, color: C.gold, textShadow: glow(C.gold, 0.6), padding: '10px 36px', border: `3px solid ${C.gold}`, borderRadius: 18, background: '#00000088'}}>{s.sub}</div> : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- SCOREBOARD ----------
export const Scoreboard: React.FC<{s: Scene; m: MatchInfo; img: Imgs}> = ({s, m, img}) => {
  const teams = [m.team1, m.team2];
  const byTeam = (t: string) => m.innings.filter((i) => i.team === t);
  const colors = [C.cyan, C.pink];
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 380}}>
      <div style={{...usePop(0), fontFamily: TEKO, fontSize: 70, color: C.white, letterSpacing: 6, textShadow: glow(C.cyan, 0.5)}}>{(m.desc + ' • ' + m.format).toUpperCase()}</div>
      {teams.map((t, k) => {
        const inns = byTeam(t);
        const st = usePop(8 + k * 10, k ? 200 : -200);
        return (
          <div key={t} style={{...st, marginTop: 40, width: 920, padding: '28px 40px', borderRadius: 36, background: 'linear-gradient(135deg, #0d1440ee, #05060fdd)',
            border: `4px solid ${colors[k]}`, boxShadow: `0 0 40px ${colors[k]}88, inset 0 0 40px ${colors[k]}33`, display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 26}}>
              {img.flags?.[t] ? <Img src={staticFile(img.flags[t])} style={{width: 120, height: 120, borderRadius: 60, objectFit: 'cover', border: `4px solid ${colors[k]}`}} /> : null}
              <div style={{fontFamily: ORB, fontWeight: 900, fontSize: 92, color: '#fff', textShadow: glow(colors[k], 0.8)}}>{[m.team1_short, m.team2_short][k]}</div>
            </div>
            <div style={{textAlign: 'right'}}>
              {inns.map((i, j) => (
                <div key={j} style={{fontFamily: ORB, fontWeight: 700, fontSize: inns.length > 1 ? 58 : 80, color: '#fff'}}>
                  <CountUp value={i.runs} delay={14 + k * 10 + j * 6} size={inns.length > 1 ? 58 : 80} color={colors[k]} />/{i.wickets}
                  <span style={{fontSize: 30, opacity: 0.75}}> ({i.overs})</span>
                </div>
              ))}
            </div>
          </div>
        );
      })}
      <div style={{...usePop(30), marginTop: 50, maxWidth: 940, textAlign: 'center', fontFamily: NOTO, fontWeight: 800, fontSize: 50, color: C.lime, textShadow: glow(C.lime, 0.5), padding: '16px 30px', border: `3px dashed ${C.lime}`, borderRadius: 22}}>
        {m.status}
      </div>
      <div style={{...usePop(36), marginTop: 22, fontFamily: TEKO, fontSize: 44, color: '#ffffffaa'}}>{m.venue}</div>
    </AbsoluteFill>
  );
};

// ---------- PLAYER ----------
export const Player: React.FC<{s: Scene; img: Imgs; accent: string; variant?: number; i?: number}> = ({s, img, accent, variant = 0, i = 0}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = spring({frame: f, fps, config: {damping: 14}});
  const tilt = interpolate(enter, [0, 1], [70, 0]) + Math.sin(f / 18) * 6;
  const src = s.player ? img.players[s.player] : undefined;
  const [num, rest] = (() => {const m = (s.stat || '').match(/^(\d+)(.*)$/); return m ? [parseInt(m[1]), m[2]] : [null, s.stat || ''];})();
  const act = (s as any).img as string | undefined;
  // this match's real photo of the player, full-bleed behind the card with a slow pan (motion style)
  const panX = interpolate(f, [0, 150], i % 2 ? [-40, 40] : [40, -40], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 290}}>
      {act ? <div style={{position: 'absolute', inset: 0, transform: `translateX(${panX}px)`}}>
        <Photo src={act} tint={accent} crop style={{left: -60, right: -60, top: 0, height: 1920, opacity: 0.55, filter: 'blur(1px)'}} />
      </div> : null}
      <div style={{perspective: 1400}}>
        <div style={{transform: `rotateY(${tilt}deg) scale(${enter})`, position: 'relative', width: 640, height: 640}}>
          {/* rotating neon rings */}
          <div style={{position: 'absolute', inset: -40, borderRadius: '50%', border: `8px solid transparent`, borderTopColor: accent, borderRightColor: accent, transform: `rotate(${f * 4}deg)`, boxShadow: `0 0 40px ${accent}`, filter: `drop-shadow(0 0 20px ${accent})`}} />
          <div style={{position: 'absolute', inset: -70, borderRadius: '50%', border: `4px solid transparent`, borderBottomColor: C.cyan, borderLeftColor: C.cyan, transform: `rotate(${-f * 3}deg)`, filter: `drop-shadow(0 0 16px ${C.cyan})`}} />
          <div style={{position: 'absolute', inset: 0, borderRadius: variant === 1 ? 0 : variant === 2 ? 60 : '50%', clipPath: variant === 1 ? 'polygon(25% 3%, 75% 3%, 100% 50%, 75% 97%, 25% 97%, 0% 50%)' : undefined,
            transform: variant === 2 ? 'rotate(-4deg)' : undefined, overflow: 'hidden', border: `6px solid #fff`, boxShadow: `0 0 60px ${accent}, inset 0 0 60px #000`,
            background: `radial-gradient(circle, ${accent}55, #05060f)`}}>
            {src ? <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${1.05 + f * 0.001})`, filter: 'contrast(1.15) saturate(1.2)'}} />
              : <div style={{fontFamily: ORB, fontSize: 220, color: '#fff', textAlign: 'center', lineHeight: '640px'}}>{(s.player || '?')[0]}</div>}
          </div>
        </div>
      </div>
      {s.label ? <div style={{...usePop(10), marginTop: 60, fontFamily: ORB, fontWeight: 900, fontSize: 46, letterSpacing: 8, color: '#05060f', background: accent, padding: '10px 34px', borderRadius: 12, boxShadow: glow(accent, 0.6)}}>{s.label}</div> : null}
      <div style={{...usePop(16), marginTop: 18}}><NeonText text={(s.player || '').toUpperCase()} color={accent} size={110} delay={16} /></div>
      <div style={{...usePop(22), marginTop: 6, display: 'flex', alignItems: 'baseline', gap: 10}}>
        {num !== null ? <CountUp value={num} delay={22} size={150} color={C.lime} /> : null}
        <span style={{fontFamily: ORB, fontWeight: 700, fontSize: 70, color: '#fff', textShadow: glow(C.lime, 0.4)}}>{rest}</span>
      </div>
    </AbsoluteFill>
  );
};

// ---------- STATS ----------
export const Stats: React.FC<{s: Scene; accent: string}> = ({s, accent}) => {
  const f = useCurrentFrame();
  const bars = (s.bars || []).slice(0, 4);
  const max = Math.max(1, ...bars.map((b) => b.value));
  const cols = [C.cyan, C.pink, C.lime, C.gold];
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 420}}>
      <div style={usePop(0)}><NeonText text={s.title || 'STATS'} color={accent} size={120} /></div>
      <div style={{marginTop: 70, width: 920}}>
        {bars.map((b, i) => {
          const p = interpolate(f, [10 + i * 8, 40 + i * 8], [0, b.value / max], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
          return (
            <div key={i} style={{marginBottom: 54, ...usePop(6 + i * 8, 40)}}>
              <div style={{display: 'flex', justifyContent: 'space-between', fontFamily: NOTO, fontWeight: 800, fontSize: 48, color: '#fff', marginBottom: 12}}>
                <span>{b.label}</span>
                <span style={{fontFamily: ORB, color: cols[i], textShadow: glow(cols[i], 0.5)}}><CountUp value={b.value} delay={10 + i * 8} size={54} color={cols[i]} /><span style={{fontFamily: NOTO, fontSize: 40, marginLeft: 8}}>{b.suffix || ''}</span></span>
              </div>
              <div style={{height: 46, borderRadius: 23, background: '#ffffff14', border: '2px solid #ffffff22', overflow: 'hidden'}}>
                <div style={{width: `${p * 100}%`, height: '100%', borderRadius: 23, background: `linear-gradient(90deg, ${cols[i]}55, ${cols[i]})`, boxShadow: `0 0 30px ${cols[i]}`}} />
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- TWIST ----------
export const Twist: React.FC<{s: Scene}> = ({s}) => {
  const f = useCurrentFrame();
  const flash = f < 6 ? 1 - f / 6 : 0;
  const shake = f < 20 ? (Math.random() - 0.5) * 0 + Math.sin(f * 3) * (20 - f) : 0;
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', transform: `translate(${shake}px, ${-shake / 2}px)`, top: -150}}>
      <div style={{position: 'absolute', top: 330, width: 1400, height: 120, transform: 'rotate(-8deg)', background: `repeating-linear-gradient(45deg, ${C.red} 0 40px, #000 40px 80px)`, opacity: 0.85, boxShadow: glow(C.red, 0.6)}} />
      <div style={{position: 'absolute', top: 348, fontFamily: ORB, fontWeight: 900, fontSize: 86, color: '#fff', letterSpacing: 18, transform: 'rotate(-8deg)', textShadow: glow(C.red, 0.8)}}>⚠ TWIST ⚠</div>
      <div style={{padding: '0 60px', marginTop: 120}}><Glitch intensity={1.5}><NeonText text={s.headline || ''} color={C.red} size={fit(s.headline || '', 190, 940)} /></Glitch></div>
      <AbsoluteFill style={{background: '#fff', opacity: flash}} />
    </AbsoluteFill>
  );
};

// ---------- CTA ----------
export const Cta: React.FC<{s: Scene}> = ({s}) => {
  const f = useCurrentFrame();
  const pulse = 1 + Math.sin(f / 5) * 0.05;
  const tap = f > 40 && f < 52 ? 0.9 : 1;
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 420}}>
      <div style={usePop(0)}><NeonText text={s.headline || 'आपकी राय?'} color={C.cyan} size={fit(s.headline || 'आपकी राय?', 150)} /></div>
      {s.question ? <div style={{...usePop(10), marginTop: 50, maxWidth: 920, textAlign: 'center', fontFamily: NOTO, fontWeight: 800, fontSize: 58, color: '#fff', padding: '26px 36px', borderRadius: 30, background: '#ffffff12', border: `3px solid ${C.pink}`, boxShadow: `0 0 40px ${C.pink}66`}}>{s.question}</div> : null}
      <div style={{...usePop(24), marginTop: 80, transform: `scale(${pulse * tap})`, display: 'flex', alignItems: 'center', gap: 24, padding: '30px 70px', borderRadius: 80,
        background: `linear-gradient(90deg, ${C.red}, ${C.pink})`, boxShadow: glow(C.pink, 1), fontFamily: ORB, fontWeight: 900, fontSize: 64, color: '#fff'}}>
        {f > 52 ? '✔ FOLLOWING' : '+ FOLLOW'}
      </div>
      <div style={{...usePop(30), marginTop: 40, fontFamily: TEKO, fontSize: 64, color: C.gold, textShadow: glow(C.gold, 0.5), letterSpacing: 4}}>CRICVANA • रोज़ नया एनालिसिस</div>
    </AbsoluteFill>
  );
};

// ---------- MOMENT (key moment with action photo) ----------
export const Moment: React.FC<{s: Scene; img: Imgs; accent: string; variant?: number}> = ({s, img, accent, variant = 0}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const wipe = spring({frame: f, fps, config: {damping: 20}});
  const src = s.img || img.match;
  const face = s.player ? img.players[s.player] : undefined;
  const fromLeft = variant % 2 === 0;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', top: 300, left: 40, right: 40, height: 640, borderRadius: 40, overflow: 'hidden',
        clipPath: `inset(0 ${fromLeft ? (1 - wipe) * 100 : 0}% 0 ${fromLeft ? 0 : (1 - wipe) * 100}% round 40px)`,
        border: `5px solid ${accent}`, boxShadow: `0 0 50px ${accent}aa`}}>
        <Photo src={src} tint={accent} style={{inset: 0}} crop />
      </div>
      {s.over ? <div style={{...usePop(8), position: 'absolute', top: 268, [fromLeft ? 'right' : 'left']: 80, fontFamily: ORB, fontWeight: 900, fontSize: 52, color: '#05060f',
        background: accent, padding: '10px 28px', borderRadius: 14, boxShadow: glow(accent, 0.7)} as any}>{/^\d/.test(s.over) ? `${s.over} OV` : s.over}</div> : null}
      {face ? <Img src={staticFile(face)} style={{position: 'absolute', top: 800, [fromLeft ? 'left' : 'right']: 70, width: 230, height: 230, borderRadius: 115, objectFit: 'cover',
        border: `6px solid #fff`, boxShadow: glow(accent, 0.8), ...usePop(12)} as any} /> : null}
      <div style={{position: 'absolute', top: 1070, left: 40, right: 40, ...usePop(14)}}>
        <NeonText text={s.headline || ''} color={accent} size={fit(s.headline || '', 150)} delay={14} />
      </div>
    </AbsoluteFill>
  );
};
