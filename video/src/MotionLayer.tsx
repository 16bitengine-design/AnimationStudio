import React, {type ReactNode} from 'react';
import {interpolate, useCurrentFrame} from 'remotion';

export type MotionKeyframe = {
  /** Absolute frame within the Remotion composition. */
  frame: number;
  x: number;
  y: number;
  rotation?: number;
  scale?: number;
  opacity?: number;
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

  if (keyframes.length < 2) {
    throw new Error('MotionLayer requires at least two authored keyframes.');
  }
  for (let index = 0; index < keyframes.length; index++) {
    const keyframe = keyframes[index];
    if (
      !Number.isFinite(keyframe.frame) ||
      !Number.isFinite(keyframe.x) ||
      !Number.isFinite(keyframe.y) ||
      (index > 0 && keyframe.frame <= keyframes[index - 1].frame)
    ) {
      throw new Error('MotionLayer keyframes must have finite values and strictly increasing frames.');
    }
  }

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
