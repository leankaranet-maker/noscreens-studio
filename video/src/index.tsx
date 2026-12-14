// Entry: one composition, «FlShort», 1080x1920 at 30 fps. Its length and content come from props.json
// (tools/ai_short.py). Render with --props.
import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {FlShort, FlTimeline} from './fl/FlShort';

const EMPTY: FlTimeline = {fps: 30, durationInFrames: 30, brand: 'noscreens', audio: [], video: [], scenes: [], waves: {}, sfx: []};

const Root: React.FC = () => (
  <Composition id="FlShort" component={FlShort} width={1080} height={1920} fps={30} durationInFrames={30} defaultProps={{tl: EMPTY}}
    calculateMetadata={({props}) => ({durationInFrames: props.tl.durationInFrames})} />
);
registerRoot(Root);
