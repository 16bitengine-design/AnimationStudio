import React from 'react';
import {Composition} from 'remotion';
import {EngineSmokeTest} from './EngineSmokeTest';
import {PaperBoatEpisode} from './PaperBoatEpisode';
import paperBoatStory from '../../episodes/consequence-engine/the-paper-boat-detour-01/story.json';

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
      durationInFrames={paperBoatStory.duration_seconds * 30}
      fps={30}
      width={1080}
      height={1920}
    />
  </>
);
