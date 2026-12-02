// Cricket data graphics pack 2 (added 2 Dec 2026). Every number comes straight from Cricbuzz match data
// (prep_assets.innings_props); each graphic is used only when its data checks out, otherwise the caller falls back.
// Technique: Trim-Path draw-on strokes + offset stagger (Ag Motion Designs), hierarchy-first broadcast layout (SVG scorebug piece).
import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, Easing} from 'remotion';
import {C, glow, TEKO, NOTO, ORB} from '../theme';
import {usePop} from '../fx/Neon';
import {MaskReveal, LightSweep} from '../fx/Motion';
import {BurstLines, RangeReveal} from '../fx/Craft';
import type {Inn} from './Data';

const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
const EXPO = Easing.bezier(0.12, 0.9, 0.18, 1);
const isInt = (x: unknown): x is number => typeof x === 'number' && Number.isFinite(x) && x >= 0 && Math.floor(x) === x;

const Title: React.FC<{text: string; color: string; delay?: number}> = ({text, color, delay = 0}) => (
  <MaskReveal delay={delay} color={color}>
    <div style={{fontFamily: NOTO, fontWeight: 800, fontSize: 84, color: '#fff', textShadow: glow(color, 0.5), textAlign: 'center'}}>{text}</div>
  </MaskReveal>
);

// counter that follows the same eased progress as its graphic (number and shape land together)
const Num: React.FC<{v: number; k: number; size: number; color: string}> = ({v, k, size, color}) => (
  <span style={{fontFamily: ORB, fontWeight: 900, fontSize: size, color: '#fff', textShadow: glow(color, 0.8), fontVariantNumeric: 'tabular-nums'}}>{Math.round(v * k)}</span>
);

// ---------- RUNS SOURCE DONUT: where the runs came from (4s, 6s, extras, running) ----------
export type Split = {label: string; runs: number; color: string}[];
export const runSplit = (i: Inn): Split | null => {
  const {fours, sixes, extras, runs} = i as any;
  if (!isInt(fours) || !isInt(sixes) || !isInt(extras) || !isInt(runs) || runs <= 0) return null;
  const other = runs - fours * 4 - sixes * 6 - extras;
  if (other < 0) return null; // data does not add up: never show it
  return [
    {label: `चौके (${fours})`, runs: fours * 4, color: C.cyan},
    {label: `छक्के (${sixes})`, runs: sixes * 6, color: C.pink},
    {label: 'दौड़कर', runs: other, color: C.lime},
    {label: 'एक्स्ट्रा', runs: extras, color: C.gold},
  ];
};
export const canDonut = (inns: Inn[]) => inns.length >= 1 && inns.length <= 2 && inns.every((i) => runSplit(i) !== null);

const Donut: React.FC<{inn: Inn; split: Split; delay: number; colorTeam: string}> = ({inn, split, delay, colorTeam}) => {
  const f = useCurrentFrame() - delay;
  const D = 360, SW = 46, r = (D - SW) / 2;
  let acc = 0;
  const total = Math.max(1, inn.runs);
  const kAll = interpolate(f, [4, 40], [0, 1], {easing: EXPO, ...clamp});
  const spin = interpolate(f, [0, 40], [-60, 0], {easing: EXPO, ...clamp}) + Math.max(0, f) * 0.05;
  return (
    <div style={{...usePop(delay, 60), width: 960, height: 470, borderRadius: 40, background: 'linear-gradient(135deg, #0d1440ee, #05060fdd)',
      border: `3px solid ${colorTeam}88`, boxShadow: `0 24px 60px #000a, 0 0 40px ${colorTeam}44`, display: 'flex', alignItems: 'center', padding: '0 40px', boxSizing: 'border-box', gap: 40, position: 'relative', overflow: 'hidden'}}>
      <div style={{position: 'relative', width: D, height: D, flex: 'none'}}>
        <svg width={D} height={D} style={{transform: `rotate(${-90 + spin}deg)`, overflow: 'visible'}}>
          <circle cx={D / 2} cy={D / 2} r={r} fill="none" stroke="#ffffff14" strokeWidth={SW} />
          {split.map((s, k) => {
            const len = (s.runs / total) * 100;
            const kk = interpolate(f, [4 + k * 5, 34 + k * 5], [0, 1], {easing: EXPO, ...clamp});
            const el = <circle key={k} cx={D / 2} cy={D / 2} r={r} fill="none" stroke={s.color} strokeWidth={SW} pathLength={100}
              strokeDasharray={`${Math.max(0, len * kk - 0.6)} 100`} strokeDashoffset={-acc} style={{filter: `drop-shadow(0 0 10px ${s.color})`}} />;
            acc += len;
            return el;
          })}
        </svg>
        <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
          <div style={{fontFamily: TEKO, fontWeight: 700, fontSize: 52, color: colorTeam, letterSpacing: 3, lineHeight: 1}}>{inn.short}</div>
          <Num v={inn.runs} k={kAll} size={84} color={colorTeam} />
        </div>
        <BurstLines size={D + 120} color={colorTeam} delay={delay + 40} count={12} seed={'dn' + inn.short} />
      </div>
      <div style={{flex: 1}}>
        {split.map((s, k) => {
          const kk = interpolate(f, [4 + k * 5, 34 + k * 5], [0, 1], {easing: EXPO, ...clamp});
          return (
            <div key={k} style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', margin: '14px 0', opacity: kk, transform: `translateX(${(1 - kk) * 60}px)`}}>
              <span style={{display: 'flex', alignItems: 'center', gap: 16, fontFamily: NOTO, fontWeight: 800, fontSize: 40, color: '#fff'}}>
                <span style={{width: 26, height: 26, borderRadius: 8, background: s.color, boxShadow: `0 0 14px ${s.color}`}} />{s.label}
              </span>
              <Num v={s.runs} k={kk} size={50} color={s.color} />
            </div>
          );
        })}
      </div>
      <LightSweep delay={delay + 44} dur={26} radius={40} />
    </div>
  );
};

export const RunsDonut: React.FC<{innings: Inn[]}> = ({innings}) => {
  const cols = [C.cyan, C.pink];
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 300}}>
      <div style={{width: 980}}><Title text="रन कहाँ से आए" color={C.gold} /></div>
      {innings.slice(0, 2).map((inn, k) => (
        <div key={k} style={{marginTop: k ? 40 : 46}}><Donut inn={inn} split={runSplit(inn)!} delay={8 + k * 16} colorTeam={cols[k]} /></div>
      ))}
    </AbsoluteFill>
  );
};

// ---------- CHASE METER: second innings vs target (limited overs only, checked against the result text) ----------
export type Chase = {target: number; runs: number; wickets: number; overs: number; short: string; won: boolean};
export const chaseOf = (m: {format?: string; status?: string; innings: Inn[]}): Chase | null => {
  if (/test/i.test(m.format || '') || m.innings.length !== 2) return null;
  const st = m.status || '';
  if (/DLS|D\/L|VJD|super over|tied|tie\b|no result|abandon/i.test(st)) return null; // revised targets / no clean chase
  const [a, b] = m.innings;
  if (![a.runs, b.runs, b.wickets].every(isInt)) return null;
  const target = a.runs + 1;
  const byRuns = st.match(/won by (\d+) runs?/i);
  const byWkts = /won by \d+ wkts?|won by \d+ wickets?/i.test(st);
  if (byWkts && b.runs >= target) return {target, runs: b.runs, wickets: b.wickets, overs: b.overs, short: b.short, won: true};
  if (byRuns && a.runs - b.runs === parseInt(byRuns[1], 10)) return {target, runs: b.runs, wickets: b.wickets, overs: b.overs, short: b.short, won: false};
  return null; // anything that does not reconcile exactly is skipped
};

export const ChaseMeter: React.FC<{c: Chase; status: string}> = ({c, status}) => {
  const f = useCurrentFrame();
  const D = 640, SW = 54, r = (D - SW) / 2;
  const frac = Math.min(1, c.runs / c.target);
  const k = interpolate(f, [10, 64], [0, 1], {easing: Easing.bezier(0.3, 0, 0.2, 1), ...clamp});
  const col = c.won ? C.gold : C.red;
  const done = k >= 0.999;
  const ticks = new Array(20).fill(0).map((_, i) => {
    const a = (i / 20) * Math.PI * 2 - Math.PI / 2;
    const r1 = D / 2 + 14, r2 = D / 2 + (i % 5 === 0 ? 40 : 26);
    return <line key={i} x1={D / 2 + Math.cos(a) * r1} y1={D / 2 + Math.sin(a) * r1} x2={D / 2 + Math.cos(a) * r2} y2={D / 2 + Math.sin(a) * r2}
      stroke="#ffffff66" strokeWidth={i % 5 === 0 ? 5 : 3} opacity={interpolate(f, [i, i + 6], [0, 1], clamp)} />;
  });
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 300}}>
      <div style={{width: 980}}><Title text="लक्ष्य का पीछा" color={col} /></div>
      <div style={{position: 'relative', width: D, height: D, marginTop: 70, transform: `scale(${interpolate(f, [0, 14], [0.8, 1], {easing: EXPO, ...clamp})})`}}>
        <svg width={D} height={D} style={{overflow: 'visible', position: 'absolute', inset: 0}}>
          {ticks}
          <circle cx={D / 2} cy={D / 2} r={r} fill="none" stroke="#ffffff14" strokeWidth={SW} />
          <circle cx={D / 2} cy={D / 2} r={r} fill="none" stroke={col} strokeWidth={SW} strokeLinecap="round" pathLength={100}
            strokeDasharray={`${frac * k * 100} 100`} transform={`rotate(-90 ${D / 2} ${D / 2})`} style={{filter: `drop-shadow(0 0 18px ${col})`}} />
        </svg>
        <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
          <div style={{fontFamily: TEKO, fontWeight: 700, fontSize: 60, color: col, letterSpacing: 4, lineHeight: 1}}>{c.short}</div>
          <div style={{display: 'flex', alignItems: 'baseline'}}>
            <Num v={c.runs} k={k} size={150} color={col} />
            <span style={{fontFamily: ORB, fontWeight: 700, fontSize: 64, color: '#ffffffcc', marginLeft: 6}}>/{c.wickets}</span>
          </div>
          <div style={{fontFamily: TEKO, fontSize: 48, color: '#ffffffcc', letterSpacing: 2}}>{c.overs} OV</div>
        </div>
        {done && c.won ? <BurstLines size={D + 200} color={C.gold} delay={64} count={16} seed="ch" /> : null}
      </div>
      <div style={{...usePop(22), marginTop: 56, display: 'flex', gap: 24}}>
        <div style={{fontFamily: TEKO, fontWeight: 700, fontSize: 56, color: '#05060f', background: col, padding: '6px 30px', borderRadius: 14, boxShadow: glow(col, 0.5)}}>TARGET {c.target}</div>
      </div>
      <div style={{marginTop: 40, width: 940}}><RangeReveal text={status} size={50} accent={col} delay={60} /></div>
    </AbsoluteFill>
  );
};

// ---------- PARTNERSHIP LADDER: every partnership of one innings, the one the narration talks about highlighted ----------
export type Part = {wicket: number; runs: number; balls: number; pair: string};
export const ladderFor = (innings: Inn[], values: number[]): {inn: Inn; hi: number} | null => {
  for (const inn of innings) {
    const ps = ((inn as any).partnerships || []) as Part[];
    if (ps.length < 3 || !ps.every((p) => isInt(p.runs) && isInt(p.wicket))) continue;
    const hi = ps.findIndex((p) => values.includes(p.runs) && p.runs > 0);
    if (hi >= 0) return {inn, hi};
  }
  return null;
};
const ORD = ['1st', '2nd', '3rd', '4th', '5th', '6th', '7th', '8th', '9th', '10th'];

export const PartnershipLadder: React.FC<{inn: Inn; hi: number; accent: string}> = ({inn, hi, accent}) => {
  const f = useCurrentFrame();
  const ps = (((inn as any).partnerships || []) as Part[]).slice(0, 10);
  const max = Math.max(1, ...ps.map((p) => p.runs));
  const ROW = 70;
  const h = ps[hi];
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 300}}>
      <div style={{width: 980}}><Title text={`${inn.short} • साझेदारियाँ`} color={accent} /></div>
      <div style={{marginTop: 36, width: 940}}>
        {ps.map((p, i) => {
          const k = interpolate(f, [8 + i * 3, 34 + i * 3], [0, 1], {easing: EXPO, ...clamp});
          const on = i === hi;
          const col = on ? C.gold : accent;
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', height: ROW, gap: 18, opacity: interpolate(k, [0, 0.3], [0, on ? 1 : 0.75], clamp)}}>
              <div style={{width: 120, fontFamily: TEKO, fontWeight: 700, fontSize: 44, color: on ? C.gold : '#ffffffaa', textAlign: 'right'}}>{ORD[(p.wicket - 1) % 10]}</div>
              <div style={{flex: 1, height: on ? 46 : 34, borderRadius: 10, background: '#ffffff10', position: 'relative', overflow: 'hidden'}}>
                <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${Math.max(1.5, (p.runs / max) * 100 * k)}%`, borderRadius: 10,
                  background: `linear-gradient(90deg, ${col}44, ${col})`, boxShadow: on ? `0 0 26px ${col}` : 'none'}}>
                  {on ? <LightSweep delay={44} dur={24} radius={10} /> : null}
                </div>
              </div>
              <div style={{width: 190, fontFamily: ORB, fontWeight: 900, fontSize: on ? 46 : 38, color: '#fff', textShadow: on ? glow(C.gold, 0.6) : 'none', fontVariantNumeric: 'tabular-nums'}}>
                {Math.round(p.runs * k)}<span style={{fontFamily: TEKO, fontWeight: 500, fontSize: 32, opacity: 0.75}}> ({p.balls})</span>
              </div>
            </div>
          );
        })}
      </div>
      {h ? <div style={{...usePop(40), marginTop: 34, maxWidth: 940, textAlign: 'center', fontFamily: TEKO, fontWeight: 600, fontSize: 50, color: '#05060f',
        background: C.gold, padding: '6px 30px', borderRadius: 14, boxShadow: glow(C.gold, 0.5), whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{h.pair}</div> : null}
    </AbsoluteFill>
  );
};
