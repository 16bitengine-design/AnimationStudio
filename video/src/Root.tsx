import React from 'react';
import {Composition} from 'remotion';
import {EngineSmokeTest} from './EngineSmokeTest';
import {PaperBoatEpisode} from './PaperBoatEpisode';

export const Root: React.FC = () => (
  <>
    <Composition
      id="EngineSmokeTest"
      component={EngineSmokeTest}
      durationInFrames={90}
      fps={30}
      width={720}
      height={1280}
    />
    <Composition
      id="PaperBoatDetour"
      component={PaperBoatEpisode}
      durationInFrames={1080}
      fps={30}
      width={1080}
      height={1920}
    />
  </>
);
