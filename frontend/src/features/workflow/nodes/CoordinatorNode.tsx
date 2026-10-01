import React, { memo } from 'react';
import { Handle, Position } from '@xyflow/react';
import { Cpu, Activity } from 'lucide-react';
import { WorkflowNodeData } from '../../../types/workflow';

export const CoordinatorNode = memo(({ data, selected }: { data: WorkflowNodeData; selected?: boolean }) => {
  const isRunning = data.status === 'running';
  const isSuccess = data.status === 'success';
  const isError = data.status === 'error';

  return (
    <div
      className={`wf-node wf-node-coordinator ${selected ? 'selected' : ''} ${
        isRunning ? 'node-running' : isError ? 'node-error' : ''
      }`}
    >
      {/* Top Handle: Receives user query */}
      <Handle
        type="target"
        position={Position.Top}
        id="top"
        className="wf-handle"
      />

      <div className="wf-node-header">
        <div className="wf-node-title-group">
          <div className="wf-node-icon-box" style={{ color: 'var(--accent-blue)' }}>
            <Cpu size={16} />
          </div>
          <div>
            <div className="wf-node-title">{data.label}</div>
            <div className="wf-node-subtitle">smolagents Orchestrator</div>
          </div>
        </div>

        <div
          className={`wf-node-status-chip ${
            isRunning ? 'status-running' : isSuccess ? 'status-success' : isError ? 'status-error' : 'status-idle'
          }`}
        >
          {isRunning && <div className="status-dot-active" style={{ width: 4, height: 4, borderRadius: '50%', background: 'var(--accent-blue)' }} />}
          {data.status}
        </div>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
        <div className="wf-node-task-box">
          {typeof data.activeTask === 'string' ? data.activeTask : 'Awaiting incident triage request...'}
        </div>

        <div className="wf-node-footer-bar">
          <span>A2A Specialist Dispatch</span>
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

      {/* Right Handle: Synthesizes final advice to Output Node */}
      <Handle
        type="source"
        position={Position.Right}
        id="right"
        className="wf-handle"
      />

      {/* Bottom Handle: Dispatches to Specialist Agents */}
      <Handle
        type="source"
        position={Position.Bottom}
        id="bottom"
        className="wf-handle"
      />
    </div>
  );
});
