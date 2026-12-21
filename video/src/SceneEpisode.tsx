import React from 'react';
import {AbsoluteFill, Series} from 'remotion';
import {SceneShot, SceneShotLayer} from './SceneShot';

export type SceneEpisodeShot = {
  shot_id: string;
  layers: SceneShotLayer[];
  backgroundColor?: string;
};

export type SceneEpisodeProps = {
  shots: SceneEpisodeShot[];
};

/**
 * Plays authored five-second shots in sequence with no implicit gaps.
 * The caller must supply real, independently separated layer assets.
 */
export const SceneEpisode: React.FC<SceneEpisodeProps> = ({shots}) => {
  if (!Array.isArray(shots) || shots.length < 9 || shots.length > 12) {
    throw new Error('SceneEpisode must contain 9–12 five-second shots (45–60 seconds total).');
  }
  const shotIds = new Set<string>();
  for (const shot of shots) {
    if (!shot.shot_id?.trim() || shotIds.has(shot.shot_id)) {
      throw new Error('SceneEpisode shot IDs must be non-empty and unique.');
    }
    shotIds.add(shot.shot_id);
    if (!Array.isArray(shot.layers)) {
      throw new Error(`Shot "${shot.shot_id}" must contain a layer array.`);
    }
  }

  return (
    <AbsoluteFill>
      <Series>
        {shots.map((shot) => (
          <Series.Sequence key={shot.shot_id} durationInFrames={150}>
            <SceneShot layers={shot.layers} backgroundColor={shot.backgroundColor} />
          </Series.Sequence>
        ))}
      </Series>
    </AbsoluteFill>
  );
};
