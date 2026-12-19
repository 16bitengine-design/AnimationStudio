import React from 'react';
import {Composition} from 'remotion';
import {EngineSmokeTest} from './EngineSmokeTest';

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
