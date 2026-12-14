// Scene title, top left (guides/04): a white line saying what happens, then a gold payoff line that lands on
// its spoken word. Two entrances, alternated per scene: per-word blur-in, or per-word grey → ink.
import React from 'react';
import {C, F, IN3, POP, glow, mix, mixColor, p} from './theme';

export type TitleSpec = {white: string; gold?: string; at: number; goldAt?: number; style?: 'blur' | 'ink'; size?: number};

const Words: React.FC<{text: string; at: number; color: string; style: 'blur' | 'ink'; t: number}> = ({text, at, color, style, t}) => (
  <>
    {text.split(' ').map((w, i) => {
      const k = p(t, at + i * 0.067, style === 'blur' ? 0.13 : 0.1);
      const c = style === 'ink' ? mixColor(C.grey, color, p(t, at + i * 0.085, 0.12)) : color;
      return (
        <span key={i} style={{display: 'inline-block', marginRight: '0.26em', color: c,
          opacity: style === 'blur' ? k : mix(0.25, 1, k), filter: style === 'blur' ? `blur(${(1 - k) * 6}px)` : undefined}}>{w}</span>
      );
    })}
  </>
);

/** The title goes with the scene, so it has no exit of its own. Heavy rounded type, ~62 px; the payoff line in the brand's title colour. */
export const Title: React.FC<{s: TitleSpec; t: number; top?: number}> = ({s, t, top = 400}) => {
  const style = s.style ?? 'blur';
  const size = s.size ?? 62;
  // the gold line's reveal ends on its word: start = word − its duration
  const gAt = (s.goldAt ?? s.at + 0.6) - 0.2;
  return (
    <div style={{position: 'absolute', left: 110, top, width: 880, fontFamily: F.display, fontWeight: 800, fontSize: size,
      lineHeight: 1.12, letterSpacing: -0.5, textShadow: '0 4px 14px rgba(0,0,0,0.6)'}}>
      <div><Words text={s.white} at={s.at} color={C.ink} style={style} t={t} /></div>
      {s.gold ? <div style={{marginTop: 2, textShadow: `0 0 26px ${glow(0.35)}, 0 4px 14px rgba(0,0,0,0.6)`}}>
        <Words text={s.gold} at={gAt} color={C.title} style={style} t={t} /></div> : null}
    </div>
  );
};

/** Big 3D statement word («ΜΗΔΕΝ ΚΑΒΓΑΔΕΣ», «10 ΛΕΠΤΑ»): accent fill, dark extrusion, glow. Pops in at `at`. */
export const Big3D: React.FC<{text: string; at: number; t: number; top: number; size?: number}> = ({text, at, t, top, size = 170}) => {
  const k = p(t, at, 0.5, POP);
  const depth = Array.from({length: 7}, (_, i) => `0 ${i + 1}px 0 ${mixColor(C.accentLo, C.edge, i / 6)}`).join(', ');
  return (
    <div style={{position: 'absolute', left: 0, width: 1080, top, textAlign: 'center', opacity: p(t, at, 0.15),
      transform: `scale(${mix(0.55, 1, k)})`, filter: `drop-shadow(0 0 30px ${glow(0.35)}) drop-shadow(0 18px 24px rgba(0,0,0,0.7))`}}>
      <span style={{position: 'relative', display: 'inline-block', whiteSpace: 'nowrap', fontFamily: F.display, fontWeight: 800, fontSize: size, letterSpacing: -2, lineHeight: 1}}>
        <span style={{position: 'absolute', inset: 0, color: C.edge, textShadow: depth}}>{text}</span>
        <span style={{position: 'relative', backgroundImage: `linear-gradient(180deg, ${C.accentHi} 0%, ${C.accent} 55%, ${C.accentLo} 100%)`,
          WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'}}>{text}</span>
      </span>
    </div>
  );
};

/** Karaoke pill: white rounded label, the words of the current phrase, spoken ones black, the rest grey. */
export type PillWord = {w: string; s: number; e: number; brk?: boolean};
export const Pill: React.FC<{words: PillWord[]; t: number; top?: number; from: number; to: number}> = ({words, t, top = 1450, from, to}) => {
  // phrases: break after a word marked brk (comma / full stop) or every 5 words
  const phrases: PillWord[][] = [];
  let cur: PillWord[] = [];
  words.forEach((w) => { cur.push(w); if (w.brk || cur.length >= 5) { phrases.push(cur); cur = []; } });
  if (cur.length) phrases.push(cur);
  const idx = phrases.findIndex((ph, i) => t < (phrases[i + 1]?.[0].s ?? Infinity) - 0.05);
  const ph = phrases[Math.max(0, idx)];
  if (!ph || t < from || t > to) return null;
  const start = ph[0].s - 0.05;
  const k = p(t, start, 0.18);
  return (
    <div style={{position: 'absolute', left: 0, width: 1080, top, display: 'flex', justifyContent: 'center'}}>
      <div style={{background: '#FFFFFF', borderRadius: 18, padding: '10px 30px 14px', fontFamily: F.display, fontWeight: 800, fontSize: 52,
        letterSpacing: -0.5, boxShadow: '0 14px 30px rgba(0,0,0,0.55)', transform: `scale(${mix(0.92, 1, k)})`, opacity: Math.min(1, k * 2)}}>
        {ph.map((w, i) => <span key={i} style={{color: t >= w.s - 0.03 ? '#111111' : '#A6A6A6', marginRight: i < ph.length - 1 ? '0.25em' : 0}}>{w.w}</span>)}
      </div>
    </div>
  );
};

/** Kicker line above a title, small tracked caps. */
export const Kicker: React.FC<{text: string; at: number; t: number; top?: number}> = ({text, at, t, top = 330}) => (
  <div style={{position: 'absolute', left: 92, top, fontFamily: F.sans, fontWeight: 600, fontSize: 34, letterSpacing: 6,
    color: C.greyHi, opacity: p(t, at, 0.3), transform: `translateY(${(1 - p(t, at, 0.4)) * 12}px)`}}>{text}</div>
);

export const exitK = (t: number, end: number, d = 0.2) => p(t, end - d, d, IN3);
