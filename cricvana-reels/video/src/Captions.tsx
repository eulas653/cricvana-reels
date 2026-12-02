import React from 'react';
import {useCurrentFrame, useVideoConfig, spring, interpolate} from 'remotion';
import {C, NOTO, BALOO, HIND, ORB, glow} from './theme';

export type Word = {t: number; d: number; w: string};

const chunkWords = (words: Word[], max: number) => {
  const chunks: Word[][] = [];
  let cur: Word[] = [];
  words.forEach((w, i) => {
    cur.push(w);
    const gap = i + 1 < words.length ? words[i + 1].t - (w.t + w.d) : 1;
    if (cur.length >= max || gap > 0.35 || /[,.!?।]$/.test(w.w)) {chunks.push(cur); cur = [];}
  });
  if (cur.length) chunks.push(cur);
  return chunks;
};
const clean = (w: string) => w.replace(/[।]/g, '');

// Big ghost number behind captions whenever a number is spoken (keeps the eye busy, highlights stats).
const NumberFlash: React.FC<{w?: Word; t: number; color: string}> = ({w, t, color}) => {
  if (!w) return null;
  const m = w.w.match(/\d+(?:[./]\d+)?/);
  if (!m) return null;
  const k = Math.min(1, (t - w.t) / 0.25);
  return <div style={{position: 'absolute', left: 0, right: 0, top: 1180, textAlign: 'center', fontFamily: ORB, fontWeight: 900, fontSize: 260,
    color: 'transparent', WebkitTextStroke: `4px ${color}`, opacity: 0.35 * (1 - Math.max(0, k - 0.6)), transform: `scale(${0.7 + 0.3 * k})`, textShadow: glow(color, 0.4)}}>{m[0]}</div>;
};

// Captions only where they add something: the hook, the twist, the call to action, and any line with a number in it.
const NEED_ALL = ['hook', 'twist', 'cta'];
export const Captions: React.FC<{words: Word[]; style?: number; accent?: string; sceneType?: string}> = ({words, style = 0, accent = C.lime, sceneType = 'hook'}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  if (!words.length) return null;
  const chunks = chunkWords(words, style === 1 ? 5 : 4);
  const idx = chunks.findIndex((c, i) => t >= c[0].t - 0.05 && (i + 1 >= chunks.length || t < chunks[i + 1][0].t - 0.05));
  if (idx < 0) return null;
  const chunk = chunks[idx];
  if (!NEED_ALL.includes(sceneType) && !chunk.some((w) => /[0-9०-९]/.test(w.w))) return null;
  const activeW = chunk.find((w) => t >= w.t && t < w.t + Math.max(w.d, 0.15) + 0.1);
  const pop = spring({frame: f - Math.round(chunk[0].t * fps), fps, config: {damping: 14, stiffness: 200}});

  if (style === 1) {
    // TYPEWRITER: letters type in with the voice, glass box, blinking cursor
    const shown = chunk.map((w) => {
      if (t < w.t) return '';
      const k = Math.min(1, (t - w.t) / Math.max(0.12, w.d * 0.8));
      const seg = (Intl as any).Segmenter ? new (Intl as any).Segmenter('hi', {granularity: 'grapheme'}) : null;
      const chars: string[] = seg ? Array.from(seg.segment(clean(w.w)), (x: any) => x.segment) : Array.from(clean(w.w));
      return chars.slice(0, Math.ceil(chars.length * k)).join('');
    }).filter(Boolean).join(' ');
    const cursor = Math.floor(f / 8) % 2 === 0;
    return (
      <>
        <NumberFlash w={activeW} t={t} color={accent} />
        <div style={{position: 'absolute', left: 60, right: 60, top: 1600, padding: '26px 34px', borderRadius: 22, background: '#05060fcc',
          border: `2px solid ${accent}`, boxShadow: `0 0 30px ${accent}55`, backdropFilter: 'blur(6px)'}}>
          <span style={{fontFamily: HIND, fontWeight: 700, fontSize: 66, lineHeight: 1.3, color: '#fff'}}>{shown}</span>
          <span style={{fontFamily: HIND, fontSize: 66, color: accent, opacity: cursor ? 1 : 0}}>▌</span>
        </div>
      </>
    );
  }

  if (style === 2) {
    // HIGHLIGHT BOX: active word sits on a coloured block that slides word to word
    return (
      <>
        <NumberFlash w={activeW} t={t} color={accent} />
        <div style={{position: 'absolute', left: 40, right: 40, top: 1620, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '10px 14px',
          transform: `translateY(${(1 - pop) * 40}px)`, opacity: pop}}>
          {chunk.map((w, i) => {
            const active = w === activeW;
            const k = active ? Math.min(1, (t - w.t) / 0.08) : 0;
            return <span key={i} style={{fontFamily: BALOO, fontWeight: 800, fontSize: 76, lineHeight: 1.2, padding: '2px 18px', borderRadius: 16,
              color: active ? '#05060f' : '#fff', background: active ? accent : 'transparent', transform: `scale(${1 + 0.08 * k}) rotate(${active ? -2 : 0}deg)`,
              textShadow: active ? 'none' : '0 5px 0 #000, 0 0 16px #000', boxShadow: active ? glow(accent, 0.4) : 'none'}}>{clean(w.w)}</span>;
          })}
        </div>
      </>
    );
  }

  // WORD POP (default): active word glows and pops
  return (
    <>
      <NumberFlash w={activeW} t={t} color={accent} />
      <div style={{position: 'absolute', left: 40, right: 40, top: 1620, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '6px 22px',
        transform: `scale(${0.8 + 0.2 * pop})`}}>
        {chunk.map((w, i) => {
          const active = w === activeW;
          return <span key={i} style={{fontFamily: NOTO, fontWeight: 900, fontSize: active ? 82 : 74, lineHeight: 1.25,
            color: active ? accent : '#fff', WebkitTextStroke: '3px #000', paintOrder: 'stroke',
            textShadow: active ? glow(accent, 0.6) : '0 6px 0 #000, 0 0 18px #000'}}>{clean(w.w)}</span>;
        })}
      </div>
    </>
  );
};
