import React, { memo } from 'react';
import { Handle, Position } from '@xyflow/react';
import { Server } from 'lucide-react';
import { WorkflowNodeData } from '../../../types/workflow';

export const McpNode = memo(({ data, selected }: { data: WorkflowNodeData; selected?: boolean }) => {
  const isRunning = data.status === 'running';

  return (
    <div
      className={`wf-node wf-node-mcp ${selected ? 'selected' : ''} ${
        isRunning ? 'node-running' : ''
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
          <div className="wf-node-icon-box" style={{ color: 'var(--text-secondary)' }}>
            <Server size={15} />
          </div>
          <div>
            <div className="wf-node-title">{data.label}</div>
            <div className="wf-node-subtitle">FastMCP Server :8000</div>
          </div>
        </div>

        <div className="wf-node-status-chip status-idle">
          {data.status}
        </div>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
        <div className="wf-node-task-box">
          {typeof data.activeTask === 'string' ? data.activeTask : 'Tool execution ready (8 tools)'}
        </div>

        <div style={{ fontSize: 9, color: 'var(--text-muted)', display: 'flex', justifyContent: 'space-between' }}>
          <span>Telemetry &bull; SOPs &bull; Warehouse &bull; Claims</span>
        </div>
      </div>

      <Handle
        type="source"
        position={Position.Bottom}
        id="bottom"
        className="wf-handle wf-handle-green"
      />
    </div>
  );
});
