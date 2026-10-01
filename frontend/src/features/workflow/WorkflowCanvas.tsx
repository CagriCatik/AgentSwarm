import React, { useMemo } from 'react';
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  BackgroundVariant,
  NodeMouseHandler,
} from '@xyflow/react';
import { useWorkflowStore } from '../../store/workflowStore';
import { UserNode } from './nodes/UserNode';
import { CoordinatorNode } from './nodes/CoordinatorNode';
import { AgentNode } from './nodes/AgentNode';
import { McpNode } from './nodes/McpNode';
import { DataSourceNode } from './nodes/DataSourceNode';
import { OutputNode } from './nodes/OutputNode';
import { ProtocolEdge } from './edges/ProtocolEdge';

export const WorkflowCanvas: React.FC = () => {
  const {
    nodes,
    edges,
    onNodesChange,
    onEdgesChange,
    setSelectedNode,
  } = useWorkflowStore();

  const nodeTypes = useMemo(
    () => ({
      user: UserNode,
      coordinator: CoordinatorNode,
      agent: AgentNode,
      mcp: McpNode,
      data: DataSourceNode,
      output: OutputNode,
    }),
    []
  );

  const edgeTypes = useMemo(
    () => ({
      protocol: ProtocolEdge,
    }),
    []
  );

  const handleNodeClick: NodeMouseHandler = (_, node) => {
    setSelectedNode(node as any);
  };

  const handlePaneClick = () => {
    setSelectedNode(null);
  };

  return (
    <div style={{ flex: 1, height: '100%', position: 'relative' }}>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        nodeTypes={nodeTypes}
        edgeTypes={edgeTypes}
        onNodeClick={handleNodeClick}
        onPaneClick={handlePaneClick}
        nodesConnectable={false}
        nodesDraggable={true}
        elementsSelectable={true}
        fitView
        fitViewOptions={{ padding: 0.36, includeHiddenNodes: false }}
        minZoom={0.25}
        maxZoom={1.5}
      >
        <Background variant={BackgroundVariant.Dots} gap={20} size={1} color="rgba(255, 255, 255, 0.07)" />
        <Controls
          position="top-right"
          showInteractive={false}
          style={{
            margin: '12px 12px 0 0',
          }}
        />
        <MiniMap
          position="bottom-left"
          nodeColor={(n) => {
            if (n.type === 'coordinator') return '#3b82f6';
            if (n.type === 'agent') return '#2563eb';
            if (n.type === 'mcp') return '#64748b';
            if (n.type === 'data') return '#475569';
            return '#334155';
          }}
          maskColor="rgba(6, 9, 17, 0.85)"
          style={{
            marginBottom: 12,
            marginLeft: 12,
          }}
        />
      </ReactFlow>
    </div>
  );
};
