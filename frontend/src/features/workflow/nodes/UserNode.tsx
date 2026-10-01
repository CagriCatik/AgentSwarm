import React, { memo } from 'react';
import { Handle, Position } from '@xyflow/react';
import { User } from 'lucide-react';
import { WorkflowNodeData } from '../../../types/workflow';

export const UserNode = memo(({ data, selected }: { data: WorkflowNodeData; selected?: boolean }) => {
  const isRunning = data.status === 'running';
  const isSuccess = data.status === 'success';

  return (
    <div
      className={`wf-node wf-node-user ${selected ? 'selected' : ''} ${
        isRunning ? 'node-running' : ''
      }`}
    >
      <div className="wf-node-header" style={{ marginBottom: 6 }}>
        <div className="wf-node-title-group">
          <div className="wf-node-icon-box" style={{ color: 'var(--accent-blue)' }}>
            <User size={14} />
          </div>
          <div>
            <div className="wf-node-title">{data.label}</div>
            <div className="wf-node-subtitle">Entrypoint</div>
          </div>
        </div>
        <div
          style={{
            width: 6,
            height: 6,
            borderRadius: '50%',
            backgroundColor: isSuccess ? 'var(--accent-emerald)' : isRunning ? 'var(--accent-blue)' : 'var(--text-muted)',
          }}
        />
      </div>

      <div className="wf-node-task-box">
        {typeof data.activeTask === 'string' ? data.activeTask : 'Awaiting command input'}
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
