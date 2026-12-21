import React, {type ReactNode} from 'react';
import {interpolate, useCurrentFrame} from 'remotion';

export type MotionKeyframe = {
  /** Absolute frame within the Remotion composition. */
  frame: number;
  /** Translation in composition pixels. */
  x: number;
  /** Translation in composition pixels. */
  y: number;
  rotation?: number;
  scale?: number;
  opacity?: number;
};

/**
 * Validate authored object-motion data before it reaches the renderer.
 * Rejecting malformed optional channels prevents NaN transforms and invisible
 * or mirrored subjects from silently entering a rendered episode.
 */
export const validateMotionKeyframes = (keyframes: MotionKeyframe[]): void => {
  if (keyframes.length < 2) {
    throw new Error('MotionLayer requires at least two authored keyframes.');
  }

  for (let index = 0; index < keyframes.length; index++) {
    const keyframe = keyframes[index];
    const numericValues = [
      keyframe.frame,
      keyframe.x,
      keyframe.y,
      keyframe.rotation ?? 0,
      keyframe.scale ?? 1,
      keyframe.opacity ?? 1,
    ];

    if (!numericValues.every(Number.isFinite)) {
      throw new Error('MotionLayer keyframe channels must all be finite numbers.');
    }
    if (!Number.isInteger(keyframe.frame) || keyframe.frame < 0 || keyframe.frame >= 150) {
      throw new Error('MotionLayer frame indices must be whole numbers from 0 through 149.');
    }
    if (index > 0 && keyframe.frame <= keyframes[index - 1].frame) {
      throw new Error('MotionLayer keyframe frames must be strictly increasing.');
    }
    if ((keyframe.scale ?? 1) <= 0) {
      throw new Error('MotionLayer scale must be greater than zero.');
    }
    if ((keyframe.opacity ?? 1) < 0 || (keyframe.opacity ?? 1) > 1) {
      throw new Error('MotionLayer opacity must be between 0 and 1.');
    }
  }
};

export type MotionLayerProps = {
  children: ReactNode;
  keyframes: MotionKeyframe[];
  transformOrigin?: string;
};

/**
 * Animates one independently extracted subject or prop through authored
 * physical keyframes. This is object motion, not camera motion or parallax.
 * Supply transparent cutouts as children, never a flattened scene.
 */
export const MotionLayer: React.FC<MotionLayerProps> = ({
  children,
  keyframes,
  transformOrigin = '50% 50%',
}) => {
  const frame = useCurrentFrame();
  validateMotionKeyframes(keyframes);

  const frames = keyframes.map((keyframe) => keyframe.frame);
  const valueAt = (read: (keyframe: MotionKeyframe) => number) =>
    interpolate(frame, frames, keyframes.map(read), {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });

  const x = valueAt((keyframe) => keyframe.x);
  const y = valueAt((keyframe) => keyframe.y);
  const rotation = valueAt((keyframe) => keyframe.rotation ?? 0);
  const scale = valueAt((keyframe) => keyframe.scale ?? 1);
  const opacity = valueAt((keyframe) => keyframe.opacity ?? 1);

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        opacity,
        transform: `translate3d(${x}px, ${y}px, 0) rotate(${rotation}deg) scale(${scale})`,
        transformOrigin,
        willChange: 'transform, opacity',
      }}
    >
      {children}
    </div>
  );
};
