import React from 'react';
import {AbsoluteFill, Img, Series, staticFile} from 'remotion';
import {MotionLayer, validateMotionKeyframes} from './MotionLayer';
import {SceneShot, SceneShotLayer} from './SceneShot';

export type SceneEpisodeShot = {
  shot_id: string;
  layers: SceneShotLayer[];
  backgroundColor?: string;
};

export type SceneEpisodeProps = {
  shots: SceneEpisodeShot[];
  /** Persistent animated atmosphere (e.g. rain, snow, drifting fog) spanning every cut. */
  ambientLayers?: SceneShotLayer[];
};

/**
 * Plays authored five-second shots without gaps. Episode-level atmosphere is
 * mounted above the shot sequence, so it is never reset at a cut.
 */
export const SceneEpisode: React.FC<SceneEpisodeProps> = ({shots, ambientLayers = []}) => {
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
  const durationInFrames = shots.length * 150;
  const ambientIds = new Set<string>();
  const ambientFiles = new Set<string>();
  for (const layer of ambientLayers) {
    if (!layer.layer_id?.trim() || ambientIds.has(layer.layer_id)) {
      throw new Error('Episode ambient layer IDs must be non-empty and unique.');
    }
    if (!layer.file?.trim() || layer.file.startsWith('/') || layer.file.includes('..') || ambientFiles.has(layer.file)) {
      throw new Error('Episode ambient layer files must be safe and unique public asset paths.');
    }
    if (layer.role !== 'environment' && layer.role !== 'foreground') {
      throw new Error('Episode ambient layers must use environment or foreground roles.');
    }
    if (!layer.motion_keyframes) {
      throw new Error(`Episode ambient layer "${layer.layer_id}" requires continuous authored keyframes.`);
    }
    validateMotionKeyframes(layer.motion_keyframes, durationInFrames - 1);
    if (layer.motion_keyframes[0].frame !== 0 || layer.motion_keyframes[layer.motion_keyframes.length - 1].frame !== durationInFrames - 1) {
      throw new Error(`Episode ambient layer \"${layer.layer_id}\" must cover every frame from 0 through ${durationInFrames - 1}.`);
    }
    const firstAmbientFrame = layer.motion_keyframes[0];
    const hasActualMovement = layer.motion_keyframes.slice(1).some((keyframe) =>
      keyframe.x !== firstAmbientFrame.x ||
      keyframe.y !== firstAmbientFrame.y ||
      (keyframe.rotation ?? 0) !== (firstAmbientFrame.rotation ?? 0) ||
      (keyframe.scale ?? 1) !== (firstAmbientFrame.scale ?? 1) ||
      (keyframe.opacity ?? 1) !== (firstAmbientFrame.opacity ?? 1)
    );
    if (!hasActualMovement) {
      throw new Error(`Episode ambient layer \"${layer.layer_id}\" must contain real animated movement, not a static overlay.`);
    }
    ambientIds.add(layer.layer_id);
    ambientFiles.add(layer.file);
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
      {ambientLayers.map((layer) => (
        <MotionLayer
          key={layer.layer_id}
          keyframes={layer.motion_keyframes!}
          maxFrame={durationInFrames - 1}
        >
          <Img src={staticFile(layer.file)} alt=""
            style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'contain'}} />
        </MotionLayer>
      ))}
    </AbsoluteFill>
  );
};
