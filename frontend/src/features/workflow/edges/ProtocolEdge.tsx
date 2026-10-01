import React, { memo, useState } from 'react';
import { EdgeLabelRenderer, getBezierPath, type EdgeProps } from '@xyflow/react';
import { ProtocolEdgeData } from '../../../types/workflow';

export const ProtocolEdge = memo(({
  id,
  sourceX,
  sourceY,
  targetX,
  targetY,
  sourcePosition,
  targetPosition,
  style = {},
  markerEnd,
  data,
}: EdgeProps) => {
  const edgeData = (data || {}) as ProtocolEdgeData;
  const protocol = edgeData.protocol || 'a2a';
  const isRunning = edgeData.status === 'running';
  const isSuccess = edgeData.status === 'success';
  const [isHovered, setIsHovered] = useState(false);

  const gradientId = `edge-flow-${id}`;
  const glowFilterId = `edge-glow-${id}`;

  const [edgePath, labelX, labelY] = getBezierPath({
    sourceX,
    sourceY,
    sourcePosition,
    targetX,
    targetY,
    targetPosition,
  });

  // Determine visual states
  const showFlowAnimation = isRunning;
  const showHoverGlow = isHovered && !isRunning;
  const showActiveHoverGlow = isHovered && isRunning;

  // Base stroke color
  const baseStroke = isRunning
    ? 'var(--accent-blue)'
    : isSuccess
      ? '#475569'
      : '#2b3548';

  // Hover-enhanced stroke
  const hoverStroke = isRunning
    ? '#60a5fa'
    : isSuccess
      ? '#64748b'
      : '#3b4a63';

  return (
    <>
      {/* SVG Defs for gradient and glow filter */}
      <defs>
        {showFlowAnimation && (
          <linearGradient id={gradientId} x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="transparent" />
            <stop offset="30%" stopColor="#3b82f6" stopOpacity="0.1" />
            <stop offset="50%" stopColor="#60a5fa" stopOpacity="0.9" />
            <stop offset="70%" stopColor="#3b82f6" stopOpacity="0.1" />
            <stop offset="100%" stopColor="transparent" />
            <animateTransform
              attributeName="gradientTransform"
              type="translate"
              values="-1 0; 1 0"
              dur="1.5s"
              repeatCount="indefinite"
            />
          </linearGradient>
        )}
        <filter id={glowFilterId} x="-40%" y="-40%" width="180%" height="180%">
          <feGaussianBlur stdDeviation={isRunning ? '4' : '3'} result="blur" />
          <feMerge>
            <feMergeNode in="blur" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>

      {/* Invisible wider hit-area for hover detection */}
      <path
        d={edgePath}
        fill="none"
        stroke="transparent"
        strokeWidth={24}
        style={{ cursor: 'pointer' }}
        onMouseEnter={() => setIsHovered(true)}
        onMouseLeave={() => setIsHovered(false)}
      />

      {/* Glow halo layer (visible on hover or when running) */}
      {(isHovered || isRunning) && (
        <path
          d={edgePath}
          fill="none"
          stroke={isRunning ? '#3b82f6' : '#475569'}
          strokeWidth={showActiveHoverGlow ? 8 : showHoverGlow ? 6 : 4}
          strokeLinecap="round"
          filter={`url(#${glowFilterId})`}
          opacity={showActiveHoverGlow ? 0.5 : showHoverGlow ? 0.3 : 0.2}
          style={{
            transition: 'stroke-width 0.25s ease, opacity 0.25s ease',
            pointerEvents: 'none',
          }}
        />
      )}

      {/* Main edge path */}
      <path
        d={edgePath}
        fill="none"
        stroke={isHovered ? hoverStroke : baseStroke}
        strokeWidth={isRunning ? 2 : isHovered ? 2 : 1.5}
        markerEnd={markerEnd as string}
        style={{
          transition: 'stroke 0.2s ease, stroke-width 0.2s ease',
          pointerEvents: 'none',
        }}
        className={isRunning ? 'edge-active-path' : ''}
      />

      {/* Flowing energy trail for running edges */}
      {showFlowAnimation && (
        <path
          d={edgePath}
          fill="none"
          stroke={`url(#${gradientId})`}
          strokeWidth={4}
          strokeLinecap="round"
          opacity={isHovered ? 0.9 : 0.6}
          style={{
            transition: 'opacity 0.25s ease',
            pointerEvents: 'none',
          }}
        />
      )}

      <EdgeLabelRenderer>
        <div
          className={`edge-label-container ${isRunning ? 'edge-label-active' : ''} ${isHovered ? 'edge-label-hovered' : ''}`}
          style={{
            transform: `translate(-50%, -50%) translate(${labelX}px,${labelY}px)`,
          }}
        >
          <span style={{ textTransform: 'uppercase' }}>
            {edgeData.label || protocol}
          </span>
          {edgeData.durationMs !== undefined && (
            <span style={{ color: 'var(--text-muted)', borderLeft: '1px solid var(--border-subtle)', paddingLeft: 4 }}>
              {edgeData.durationMs}ms
            </span>
          )}
        </div>
      </EdgeLabelRenderer>
    </>
  );
});
