// The one background of every graphic scene (guides/04): the brand's dark ground, a radial glow from the bottom,
// soft out-of-focus bokeh and faint grain. It never changes between scenes. Radial, not linear: linear bands on dark.
import React from 'react';
import {AbsoluteFill, random} from 'remotion';
import {C, H, W, glow} from './theme';

const DOTS = Array.from({length: 26}, (_, i) => ({
  x: random(`bx${i}`) * W,
  y: H * 0.35 + random(`by${i}`) * H * 0.7,
  r: 18 + random(`br${i}`) * 70,
  a: 0.15 + random(`ba${i}`) * 0.12,
  drift: (random(`bd${i}`) - 0.5) * 14,
}));

// many tiny specks over the whole frame, each twinkling slowly
const SPECKS = Array.from({length: 150}, (_, i) => ({
  x: random(`sx${i}`) * W, y: random(`sy${i}`) * H, r: 1 + random(`sr${i}`) * 2.6,
  a: 0.25 + random(`sa${i}`) * 0.6, ph: random(`sp${i}`) * 6.28, sp: 0.6 + random(`sv${i}`) * 1.6,
}));

export const Bg: React.FC<{t: number}> = ({t}) => (
  <AbsoluteFill style={{background: C.bg, overflow: 'hidden'}}>
    <AbsoluteFill style={{background: `radial-gradient(ellipse 95% 55% at 50% 112%, ${glow(0.55)} 0%, ${glow(0.22)} 42%, rgba(0,0,0,0) 72%)`}} />
    <AbsoluteFill style={{background: `radial-gradient(ellipse 70% 35% at 50% 100%, ${glow(0.22)} 0%, rgba(0,0,0,0) 70%)`}} />
    <AbsoluteFill style={{background: `radial-gradient(ellipse 60% 30% at 95% 8%, ${glow(0.16)} 0%, rgba(0,0,0,0) 70%)`}} />
    {SPECKS.map((d, i) => (
      <div key={`s${i}`} style={{position: 'absolute', left: d.x, top: d.y + Math.sin(t * 0.3 * d.sp + d.ph) * 10, width: d.r * 2, height: d.r * 2, borderRadius: '50%',
        background: C.speck, opacity: d.a * (0.55 + 0.45 * Math.sin(t * d.sp + d.ph)), filter: d.r > 2.4 ? 'blur(1px)' : undefined}} />
    ))}
    {DOTS.map((d, i) => (
      <div key={i} style={{position: 'absolute', left: d.x - d.r, top: d.y - d.r + Math.sin(t * 0.25 + i) * d.drift,
        width: d.r * 2, height: d.r * 2, borderRadius: '50%', filter: `blur(${d.r * 0.35}px)`,
        background: `radial-gradient(circle, ${glow(d.a)} 0%, ${glow(d.a * 0.5)} 55%, rgba(0,0,0,0) 100%)`}} />
    ))}
    <AbsoluteFill style={{opacity: 0.07, mixBlendMode: 'overlay'}}>
      <svg width={W} height={H}>
        <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={3} /></filter>
        <rect width={W} height={H} filter="url(#grain)" />
      </svg>
    </AbsoluteFill>
  </AbsoluteFill>
);
