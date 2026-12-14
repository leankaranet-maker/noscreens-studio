// Brand palettes for the graphics. One per brand; a Short picks its brand in scenes.json ("brand": "noscreens").
// PLACEHOLDERS until Eva's branding files arrive (guides/04-graphics.md, «Brand»): replace the hex values, keep the keys.
// Rules: one accent per brand ("active" = turns accent); inactive things are grey; the background never changes.
export type Palette = {
  bg: string;          // near-black (or near-white) ground
  ink: string;         // main text
  accent: string;      // the one accent: objects turn this colour when they are spoken
  accentHi: string;    // light top of the 3D accent gradient
  accentLo: string;    // dark bottom of the 3D accent gradient
  edge: string;        // dark extrusion / outline of 3D accent text
  title: string;       // the payoff line of a title (a touch warmer or brighter than accent)
  onAccent: string;    // text drawn on an accent object
  glow: [number, number, number];   // radial glow from the bottom of the background (rgb)
  speck: string;       // the small twinkling specks
};

export const PALETTES: Record<string, Palette> = {
  // Faceless brand: calm teal on deep navy (screens off, evening calm). Placeholder.
  noscreens: {
    bg: '#07101A', ink: '#F2F5F7', accent: '#3CCFB4', accentHi: '#B8FFF0', accentLo: '#1E8F7C', edge: '#0E4A41',
    title: '#5BE3C9', onAccent: '#04221D', glow: [40, 170, 150], speck: '#9FF5E4',
  },
  // AI-avatar brand: warm gold, the look Leo tested on his own AI-voice Shorts. Placeholder.
  avatar: {
    bg: '#0B0907', ink: '#F5F1EA', accent: '#F2B53A', accentHi: '#FFD36B', accentLo: '#D98A12', edge: '#6E3E06',
    title: '#F5A023', onAccent: '#2A1A06', glow: [217, 120, 18], speck: '#FFC870',
  },
};

export const DEFAULT_BRAND = 'noscreens';
