import React, { memo } from 'react';
import { Handle, Position } from '@xyflow/react';
import { LineChart, BookOpen, Zap, ShieldCheck, Sparkles, Activity } from 'lucide-react';
import { WorkflowNodeData } from '../../../types/workflow';

export const AgentNode = memo(({ data, selected }: { data: WorkflowNodeData; selected?: boolean }) => {
  const isAnalyst = data.id.includes('analyst');
  const isKnowledge = data.id.includes('knowledge');
  const isExecutor = data.id.includes('executor');
  const isReviewer = data.id.includes('reviewer');

  const isRunning = data.status === 'running';
  const isSuccess = data.status === 'success';
  const isError = data.status === 'error';

  const accentColor = isAnalyst
    ? 'var(--accent-cyan)'
    : isKnowledge
    ? 'var(--accent-emerald)'
    : isExecutor
    ? 'var(--accent-amber)'
    : isReviewer
    ? 'var(--accent-purple, #8b5cf6)'
    : 'var(--accent-rose)';

  const IconComponent = isAnalyst
    ? LineChart
    : isKnowledge
    ? BookOpen
    : isExecutor
    ? Zap
    : isReviewer
    ? ShieldCheck
    : Sparkles;

  const port = data.metadata?.port
    ? `:${data.metadata.port}`
    : isAnalyst
    ? ':8101'
    : isKnowledge
    ? ':8102'
    : isExecutor
    ? ':8103'
    : isReviewer
    ? ':8104'
    : ':8105';

  return (
    <div
      className={`wf-node wf-node-agent ${selected ? 'selected' : ''} ${
        isRunning ? 'node-running' : isError ? 'node-error' : ''
      }`}
    >
      <Handle
        type="target"
        position={Position.Top}
        id="top"
        className="wf-handle"
      />

      <div className="wf-node-header">
        <div className="wf-node-title-group">
          <div className="wf-node-icon-box" style={{ color: accentColor }}>
            <IconComponent size={15} />
          </div>
          <div>
            <div className="wf-node-title">{data.label}</div>
            <div className="wf-node-subtitle">
              <span className="wf-node-badge-a2a">A2A</span>
              <span style={{ fontFamily: 'JetBrains Mono, monospace' }}>{port}</span>
            </div>
          </div>
        </div>

        <div
          className={`wf-node-status-chip ${
            isRunning ? 'status-running' : isSuccess ? 'status-success' : isError ? 'status-error' : 'status-idle'
          }`}
        >
          {isRunning && (
            <div className="status-dot-active" style={{ width: 4, height: 4, borderRadius: '50%', background: 'var(--accent-blue)' }} />
          )}
          {data.status}
        </div>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
        <div className="wf-node-task-box">
          {typeof data.activeTask === 'string' ? data.activeTask : 'Awaiting dispatch directive...'}
        </div>

        <div className="wf-node-footer-bar">
          <span>FastMCP Tools</span>
          {data.durationMs !== undefined && (
            <span
              style={{
                color: 'var(--accent-blue)',
                fontFamily: 'JetBrains Mono, monospace',
                display: 'flex',
                alignItems: 'center',
                gap: 3,
              }}
            >
              <Activity size={10} />
              {data.durationMs}ms
            </span>
          )}
        </div>
      </div>

      <Handle
        type="source"
        position={Position.Bottom}
        id="bottom"
        className="wf-handle"
      />
    </div>
  );
});
