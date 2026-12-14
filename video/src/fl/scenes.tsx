// Graphic scenes (guides/04-graphics.md): one object per scene that changes state on a spoken word.
// Times are absolute seconds of the composition. Cues are spoken words, turned into times by tools/ai_short.py.
// A missing cue falls back to a moment just after the scene starts, so a scene never breaks the render.
// New scenes for new topics go at the end of this file, in the same system (guides/04 «Writing a new scene»).
import React from 'react';
import {C, F, OUT4, POP, S, darkCard, mix, mixColor, p} from './theme';
import {Big3D} from './Title';

export type Scene = {
  kind: string; from: number; to: number;
  enter: 'cut' | 'zoom' | 'slide'; exit: 'cut' | 'zoom' | 'slide';
  titles: {white: string; gold?: string; at: number; goldAt?: number; until: number; style?: 'blur' | 'ink'; size?: number}[];
  cues: Record<string, number>;
  data?: Record<string, unknown>;
};
export type SceneProps = {t: number; s: Scene; waves: Record<string, number[]>};

const label = (size = 36, weight = 700): React.CSSProperties => ({fontFamily: F.display, fontWeight: Math.max(600, weight), fontSize: size, letterSpacing: -0.3});
const cue = (s: Scene, name: string, after = 0.4) => s.cues[name] ?? s.from + after;
const str = (s: Scene, key: string, dflt = '') => (typeof s.data?.[key] === 'string' ? (s.data[key] as string) : dflt);
const num = (s: Scene, key: string, dflt = 0) => (typeof s.data?.[key] === 'number' ? (s.data[key] as number) : dflt);
/** Size that keeps one line of 3D text inside the frame (Greek caps in the display face are ~0.66 em wide). */
const fit = (txt: string, size: number) => Math.min(size, Math.floor(960 / Math.max(1, txt.length * 0.66)));
const list = (s: Scene, key: string) => (Array.isArray(s.data?.[key]) ? (s.data[key] as string[]) : []);

/** Arrive: fade + rise, eased out, starting at a. */
const rise = (t: number, a: number, d = 0.5, y = 40): React.CSSProperties => {
  const k = p(t, a, d, OUT4);
  return {opacity: Math.min(1, k * 1.6), transform: `translateY(${(1 - k) * y}px)`};
};
/** Pop in with a small overshoot (never on opacity). */
const pop = (t: number, a: number, d = 0.45): React.CSSProperties => {
  const k = p(t, a, d, POP);
  return {opacity: p(t, a, 0.15), transform: `scale(${mix(0.6, 1, k)})`};
};

const Check: React.FC<{size: number; color: string; k?: number}> = ({size, color, k = 1}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5" fill="none" stroke={color} strokeWidth={3}
    strokeLinecap="round" strokeLinejoin="round" strokeDasharray={30} strokeDashoffset={30 * (1 - k)} /></svg>
);
const Cross: React.FC<{size: number; color: string; k?: number}> = ({size, color, k = 1}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke={color} strokeWidth={3}
    strokeLinecap="round" strokeDasharray={34} strokeDashoffset={34 * (1 - k)} /></svg>
);

// ── statement: the hook or one claim. A small kicker, a huge 3D word (one or two lines), an optional sub line.
// data: {kicker?, big, big2?, sub?, size?}   cues: {big, sub}
const Statement: React.FC<SceneProps> = ({t, s}) => {
  // the first scene is the thumbnail: its words are already readable on frame 0
  const big = s.from < 0.05 ? -0.35 : cue(s, 'big', 0.15), big2 = str(s, 'big2'), sub = str(s, 'sub');
  const size = Math.min(fit(str(s, 'big'), num(s, 'size', 170)), big2 ? fit(big2, 170) : 999);
  return (
    <>
      {str(s, 'kicker') ? <div style={{position: 'absolute', left: 0, width: 1080, top: 590, textAlign: 'center', fontFamily: F.sans, fontWeight: 700,
        fontSize: 40, letterSpacing: 8, color: C.ink, opacity: s.from < 0.05 ? 0.85 : 0.85 * p(t, s.from, 0.3)}}>{str(s, 'kicker')}</div> : null}
      <Big3D text={str(s, 'big')} at={big} t={t} top={680} size={size} />
      {big2 ? <Big3D text={big2} at={big + 0.12} t={t} top={680 + size * 1.05} size={size} /> : null}
      {sub ? <div style={{position: 'absolute', left: 90, width: 900, top: 700 + size * (big2 ? 2.25 : 1.25), textAlign: 'center', ...label(56, 800),
        color: C.ink, lineHeight: 1.15, ...rise(t, cue(s, 'sub', 1), 0.45, 20)}}>{sub}</div> : null}
    </>
  );
};

// ── three: 2-4 tilted cards, each lights up on its spoken word. data: {items: [..]}   cues: {i1, i2, i3, i4}
const Three: React.FC<SceneProps> = ({t, s}) => {
  const items = list(s, 'items').slice(0, 4);
  const lay = [{x: 130, rot: -2}, {x: 170, rot: 1.6}, {x: 130, rot: -1.4}, {x: 165, rot: 1.2}];
  const gap = items.length > 3 ? 190 : 225;
  return (
    <>
      {items.map((txt, i) => {
        const on = p(t, cue(s, `i${i + 1}`, 0.5 + i * 0.8) - 0.25, 0.25);
        const k = p(t, s.from + 0.25 + i * 0.08, 0.5, OUT4);
        return (
          <div key={i} style={{position: 'absolute', left: lay[i].x, top: 640 + i * gap, width: 780, height: gap - 45, borderRadius: 22,
            background: `linear-gradient(180deg, ${mixColor('#9E988F', '#F6F1E7', on)}, ${mixColor('#7F7A72', '#DCD5C8', on)})`,
            boxShadow: 'inset 0 2px 0 rgba(255,255,255,0.5), 0 24px 44px rgba(0,0,0,0.6)', display: 'flex', alignItems: 'center', gap: 32, padding: '0 30px',
            boxSizing: 'border-box', opacity: Math.min(1, k * 1.6),
            transform: `perspective(1400px) rotateY(${(1 - k) * -25}deg) rotate(${lay[i].rot}deg) translateY(${(1 - k) * 50}px)`}}>
            <div style={{width: 112, height: 112, borderRadius: 24, background: S.fill, ...S.solid3d(0.6), display: 'flex', alignItems: 'center',
              justifyContent: 'center', ...label(60, 800), color: C.onAccent, flexShrink: 0,
              filter: `saturate(${mix(0.4, 1, on)}) brightness(${mix(0.75, 1, on)})`}}>{i + 1}</div>
            <div style={{...label(46, 800), color: mixColor('#3B3833', '#141210', on), lineHeight: 1.12}}>{txt}</div>
          </div>
        );
      })}
    </>
  );
};

// ── number: a number counts up and lands on its word. data: {to, unit?, label?, from?}   cues: {count}
const NumberScene: React.FC<SceneProps> = ({t, s}) => {
  const at = cue(s, 'count', 0.6), to = num(s, 'to', 10), start = num(s, 'from', 0);
  const n = Math.round(mix(start, to, p(t, at - 0.6, 0.6, (v) => v)));
  return (
    <>
      <div style={{position: 'absolute', left: 0, width: 1080, top: 720, textAlign: 'center', ...rise(t, s.from + 0.05, 0.4, 20)}}>
        <span style={{...label(260, 800), letterSpacing: -6, ...S.text3d}}>{n}</span>
        {str(s, 'unit') ? <span style={{...label(80, 800), color: C.ink, marginLeft: 18}}>{str(s, 'unit')}</span> : null}
      </div>
      {str(s, 'label') ? <div style={{position: 'absolute', left: 90, width: 900, top: 1080, textAlign: 'center', ...label(52, 700),
        color: C.ink, lineHeight: 1.2, ...rise(t, at + 0.1, 0.45, 20)}}>{str(s, 'label')}</div> : null}
    </>
  );
};

// ── compare: «before» card (grey, ✕) and «after» card (accent, ✓). data: {before, after, beforeLines?, afterLines?}
// cues: {before, after}
const Compare: React.FC<SceneProps> = ({t, s}) => {
  const b = cue(s, 'before', 0.3), a = cue(s, 'after', 1.6);
  const box = (top: number, title: string, lines: string[], on: boolean, at: number) => {
    const k = p(t, at - 0.2, 0.3);
    return (
      <div style={{position: 'absolute', left: 110, top, width: 860, minHeight: 300, ...darkCard, padding: '34px 40px',
        border: `3px solid ${on ? mixColor(C.line, C.accent, k) : C.line}`, ...rise(t, at - 0.35, 0.45, 30)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
          {on ? <Check size={70} color={C.accent} k={p(t, at, 0.35)} /> : <Cross size={64} color={C.red} k={p(t, at, 0.3)} />}
          <span style={{...label(56, 800), color: on ? mixColor(C.greyHi, C.ink, k) : C.greyHi}}>{title}</span>
        </div>
        {lines.map((l, i) => <div key={i} style={{...label(40, 600), color: on ? C.ink : C.greyHi, marginTop: 18, opacity: p(t, at + 0.1 + i * 0.08, 0.3)}}>{l}</div>)}
      </div>
    );
  };
  return (
    <>
      {box(640, str(s, 'before', 'Πριν'), list(s, 'beforeLines'), false, b)}
      {box(1010, str(s, 'after', 'Μετά'), list(s, 'afterLines'), true, a)}
    </>
  );
};

// ── checklist: up to 5 rows, each ticks on its word. data: {items: [..]}   cues: {c1 … c5}
const Checklist: React.FC<SceneProps> = ({t, s}) => {
  const items = list(s, 'items').slice(0, 5);
  return (
    <div style={{position: 'absolute', left: 110, top: 640, width: 860, ...darkCard, padding: '28px 36px', ...rise(t, s.from, 0.45, 30)}}>
      {items.map((txt, i) => {
        const at = cue(s, `c${i + 1}`, 0.5 + i * 0.7), k = p(t, at - 0.2, 0.25);
        return (
          <div key={i} style={{display: 'flex', alignItems: 'center', gap: 26, padding: '18px 0', borderTop: i ? `1.5px solid ${C.line}` : undefined}}>
            <div style={{width: 74, height: 74, borderRadius: 18, border: `3px solid ${mixColor(C.grey, C.accent, k)}`, display: 'flex',
              alignItems: 'center', justifyContent: 'center', background: mixColor(C.card, C.accentLo, k * 0.35), flexShrink: 0}}>
              <Check size={54} color={C.accent} k={p(t, at, 0.3)} />
            </div>
            <span style={{...label(46, 700), color: mixColor(C.greyHi, C.ink, k), lineHeight: 1.15}}>{txt}</span>
          </div>
        );
      })}
    </div>
  );
};

// ── calendar: days fill one by one, then a done pill. data: {days (7|14|28), head?, done?}   cues: {fill, done}
const Calendar: React.FC<SceneProps> = ({t, s}) => {
  const days = Math.min(28, Math.max(7, num(s, 'days', 7))), fill = cue(s, 'fill', 0.5), done = cue(s, 'done', 2.2);
  const cell = days > 14 ? 98 : 118;
  return (
    <>
      <div style={{position: 'absolute', left: 120, top: 640, width: 840, ...darkCard, padding: 34, ...rise(t, s.from, 0.45, 30)}}>
        {str(s, 'head') ? <div style={{...label(36, 700), letterSpacing: 3, color: C.ink, marginBottom: 22}}>{str(s, 'head')}</div> : null}
        <div style={{display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: 12}}>
          {Array.from({length: days}, (_, i) => {
            const k = p(t, fill - 0.3 + i * (1.2 / days), 0.15);
            return (
              <div key={i} style={{height: cell, borderRadius: 14, border: `2px solid ${mixColor(C.line, C.accentLo, k)}`, display: 'flex',
                alignItems: 'center', justifyContent: 'center', background: mixColor(C.card, C.accentLo, k * 0.25), ...label(30, 700), color: C.greyHi}}>
                {k > 0.5 ? <Check size={52} color={C.accent} k={Math.min(1, (k - 0.5) * 2)} /> : i + 1}
              </div>
            );
          })}
        </div>
      </div>
      {str(s, 'done') ? <div style={{position: 'absolute', left: 240, width: 600, top: days > 14 ? 1330 : 1180, height: 140, borderRadius: 70,
        background: S.fill, ...S.solid3d(0.8), display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 16, ...pop(t, done - 0.3)}}>
        <Check size={72} color={C.onAccent} k={p(t, done - 0.15, 0.35)} />
        <span style={{...label(50, 800), color: C.onAccent}}>{str(s, 'done')}</span>
      </div> : null}
    </>
  );
};

// ── dial: a ring fills to a value (minutes of screen time, hours, %). data: {value, max, unit?, label?}   cues: {fill}
const Dial: React.FC<SceneProps> = ({t, s}) => {
  const at = cue(s, 'fill', 0.5), value = num(s, 'value', 10), max = Math.max(1, num(s, 'max', 60));
  const k = p(t, at - 0.5, 0.9, OUT4), r = 260, len = 2 * Math.PI * r, frac = Math.min(1, value / max) * k;
  return (
    <>
      <div style={{position: 'absolute', left: 540 - 300, top: 640, width: 600, height: 600, ...rise(t, s.from, 0.45, 20)}}>
        <svg width={600} height={600}>
          <circle cx={300} cy={300} r={r} fill="none" stroke={C.line} strokeWidth={34} />
          <circle cx={300} cy={300} r={r} fill="none" stroke={C.accent} strokeWidth={34} strokeLinecap="round"
            strokeDasharray={len} strokeDashoffset={len * (1 - frac)} transform="rotate(-90 300 300)" />
        </svg>
        <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
          <span style={{...label(190, 800), letterSpacing: -4, ...S.text3d}}>{Math.round(value * k)}</span>
          {str(s, 'unit') ? <span style={{...label(56, 800), color: C.ink, marginTop: -10}}>{str(s, 'unit')}</span> : null}
        </div>
      </div>
      {str(s, 'label') ? <div style={{position: 'absolute', left: 90, width: 900, top: 1290, textAlign: 'center', ...label(50, 700), color: C.ink,
        ...rise(t, at + 0.3, 0.45, 20)}}>{str(s, 'label')}</div> : null}
    </>
  );
};

// ── text: no object; the title or the karaoke pill carries the line (a pause scene between objects).
const Text: React.FC<SceneProps> = () => null;

// ── aroll: the avatar on screen (FlShort draws the video). Optional hook words over the chest, never on the face:
// data: {kicker?, big?}   cues: {big}. Without `big`, FlShort shows the karaoke pill (scenes.json "pill").
const ARollText: React.FC<SceneProps> = ({t, s}) => {
  if (!str(s, 'big')) return null;
  const at = s.from < 0.05 ? -0.35 : cue(s, 'big', 0.1);
  return (
    <>
      {str(s, 'kicker') ? <div style={{position: 'absolute', left: 0, width: 1080, top: 1060, textAlign: 'center', ...label(48, 800), letterSpacing: 4,
        color: '#FFFFFF', textShadow: '0 4px 14px rgba(0,0,0,0.8)', opacity: s.from < 0.05 ? 1 : p(t, s.from, 0.2)}}>{str(s, 'kicker')}</div> : null}
      <Big3D text={str(s, 'big')} at={at} t={t} top={1125} size={fit(str(s, 'big'), num(s, 'size', 130))} />
    </>
  );
};

// ── cta: a big 3D accent pill («Link στο bio» or «Γράψε ΟΘΟΝΗ»), chevrons pointing up to the bio.
// data: {text, sub?}   cues: {cta}
const Cta: React.FC<SceneProps> = ({t, s}) => {
  const at = cue(s, 'cta', 0.2);
  return (
    <>
      {[0, 1, 2].map((i) => (
        <div key={i} style={{position: 'absolute', left: 0, width: 1080, top: 560 - i * 70, textAlign: 'center', opacity: p(t, at + 0.2 + i * 0.12, 0.2),
          color: C.accent, ...label(90, 800)}}>^</div>
      ))}
      <div style={{position: 'absolute', left: 140, width: 800, top: 760, height: 200, borderRadius: 100, background: S.fill, ...S.solid3d(1),
        display: 'flex', alignItems: 'center', justifyContent: 'center', ...pop(t, at)}}>
        <span style={{...label(80, 800), color: C.onAccent, letterSpacing: -1}}>{str(s, 'text', 'Link στο bio')}</span>
      </div>
      {str(s, 'sub') ? <div style={{position: 'absolute', left: 90, width: 900, top: 1010, textAlign: 'center', ...label(48, 700), color: C.ink,
        ...rise(t, at + 0.3, 0.4, 16)}}>{str(s, 'sub')}</div> : null}
    </>
  );
};

export const SCENES: Record<string, React.FC<SceneProps>> = {
  statement: Statement, three: Three, number: NumberScene, compare: Compare, checklist: Checklist, calendar: Calendar,
  dial: Dial, text: Text, aroll: ARollText, cta: Cta,
};
