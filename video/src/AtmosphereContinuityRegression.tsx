import React from 'react';
import {AbsoluteFill} from 'remotion';
import {SceneEpisode, SceneEpisodeShot} from './SceneEpisode';

/** Nine hard cuts under one uninterrupted, moving rain layer. */
const stationary = [{frame: 0, x: 0, y: 0}, {frame: 149, x: 0, y: 0}];
const shots: SceneEpisodeShot[] = Array.from({length: 9}, (_, index) => ({
  shot_id: `cut-${index + 1}`,
  backgroundColor: '#101820',
  layers: [
    {layer_id: `background-${index + 1}`, role: 'background', file: `atmosphere-regression/background-${index + 1}.png`},
    {layer_id: `environment-${index + 1}`, role: 'environment', file: 'atmosphere-regression/environment.png', motion_keyframes: stationary},
    {layer_id: `subject-${index + 1}`, role: 'subject', file: 'atmosphere-regression/subject.png', motion_keyframes: stationary},
  ],
}));
const totalFrames = shots.length * 150;
const rainMotion = [{frame: 0, x: 0, y: 0}, {frame: totalFrames - 1, x: 0, y: 675}];

export const AtmosphereContinuityRegression: React.FC = () => (
  <AbsoluteFill>
    <SceneEpisode shots={shots} ambientLayers={[
      {layer_id: 'continuous-rain', role: 'environment', file: 'atmosphere-regression/rain.png', motion_keyframes: rainMotion},
    ]} />
  </AbsoluteFill>
);
