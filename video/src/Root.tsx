import React from 'react';
import {Composition} from 'remotion';
import {EngineSmokeTest} from './EngineSmokeTest';
import {PaperBoatEpisode} from './PaperBoatEpisode';
import {MotionLayerRegression} from './MotionLayerRegression';
import {AtmosphereContinuityRegression} from './AtmosphereContinuityRegression';

// The PaperBoat composition is an internal development preview. Its 48-second
// vector scene and generated soundscape are not an approved release deliverable.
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
      id="MotionLayerRegression"
      component={MotionLayerRegression}
      durationInFrames={90}
      fps={30}
      width={720}
      height={1280}
    />
    <Composition
      id="AtmosphereContinuityRegression"
      component={AtmosphereContinuityRegression}
      durationInFrames={45 * 30}
      fps={30}
      width={1080}
      height={1920}
    />
    <Composition
      id="PaperBoatDevelopmentPreview"
      component={PaperBoatEpisode}
      durationInFrames={48 * 30}
      fps={30}
      width={1080}
      height={1920}
    />
  </>
);
