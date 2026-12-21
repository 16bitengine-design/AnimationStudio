import React from 'react';
import {AbsoluteFill} from 'remotion';
import {MotionLayer} from './MotionLayer';

/**
 * Synthetic visual regression: the magenta object must travel horizontally
 * while the background remains fixed. The CI pixel test inspects the MP4.
 */
export const MotionLayerRegression: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: '#101820', overflow: 'hidden'}}>
    <MotionLayer keyframes={[
      {frame: 0, x: 0, y: 0},
      {frame: 44, x: 400, y: 0},
      {frame: 89, x: 0, y: 0},
    ]}>
      <div style={{
        position: 'absolute',
        left: 80,
        top: 500,
        width: 100,
        height: 100,
        backgroundColor: '#ff00ff',
      }} />
    </MotionLayer>
  </AbsoluteFill>
);
