import React, {type ReactNode} from 'react';
import {interpolate, useCurrentFrame} from 'remotion';

export type MotionKeyframe = {
  /** Absolute frame within the owning shot or composition. */
  frame: number;
  /** Translation in composition pixels. */
  x: number;
  /** Translation in composition pixels. */
  y: number;
  rotation?: number;
  scale?: number;
  opacity?: number;
};

export const validateMotionKeyframes = (
  keyframes: MotionKeyframe[],
  maxFrame = 149,
): void => {
  if (keyframes.length < 2) {
    throw new Error('MotionLayer requires at least two authored keyframes.');
  }
  for (let index = 0; index < keyframes.length; index++) {
    const keyframe = keyframes[index];
    const numericValues = [
      keyframe.frame, keyframe.x, keyframe.y,
      keyframe.rotation ?? 0, keyframe.scale ?? 1, keyframe.opacity ?? 1,
    ];
    if (!numericValues.every(Number.isFinite)) {
      throw new Error('MotionLayer keyframe channels must all be finite numbers.');
    }
    if (!Number.isInteger(keyframe.frame) || keyframe.frame < 0 || keyframe.frame > maxFrame) {
      throw new Error(`MotionLayer frame indices must be whole numbers from 0 through ${maxFrame}.`);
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
  maxFrame?: number;
};

/** Animates an independently extracted transparent layer using authored physical keyframes. */
export const MotionLayer: React.FC<MotionLayerProps> = ({
  children,
  keyframes,
  transformOrigin = '50% 50%',
  maxFrame = 149,
}) => {
  const frame = useCurrentFrame();
  validateMotionKeyframes(keyframes, maxFrame);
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
    <div style={{
      position: 'absolute', inset: 0, opacity,
      transform: `translate3d(${x}px, ${y}px, 0) rotate(${rotation}deg) scale(${scale})`,
      transformOrigin, willChange: 'transform, opacity',
    }}>
      {children}
    </div>
  );
};
