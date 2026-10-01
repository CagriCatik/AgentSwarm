import React, { memo } from 'react';
import { Handle, Position } from '@xyflow/react';
import { FileCheck2 } from 'lucide-react';
import { WorkflowNodeData } from '../../../types/workflow';

export const OutputNode = memo(({ data, selected }: { data: WorkflowNodeData; selected?: boolean }) => {
  const isRunning = data.status === 'running';
  const isSuccess = data.status === 'success';

  return (
    <div
      className={`wf-node wf-node-output ${selected ? 'selected' : ''} ${
        isRunning ? 'node-running' : ''
      }`}
    >
      <Handle
        type="target"
        position={Position.Left}
        id="left"
        className="wf-handle"
      />

      <div className="wf-node-header">
        <div className="wf-node-title-group">
          <div className="wf-node-icon-box" style={{ color: 'var(--accent-emerald)' }}>
            <FileCheck2 size={15} />
          </div>
          <div>
            <div className="wf-node-title">{data.label}</div>
            <div style={{ fontSize: 9, color: 'var(--accent-emerald)', fontWeight: 600 }}>Action Plan</div>
          </div>
        </div>

        <div
          className={`wf-node-status-chip ${
            isSuccess ? 'status-success' : 'status-idle'
          }`}
        >
          {data.status}
        </div>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
        <div className="wf-node-task-box">
          {typeof data.activeTask === 'string' ? data.activeTask : 'Triage summary & remediation ready'}
        </div>

        <div className="wf-node-footer-bar">
          <span>Live Operator Advice</span>
          {data.durationMs !== undefined && (
            <span style={{ color: 'var(--accent-blue)', fontFamily: 'JetBrains Mono, monospace' }}>
              {data.durationMs}ms
            </span>
          )}
        </div>
      </div>
    </div>
  );
});
