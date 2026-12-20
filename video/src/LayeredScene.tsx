import React, {type ReactNode} from 'react';

/**
 * Shared 2.5D scene compositor.
 *
 * Artwork is authored as independent depth planes, then receives subtle
 * frame-driven parallax. The component deliberately does not manufacture
 * artwork: callers must supply coherent, approved scene layers.
 */
export type SceneDepth = 'background' | 'far' | 'middle' | 'hero' | 'foreground' | 'atmosphere';

const DEPTH_FACTOR: Record<SceneDepth, number> = {
  background: 0.12,
  far: 0.28,
  middle: 0.48,
  hero: 0.72,
  foreground: 1,
  atmosphere: 0.18,
};

export const ParallaxLayer: React.FC<{
  depth: SceneDepth;
  frame: number;
  children: ReactNode;
  driftX?: number;
  driftY?: number;
  scaleDrift?: number;
}> = ({depth, frame, children, driftX = 0, driftY = 0, scaleDrift = 0}) => {
  const factor = DEPTH_FACTOR[depth];
  const x = Math.sin(frame * 0.006) * driftX * factor;
  const y = Math.cos(frame * 0.005) * driftY * factor;
  const scale = 1 + Math.sin(frame * 0.003) * scaleDrift * factor;
  return <g transform={`translate(${x} ${y}) scale(${scale})`}>{children}</g>;
};

/** A shared scene-plane wrapper keeps visual depth rules consistent. */
export const LayeredScene: React.FC<{
  frame: number;
  children: ReactNode;
}> = ({frame, children}) => (
  <g data-scene-compositor="layered-2.5d" data-frame={frame}>{children}</g>
);
