import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export type PilotEpisodeProps = {
  channel: string;
  shotFiles: string[];
};

const ContinuousRain: React.FC<{frame: number}> = ({frame}) => (
  <AbsoluteFill style={{pointerEvents: 'none', opacity: 0.42}}>
    <svg width="100%" height="100%" viewBox="0 0 1080 1920" preserveAspectRatio="none">
      {Array.from({length: 150}, (_, index) => {
        const x = (index * 83) % 1080;
        const y = (index * 149 + frame * 27) % 2050 - 65;
        return (
          <line
            key={index}
            x1={x}
            y1={y}
            x2={x - 17}
            y2={y + 74}
            stroke="#b8d5e8"
            strokeWidth="2"
            strokeLinecap="round"
            opacity={0.28 + (index % 4) * 0.08}
          />
        );
      })}
    </svg>
  </AbsoluteFill>
);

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
      {channel === 'consequence-engine' ? <ContinuousRain frame={frame} /> : null}
    </AbsoluteFill>
  );
};

export const pilotDurationInFrames = 50 * 30;
