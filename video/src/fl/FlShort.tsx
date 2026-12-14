// One Short: full-screen graphics synced to the voice, with optional A-roll (the avatar clip) for the hook, a bridge
// and the CTA. Built from tools/ai_short.py's props. Faceless brand: graphics only. Avatar brand: the avatar's own
// audio is the voice, and its video shows during «aroll» scenes.
import React from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {Bg} from './Bg';
import {SCENES, Scene} from './scenes';
import {IN3, OUT4, applyBrand, mix, p} from './theme';
import {Pill, PillWord, Title} from './Title';

export type FlTimeline = {
  fps: number; durationInFrames: number; brand: string;
  audio: {src: string; at: number; volume?: number}[];
  video: {src: string; at: number}[];          // A-roll source(s), placed on the timeline at `at` seconds
  scenes: Scene[];
  waves: Record<string, number[]>;
  sfx: {src: string; at: number; volume: number}[];
};

/** Scene wrapper: entry and exit transitions. Zoom-through and slide; one direction of travel, never a crossfade. */
const Wrap: React.FC<{s: Scene; t: number; children: React.ReactNode}> = ({s, t, children}) => {
  let scale = 1, blur = 0, x = 0, op = 1;
  if (s.enter === 'zoom') { const k = p(t, s.from, 0.5, OUT4); scale *= mix(0.75, 1, k); op *= Math.min(1, k * 3); }
  if (s.enter === 'slide') { const k = p(t, s.from - 0.15, 0.4, OUT4); x += (1 - k) * (0.12 * 1080 + 900); op *= Math.min(1, k * 2); }
  if (s.exit === 'zoom') { const k = p(t, s.to - 0.2, 0.2, IN3); scale *= mix(1, 1.2, k); blur += 10 * k; op *= 1 - k; }
  if (s.exit === 'slide') { const k = p(t, s.to - 0.15, 0.3, IN3); x -= k * (0.12 * 1080 + 900); op *= 1 - k * k; }
  return (
    <AbsoluteFill style={{transform: `translateX(${x}px) scale(${scale})`, filter: blur ? `blur(${blur}px)` : undefined, opacity: op}}>
      {children}
    </AbsoluteFill>
  );
};

/** The avatar on screen (A-roll): the clip itself, cropped to fill 9:16, muted (its sound is the voice track). */
const ARoll: React.FC<{s: Scene; tl: FlTimeline}> = ({s, tl}) => {
  const v = tl.video[0];
  if (!v) return null;
  const from = Math.round(s.from * tl.fps), dur = Math.max(1, Math.round((s.to - s.from) * tl.fps));
  return (
    <Sequence from={from} durationInFrames={dur} layout="none">
      <AbsoluteFill>
        <OffthreadVideo src={staticFile(v.src)} muted startFrom={Math.max(0, Math.round((s.from - v.at) * tl.fps))}
          style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </AbsoluteFill>
    </Sequence>
  );
};

export const FlShort: React.FC<{tl: FlTimeline}> = ({tl}) => {
  applyBrand(tl.brand);
  const frame = useCurrentFrame();
  const t = frame / tl.fps;
  const pre = (s: Scene) => (s.enter === 'slide' ? 0.15 : 0), post = (s: Scene) => (s.exit === 'slide' ? 0.15 : 0);
  const live = tl.scenes.filter((s) => t >= s.from - pre(s) && t < s.to + post(s));
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Bg t={t} />
      {live.map((s, i) => {
        const Comp = SCENES[s.kind];
        const title = s.titles.find((x, j) => t >= x.at - 0.05 && (t < x.until || j === s.titles.length - 1));
        const words = (s.data?.words as PillWord[] | undefined) ?? null;
        return (
          <Wrap key={`${s.kind}${i}`} s={s} t={t}>
            {s.kind === 'aroll' ? <ARoll s={s} tl={tl} /> : null}
            {Comp ? <Comp t={t} s={s} waves={tl.waves} /> : null}
            {title ? <TitleSwap title={title} t={t} last={title === s.titles[s.titles.length - 1]} /> : null}
            {words && !title ? <Pill words={words} t={t} from={s.from} to={s.to} top={(s.data?.pillTop as number) ?? 1450} /> : null}
          </Wrap>
        );
      })}
      {tl.audio.map((a, i) => (
        <Sequence key={`a${i}`} from={Math.round(a.at * tl.fps)}><Audio src={staticFile(a.src)} volume={a.volume ?? 1} /></Sequence>
      ))}
      {tl.sfx.map((a, i) => (
        <Sequence key={`s${i}`} from={Math.round(a.at * tl.fps)} durationInFrames={tl.fps * 3}><Audio src={staticFile(a.src)} volume={a.volume} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};

/** A title that is replaced mid-scene leaves quickly (exit shorter than entry). */
const TitleSwap: React.FC<{title: Scene['titles'][number]; t: number; last: boolean}> = ({title, t, last}) => {
  const k = last ? 0 : p(t, title.until - 0.15, 0.15, IN3);   // the last title leaves with its scene
  return (
    <div style={{opacity: 1 - k, transform: `translateY(${-k * 30}px)`, position: 'absolute', inset: 0}}>
      <Title s={title} t={t} />
    </div>
  );
};
