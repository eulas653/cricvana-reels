// Cricket data graphics (added 1 Dec 2026). Every number shown comes straight from the match data / script bars.
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, interpolate, spring, useVideoConfig, Easing} from 'remotion';
import {C, glow, TEKO, NOTO, ORB} from '../theme';
import {NeonText, CountUp, usePop} from '../fx/Neon';
import {MaskReveal, LightSweep, KineticText} from '../fx/Motion';

const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};

export type Bat = {name: string; runs: number; balls: number};
export type Bowl = {name: string; overs: number; runs: number; wickets: number};
export type Inn = {team: string; short: string; runs: number; wickets: number; overs: number; batting?: Bat[]; bowling?: Bowl[]; fow?: {over: number; score: number}[]};
type Bar = {label: string; value: number; suffix?: string};

// overs like 13.4 -> 13 + 4/6
export const ovToNum = (o: number) => Math.floor(o) + Math.round((o - Math.floor(o)) * 10) / 6;

const Title: React.FC<{text: string; color: string; delay?: number}> = ({text, color, delay = 0}) => (
  <MaskReveal delay={delay} color={color}>
    <div style={{fontFamily: TEKO, fontWeight: 700, fontSize: 92, letterSpacing: 6, color: '#fff', textShadow: glow(color, 0.6), textAlign: 'center'}}>{text}</div>
  </MaskReveal>
);

// ---------- SCORECARD SCROLL (innings summary) ----------
export const ScorecardScroll: React.FC<{innings: Inn[]; dur: number; colors?: string[]}> = ({innings, dur, colors = [C.cyan, C.pink, C.gold, C.lime]}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ROW = 70, HEAD = 112, GAP = 36;
  const blocks = innings.map((i) => ({i, bat: (i.batting || []).slice(0, 3), bowl: (i.bowling || []).slice(0, 2)}));
  const H = blocks.reduce((a, b) => a + HEAD + (b.bat.length + b.bowl.length) * ROW + GAP, 0);
  const VIEW = 1080;
  const scroll = Math.max(0, H - VIEW);
  const y = -scroll * interpolate(f, [45, Math.max(60, dur - 25)], [0, 1], {easing: Easing.inOut(Easing.cubic), ...clamp});
  const allBat = blocks.flatMap((b) => b.bat);
  const topRuns = Math.max(0, ...allBat.map((b) => b.runs));
  let row = 0;
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 260}}>
      <Title text="SCORECARD" color={C.cyan} />
      <div style={{position: 'relative', marginTop: 18, width: 960, height: VIEW, overflow: 'hidden',
        maskImage: scroll ? 'linear-gradient(black 88%, transparent)' : undefined, WebkitMaskImage: scroll ? 'linear-gradient(black 88%, transparent)' : undefined}}>
        <div style={{transform: `translateY(${y}px)`}}>
          {blocks.map((b, k) => {
            const col = colors[k % colors.length];
            const hs = spring({frame: f - 6 - row * 3, fps, config: {damping: 16}});
            const head = (
              <div key={'h' + k} style={{height: HEAD - 16, marginBottom: 16, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 30px', borderRadius: 22,
                background: `linear-gradient(90deg, ${col}, ${col}55)`, boxShadow: `0 0 30px ${col}66`, transform: `translateX(${(1 - hs) * 900}px)`, opacity: hs, position: 'relative', overflow: 'hidden'}}>
                <span style={{fontFamily: ORB, fontWeight: 900, fontSize: 52, color: '#05060f'}}>{b.i.short}</span>
                <span style={{fontFamily: ORB, fontWeight: 900, fontSize: 56, color: '#05060f'}}>{b.i.runs}/{b.i.wickets} <span style={{fontSize: 30}}>({b.i.overs} ov)</span></span>
                <LightSweep delay={14 + row * 3} />
              </div>
            );
            row++;
            const rows = [
              ...b.bat.map((x) => ({name: x.name, val: `${x.runs}`, sub: `(${x.balls})`, top: x.runs === topRuns && topRuns > 0, kind: 'BAT'})),
              ...b.bowl.map((x) => ({name: x.name, val: `${x.wickets}/${x.runs}`, sub: `(${x.overs})`, top: false, kind: 'BOWL'})),
            ].map((r, j) => {
              const s = spring({frame: f - 8 - row * 3, fps, config: {damping: 15}});
              row++;
              return (
                <div key={k + '_' + j} style={{height: ROW - 10, marginBottom: 10, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 26px', borderRadius: 14,
                  background: r.top ? `${C.gold}2a` : '#ffffff0d', border: `2px solid ${r.top ? C.gold : '#ffffff1f'}`, boxShadow: r.top ? glow(C.gold, 0.25) : 'none',
                  transform: `translateX(${(1 - s) * (j % 2 ? -700 : 700)}px)`, opacity: s}}>
                  <span style={{display: 'flex', alignItems: 'center', gap: 16, minWidth: 0}}>
                    <span style={{fontFamily: TEKO, fontSize: 30, color: r.kind === 'BAT' ? col : C.lime, letterSpacing: 2, width: 70}}>{r.kind}</span>
                    <span style={{fontFamily: TEKO, fontWeight: 600, fontSize: 44, color: '#fff', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', maxWidth: 560}}>{r.name}</span>
                  </span>
                  <span style={{fontFamily: ORB, fontWeight: 900, fontSize: 40, color: r.top ? C.gold : '#fff', whiteSpace: 'nowrap'}}>{r.val} <span style={{fontFamily: TEKO, fontSize: 32, opacity: 0.75}}>{r.sub}</span></span>
                </div>
              );
            });
            return <div key={k} style={{marginBottom: GAP}}>{head}{rows}</div>;
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- WORM CHART (run progression through each fall of wicket) ----------
export const WormChart: React.FC<{innings: Inn[]; dur: number}> = ({innings, dur}) => {
  const f = useCurrentFrame();
  const W = 900, H = 880, PADL = 90, PADB = 70;
  const series = innings.slice(0, 2).map((i) => {
    const pts = [{x: 0, y: 0, w: false}, ...(i.fow || []).map((p) => ({x: ovToNum(p.over), y: p.score, w: true})), {x: ovToNum(i.overs), y: i.runs, w: false}];
    return {i, pts};
  });
  const maxX = Math.max(1, ...series.flatMap((s) => s.pts.map((p) => p.x)));
  const xMax = maxX <= 20 ? 20 : maxX <= 50 ? 50 : Math.ceil(maxX / 10) * 10;
  const maxY = Math.max(1, ...series.flatMap((s) => s.pts.map((p) => p.y)));
  const yStep = [25, 50, 100, 150, 200, 250].find((st) => maxY / st <= 5) || 500;
  const yMax = Math.ceil(maxY / yStep) * yStep;
  const xStep = xMax <= 20 ? 5 : 10;
  const X = (x: number) => PADL + (x / xMax) * (W - PADL - 20);
  const Y = (y: number) => H - PADB - (y / yMax) * (H - PADB - 30);
  const cols = [C.cyan, C.pink];
  const drawEnd = Math.min(dur - 20, 95);
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 270}}>
      <Title text="RUN RACE" color={C.lime} />
      <div style={{...usePop(4), position: 'relative', marginTop: 20, width: W, height: H, borderRadius: 30, background: 'linear-gradient(160deg, #0d1440dd, #05060fdd)', border: '2px solid #ffffff22', boxShadow: '0 30px 60px #000a'}}>
        <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
          {new Array(Math.round(yMax / yStep) + 1).fill(0).map((_, k) => {
            const yv = yStep * k;
            const g = interpolate(f, [4 + k * 2, 18 + k * 2], [0, 1], clamp);
            return <g key={k} opacity={g}>
              <line x1={PADL} x2={W - 20} y1={Y(yv)} y2={Y(yv)} stroke="#ffffff22" strokeWidth={2} strokeDasharray="6 10" />
              <text x={PADL - 14} y={Y(yv) + 10} fill="#ffffffaa" fontSize={30} fontFamily={TEKO} textAnchor="end">{Math.round(yv)}</text>
            </g>;
          })}
          {new Array(Math.floor(xMax / xStep) + 1).fill(0).map((_, k) => <text key={k} x={X(k * xStep)} y={H - PADB + 40} fill="#ffffffaa" fontSize={30} fontFamily={TEKO} textAnchor="middle">{k * xStep}</text>)}
          <text x={W - 24} y={H - 10} fill="#ffffff77" fontSize={26} fontFamily={TEKO} textAnchor="end">OVERS</text>
          {series.map((s, k) => {
            const start = 14 + k * 22;
            const p = interpolate(f, [start, start + drawEnd - 30], [0, 1], {easing: Easing.inOut(Easing.cubic), ...clamp});
            const d = s.pts.map((pt, j) => `${j ? 'L' : 'M'} ${X(pt.x).toFixed(1)} ${Y(pt.y).toFixed(1)}`).join(' ');
            const xEnd = s.pts[s.pts.length - 1].x;
            return <g key={k}>
              <path d={d} fill="none" stroke={cols[k]} strokeWidth={7} strokeLinejoin="round" strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p}
                style={{filter: `drop-shadow(0 0 10px ${cols[k]})`}} />
              {s.pts.filter((pt) => pt.w).map((pt, j) => {
                const vis = p * xEnd >= pt.x - 0.01 ? 1 : 0;
                const r = vis ? 11 : 0;
                return <circle key={j} cx={X(pt.x)} cy={Y(pt.y)} r={r} fill="#05060f" stroke={k ? C.pink : C.cyan} strokeWidth={5} />;
              })}
            </g>;
          })}
        </svg>
        {series.map((s, k) => {
          const last = s.pts[s.pts.length - 1];
          const o = interpolate(f, [14 + k * 22 + drawEnd - 30, 20 + k * 22 + drawEnd - 30], [0, 1], clamp);
          const top = Math.max(10, Math.min(H - 150, Y(last.y) - 70 - k * 0));
          const left = Math.min(W - 250, X(last.x) - 230);
          return <div key={k} style={{position: 'absolute', top: top + (k && Math.abs(Y(series[0].pts[series[0].pts.length - 1].y) - Y(last.y)) < 70 ? 80 : 0), left,
            opacity: o, padding: '6px 18px', borderRadius: 12, background: cols[k], fontFamily: ORB, fontWeight: 900, fontSize: 34, color: '#05060f', boxShadow: glow(cols[k], 0.5), whiteSpace: 'nowrap'}}>
            {s.i.short} {s.i.runs}/{s.i.wickets}
          </div>;
        })}
      </div>
      <div style={{...usePop(20), marginTop: 22, display: 'flex', gap: 40, fontFamily: NOTO, fontWeight: 800, fontSize: 36, color: '#ffffffcc'}}>
        <span><span style={{display: 'inline-block', width: 22, height: 22, borderRadius: 11, border: `5px solid ${C.cyan}`, marginRight: 10, verticalAlign: 'middle'}} />विकेट</span>
        {series.map((s, k) => <span key={k} style={{color: cols[k]}}>━ {s.i.short}</span>)}
      </div>
    </AbsoluteFill>
  );
};

// ---------- PARTNERSHIP BAR (segmented fill, 10-run blocks) ----------
export const PartnershipBars: React.FC<{title: string; bars: Bar[]; accent: string}> = ({title, bars, accent}) => {
  const f = useCurrentFrame();
  const list = bars.slice(0, 4);
  const max = Math.max(1, ...list.map((b) => b.value));
  const step = max > 150 ? 25 : 10;
  const cols = [C.gold, C.cyan, C.pink, C.lime];
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 330}}>
      <div style={{width: 960}}><KineticText text={title} size={110} accent={accent} /></div>
      <div style={{marginTop: 60, width: 940}}>
        {list.map((b, i) => {
          const segs = Math.max(1, Math.ceil(b.value / step));
          const total = Math.ceil(max / step);
          const p = interpolate(f, [12 + i * 10, 46 + i * 10], [0, 1], {easing: Easing.out(Easing.cubic), ...clamp});
          const lit = p * segs;
          return (
            <div key={i} style={{marginBottom: 56, ...usePop(6 + i * 10, 40)}}>
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 14}}>
                <span style={{fontFamily: NOTO, fontWeight: 800, fontSize: 44, color: '#fff', maxWidth: 680, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{b.label}</span>
                <span><CountUp value={b.value} delay={12 + i * 10} size={60} color={cols[i]} /><span style={{fontFamily: NOTO, fontWeight: 800, fontSize: 36, color: '#fff', marginLeft: 8}}>{b.suffix || ''}</span></span>
              </div>
              <div style={{display: 'flex', gap: 6, height: 44}}>
                {new Array(total).fill(0).map((_, k) => {
                  const on = Math.max(0, Math.min(1, lit - k));
                  const inBar = k < segs;
                  return <div key={k} style={{flex: 1, borderRadius: 8, background: inBar && on > 0 ? cols[i] : '#ffffff12', opacity: inBar ? 0.35 + 0.65 * on : 1,
                    boxShadow: inBar && on > 0.9 ? `0 0 16px ${cols[i]}` : 'none', transform: `scaleY(${inBar ? 0.7 + 0.3 * on : 0.7})`}} />;
                })}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- VS / HEAD-TO-HEAD SPLIT CARD (exactly 2 values) ----------
export const VsCard: React.FC<{title: string; bars: Bar[]; img?: {left?: string; right?: string}}> = ({title, bars, img}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const [a, b] = bars;
  const sl = spring({frame: f - 4, fps, config: {damping: 16}});
  const sr = spring({frame: f - 9, fps, config: {damping: 16}});
  const vs = spring({frame: f - 16, fps, config: {damping: 8, stiffness: 180}});
  const win = a.value === b.value ? -1 : a.value > b.value ? 0 : 1;
  const pulse = 1 + Math.sin(f / 6) * 0.03;
  const side = (x: Bar, k: number, s: number) => {
    const col = k ? C.pink : C.cyan;
    const face = k ? img?.right : img?.left;
    return (
      <div style={{position: 'absolute', top: 0, bottom: 0, width: 600, [k ? 'right' : 'left']: 0, transform: `translateX(${(1 - s) * (k ? 700 : -700)}px)`,
        clipPath: k ? 'polygon(18% 0, 100% 0, 100% 100%, 0 100%)' : 'polygon(0 0, 100% 0, 82% 100%, 0 100%)',
        background: `linear-gradient(${k ? 200 : 160}deg, ${col}cc, #05060f 75%)`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', paddingTop: 40, boxSizing: 'border-box', [k ? 'paddingLeft' : 'paddingRight']: 110} as any}>
        {face ? <Img src={staticFile(face)} style={{width: 220, height: 220, borderRadius: 110, objectFit: 'cover', border: '5px solid #fff', boxShadow: glow(col, 0.6), marginBottom: 20}} /> : null}
        <div style={{transform: win === k ? `scale(${pulse})` : undefined}}><CountUp value={x.value} delay={14 + k * 5} size={Math.max(String(a.value).length, String(b.value).length) > 2 ? 120 : 150} color={col} /></div>
        <div style={{fontFamily: NOTO, fontWeight: 800, fontSize: 38, color: '#fff'}}>{x.suffix || ''}</div>
        <div style={{marginTop: 14, maxWidth: 420, textAlign: 'center', fontFamily: NOTO, fontWeight: 800, fontSize: 44, color: '#fff', textShadow: '0 4px 0 #000'}}>{x.label}</div>
        {win === k ? <div style={{marginTop: 16, fontFamily: TEKO, fontSize: 40, color: '#05060f', background: C.gold, padding: '2px 22px', borderRadius: 10, opacity: interpolate(f, [40, 48], [0, 1], clamp)}}>▲ आगे</div> : null}
      </div>
    );
  };
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 300}}>
      <div style={{width: 960}}><Title text={title} color={C.gold} /></div>
      <div style={{position: 'relative', marginTop: 40, width: 1080, height: 900, overflow: 'hidden'}}>
        {side(a, 0, sl)}
        {side(b, 1, sr)}
        <div style={{position: 'absolute', left: 540 - 95, top: 450 - 95, width: 190, height: 190, borderRadius: 95, background: '#05060f', border: `6px solid ${C.gold}`,
          boxShadow: glow(C.gold, 0.8), display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${vs}) rotate(${(1 - vs) * -180}deg)`, overflow: 'hidden'}}>
          <span style={{fontFamily: ORB, fontWeight: 900, fontSize: 84, color: '#fff', textShadow: glow(C.gold, 0.6)}}>VS</span>
          <LightSweep delay={24} radius={95} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- COLUMN CHART (3-4 values, vertical bars rising) ----------
export const ColumnChart: React.FC<{title: string; bars: Bar[]; accent: string}> = ({title, bars, accent}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const list = bars.slice(0, 4);
  const max = Math.max(1, ...list.map((b) => b.value));
  const cols = [C.cyan, C.pink, C.lime, C.gold];
  const HMAX = 620;
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 300}}>
      <div style={usePop(0)}><NeonText text={title} color={accent} size={110} /></div>
      <div style={{marginTop: 40, width: 940, height: HMAX + 230, display: 'flex', alignItems: 'flex-end', justifyContent: 'space-around', borderBottom: '3px solid #ffffff44'}}>
        {list.map((b, i) => {
          const s = spring({frame: f - 10 - i * 7, fps, config: {damping: 14, mass: 1.1}});
          const h = Math.max(8, (b.value / max) * HMAX * s);
          return (
            <div key={i} style={{width: 940 / list.length - 50, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
              <div style={{marginBottom: 10, opacity: s}}><CountUp value={b.value} delay={10 + i * 7} size={58} color={cols[i]} /></div>
              <div style={{position: 'relative', width: '100%', height: h, borderRadius: '18px 18px 4px 4px', overflow: 'hidden',
                background: `linear-gradient(180deg, ${cols[i]}, ${cols[i]}33)`, boxShadow: `0 0 34px ${cols[i]}88`}}>
                <LightSweep delay={30 + i * 6} />
              </div>
              <div style={{height: 120, marginTop: 14, textAlign: 'center', fontFamily: NOTO, fontWeight: 800, fontSize: 36, color: '#fff', lineHeight: 1.15, opacity: s}}>
                {b.label}{b.suffix ? <div style={{fontSize: 28, opacity: 0.7}}>{b.suffix}</div> : null}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
