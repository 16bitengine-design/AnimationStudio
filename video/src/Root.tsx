import React from 'react';
import {Composition} from 'remotion';
import {EngineSmokeTest} from './EngineSmokeTest';
import {PilotEpisode} from './PilotEpisode';

const channels = [
  'consequence-engine',
  'feelings-have-physics',
  'civilizations-of-the-impossible',
  'living-blueprint',
  'the-unseen-connection',
] as const;

const PilotComposition: React.FC<{channel: string}> = ({channel}) => (
  <PilotEpisode
    channel={channel}
    shotFiles={Array.from({length: 10}, (_, index) =>
      `pilots/${channel}/shot-${String(index + 1).padStart(2, '0')}.jpg`,
    )}
  />
);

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
    {channels.map((channel) => (
      <Composition
        key={channel}
        id={channel}
        component={PilotComposition}
        durationInFrames={1500}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{channel}}
      />
    ))}
  </>
);
