import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {MotionKeyframe, MotionLayer, validateMotionKeyframes} from './MotionLayer';

export type SceneLayerRole = 'background' | 'environment' | 'subject' | 'prop' | 'foreground';

export type SceneShotLayer = {
  layer_id: string;
  role: SceneLayerRole;
  file: string;
  motion_keyframes?: MotionKeyframe[];
};

export type SceneShotProps = {
  layers: SceneShotLayer[];
  backgroundColor?: string;
};

/**
 * Render one five-second shot from independently separated, approved image
 * layers. Moving layers use authored object keyframes; a background may stay
 * static. This component deliberately does not invent movement for still art.
 */
export const SceneShot: React.FC<SceneShotProps> = ({
  layers,
  backgroundColor = '#000000',
}) => {
  if (!Array.isArray(layers) || layers.length < 3) {
    throw new Error('SceneShot requires at least three independent scene layers.');
  }

  const ids = new Set<string>();
  const files = new Set<string>();
  let hasBackground = false;
  let hasEnvironment = false;
  let hasSubjectOrProp = false;

  for (const layer of layers) {
    if (!layer.layer_id?.trim() || ids.has(layer.layer_id)) {
      throw new Error('SceneShot layer IDs must be non-empty and unique.');
    }
    if (!layer.file?.trim() || files.has(layer.file)) {
      throw new Error('SceneShot layer files must be non-empty and unique.');
    }
    if (layer.file.startsWith('/') || layer.file.includes('..')) {
      throw new Error('SceneShot layer files must be safe public asset paths.');
    }
    ids.add(layer.layer_id);
    files.add(layer.file);
    hasBackground ||= layer.role === 'background';
    hasEnvironment ||= layer.role === 'environment' || layer.role === 'foreground';
    hasSubjectOrProp ||= layer.role === 'subject' || layer.role === 'prop';

    if (layer.role !== 'background' || layer.motion_keyframes?.length) {
      if (!layer.motion_keyframes) {
        throw new Error(`Moving layer "${layer.layer_id}" requires authored keyframes.`);
      }
      validateMotionKeyframes(layer.motion_keyframes);
    }
  }

  if (!hasBackground || !hasEnvironment || !hasSubjectOrProp) {
    throw new Error('SceneShot requires background, environment/foreground, and subject/prop layers.');
  }

  return (
    <AbsoluteFill style={{backgroundColor, overflow: 'hidden'}}>
      {layers.map((layer) => {
        const artwork = (
          <Img
            src={staticFile(layer.file)}
            alt=""
            style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'contain'}}
          />
        );
        return layer.motion_keyframes ? (
          <MotionLayer key={layer.layer_id} keyframes={layer.motion_keyframes}>
            {artwork}
          </MotionLayer>
        ) : (
          <AbsoluteFill key={layer.layer_id}>{artwork}</AbsoluteFill>
        );
      })}
    </AbsoluteFill>
  );
};
