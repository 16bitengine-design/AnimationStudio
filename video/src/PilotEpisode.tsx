import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export type PilotEpisodeProps = {
  channel: string;
  shotFiles: string[];
};

export const PilotEpisode: React.FC<PilotEpisodeProps> = ({channel, shotFiles}) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const shotFrames = 5 * fps;
  const shotIndex = Math.min(shotFiles.length - 1, Math.floor(frame / shotFrames));
  const localFrame = frame - shotIndex * shotFrames;
  const progress = interpolate(localFrame, [0, shotFrames - 1], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const zoom = interpolate(progress, [0, 1], [1, 1.065]);
  const direction = shotIndex % 2 === 0 ? 1 : -1;
  const drift = direction * interpolate(progress, [0, 1], [-1.1, 1.1]);
  const source = staticFile(shotFiles[shotIndex]);

  if (shotFiles.length !== 10) {
    throw new Error(`Pilot ${channel} requires exactly 10 approved shot images; received ${shotFiles.length}.`);
  }

  return (
    <AbsoluteFill style={{backgroundColor: '#080b12', overflow: 'hidden'}}>
      <Img
        src={source}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `scale(${zoom}) translateX(${drift}%)`,
          transformOrigin: '50% 50%',
        }}
      />
      <AbsoluteFill
        style={{
          pointerEvents: 'none',
          background: 'linear-gradient(180deg, rgba(0,0,0,0.08) 0%, transparent 24%, transparent 76%, rgba(0,0,0,0.16) 100%)',
        }}
      />
    </AbsoluteFill>
  );
};

export const pilotDurationInFrames = 50 * 30;
