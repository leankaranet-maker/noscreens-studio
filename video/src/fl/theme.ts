// Colours, type and motion shared by every scene (guides/04-graphics.md). Colours come from the brand palette
// (../brand.ts); FlShort calls applyBrand() once per frame before any scene draws.
import type React from 'react';
import {Easing, interpolate} from 'remotion';
import {sans, mono, display} from '../fonts';
import {DEFAULT_BRAND, PALETTES, Palette} from '../brand';

export const FPS = 30;
export const W = 1080;
export const H = 1920;

const neutral = {
  dim: '#9A9A9A',      // karaoke: not yet spoken
  grey: '#4A4A4A',     // inactive objects
  greyHi: '#6B6B6B',
  line: '#2A2A2E',     // card edges, bars
  card: '#15161A',
  red: '#C8463C',      // only for ✕
  cream: '#EFE9DD',    // list cards
};

export const C = {...neutral, ...PALETTES[DEFAULT_BRAND]} as typeof neutral & Palette;

/** Styles that depend on the palette, rebuilt by applyBrand. */
export const S = {
  fill: '',                                    // 3D accent fill for objects
  text3d: {} as React.CSSProperties,           // 3D accent text (hook words, CTA)
  solid3d: (lift = 1): React.CSSProperties => ({}),
};

const rgba = (c: [number, number, number], a: number) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;

export const applyBrand = (name?: string) => {
  Object.assign(C, PALETTES[name ?? DEFAULT_BRAND] ?? PALETTES[DEFAULT_BRAND]);
  S.fill = `linear-gradient(180deg, ${C.accentHi} 0%, ${C.accent} 45%, ${C.accentLo} 80%, ${C.edge} 100%)`;
  S.text3d = {
    backgroundImage: `linear-gradient(180deg, ${C.accentHi} 0%, ${C.accent} 55%, ${C.accentLo} 100%)`,
    WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent',
    filter: `drop-shadow(0 6px 0 ${C.edge}) drop-shadow(0 14px 18px rgba(0,0,0,0.55))`,
  };
  S.solid3d = (lift = 1) => ({
    boxShadow: `inset 0 2px 0 rgba(255,255,255,0.45), inset 0 -${6 * lift}px 0 rgba(0,0,0,0.3), 0 ${18 * lift}px ${36 * lift}px rgba(0,0,0,0.6), 0 0 ${40 * lift}px ${rgba(C.glow, 0.18)}`,
  });
};
applyBrand();

export const glow = (a: number) => rgba(C.glow, a);

/** Dark glass card. */
export const darkCard: React.CSSProperties = {
  background: 'linear-gradient(180deg, #24252B 0%, #141519 100%)',
  border: '1.5px solid rgba(255,255,255,0.08)',
  borderRadius: 22,
  boxShadow: 'inset 0 1px 0 rgba(255,255,255,0.08), 0 30px 60px rgba(0,0,0,0.65)',
  boxSizing: 'border-box',
};

export const F = {sans, mono, display};

// Motion (guides/04 «Motion»): arrivals ease out ≤ 0.8 s, exits ease in and shorter, a small overshoot on pops only.
export const OUT = Easing.bezier(0.22, 1, 0.36, 1);
export const OUT4 = Easing.bezier(0.16, 1, 0.3, 1);
export const IN3 = Easing.bezier(0.55, 0, 0.85, 0.35);
export const POP = Easing.out(Easing.back(1.5));

/** 0 → 1 between seconds a and a+d of the timeline (absolute seconds), eased, clamped. */
export const p = (t: number, a: number, d: number, ease = OUT) =>
  interpolate(t, [a, a + d], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});

export const mix = (a: number, b: number, k: number) => a + (b - a) * k;

/** Mix two hex colours (#rrggbb). */
export const mixColor = (a: string, b: string, k: number) => {
  const h = (s: string) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16));
  const [x, y] = [h(a), h(b)];
  return '#' + x.map((v, i) => Math.round(mix(v, y[i], k)).toString(16).padStart(2, '0')).join('');
};
