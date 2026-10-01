import React, { memo } from 'react';
import { Handle, Position } from '@xyflow/react';
import { Database, FileText } from 'lucide-react';
import { WorkflowNodeData } from '../../../types/workflow';

export const DataSourceNode = memo(({ data, selected }: { data: WorkflowNodeData; selected?: boolean }) => {
  const isDb = data.id.includes('telemetry') || data.id.includes('task');
  const IconComponent = isDb ? Database : FileText;
  const subtitle = data.id.includes('telemetry')
    ? 'Telemetry & Metrics DB'
    : data.id.includes('knowledge')
    ? 'Markdown Knowledge Docs'
    : data.id.includes('task')
    ? 'Swarm Task Catalog'
    : 'Data Store';

  const defaultDesc = data.id.includes('telemetry')
    ? 'data/telemetry/*.json'
    : data.id.includes('task')
    ? 'data/tasks/*.json'
    : 'data/knowledge/*.md';

  return (
    <div className={`wf-node wf-node-data ${selected ? 'selected' : ''}`}>
      <Handle
        type="target"
        position={Position.Top}
        id="top"
        className="wf-handle wf-handle-green"
      />

      <div className="wf-node-header" style={{ marginBottom: 5 }}>
        <div className="wf-node-title-group">
          <div className="wf-node-icon-box" style={{ padding: 5, color: 'var(--text-secondary)' }}>
            <IconComponent size={13} />
          </div>
          <div>
            <div className="wf-node-title" style={{ fontSize: 11 }}>{data.label}</div>
            <div className="wf-node-subtitle">{subtitle}</div>
          </div>
        </div>
      </div>

      <div
        style={{
          fontSize: 9,
          color: 'var(--text-muted)',
          fontFamily: 'JetBrains Mono, monospace',
          whiteSpace: 'nowrap',
          overflow: 'hidden',
          textOverflow: 'ellipsis',
        }}
      >
        {typeof data.activeTask === 'string' ? data.activeTask : defaultDesc}
      </div>
    </div>
  );
});
