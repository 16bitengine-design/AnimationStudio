import React from 'react';
import {Composition} from 'remotion';
import {EngineSmokeTest} from './EngineSmokeTest';

// Pilot image-sequence compositions are intentionally not registered as
// production renders: camera drift over still artwork is not genuine animation.
export const Root: React.FC = () => (
  <Composition
    id="EngineSmokeTest"
    component={EngineSmokeTest}
    durationInFrames={90}
    fps={30}
    width={720}
    height={1280}
  />
);
