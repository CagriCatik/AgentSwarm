import { create } from 'zustand';
import { Node, Edge, applyNodeChanges, applyEdgeChanges, NodeChange, EdgeChange } from '@xyflow/react';
import { WorkflowNodeData, ProtocolEdgeData, ExecutionEvent } from '../types/workflow';

const INITIAL_NODES: Node<WorkflowNodeData>[] = [
  {
    id: 'user',
    type: 'user',
    position: { x: 480, y: 30 },
    data: { id: 'user', label: 'Operator Inquiry', kind: 'user', status: 'idle', description: 'User entrypoint' },
  },
  {
    id: 'coordinator',
    type: 'coordinator',
    position: { x: 460, y: 160 },
    data: {
      id: 'coordinator',
      label: 'Coordinator',
      kind: 'coordinator',
      status: 'idle',
      description: 'smolagents orchestrator',
      metadata: { model: 'gpt-oss:120b-cloud' },
    },
  },
  {
    id: 'output',
    type: 'output',
    position: { x: 880, y: 160 },
    data: { id: 'output', label: 'Synthesized Resolution', kind: 'output', status: 'idle' },
  },
  {
    id: 'analyst-agent',
    type: 'agent',
    position: { x: 30, y: 340 },
    data: {
      id: 'analyst-agent',
      label: 'Analyst Agent',
      kind: 'agent',
      status: 'idle',
      capabilities: ['system_telemetry', 'incident_triage', 'root_cause_analysis'],
      metadata: { port: 8101, protocol: 'a2a' },
    },
  },
  {
    id: 'knowledge-agent',
    type: 'agent',
    position: { x: 260, y: 340 },
    data: {
      id: 'knowledge-agent',
      label: 'Knowledge Agent',
      kind: 'agent',
      status: 'idle',
      capabilities: ['knowledge_search', 'sop_policy_retrieval'],
      metadata: { port: 8102, protocol: 'a2a' },
    },
  },
  {
    id: 'executor-agent',
    type: 'agent',
    position: { x: 490, y: 340 },
    data: {
      id: 'executor-agent',
      label: 'Executor Agent',
      kind: 'agent',
      status: 'idle',
      capabilities: ['action_execution', 'service_restart', 'remediation'],
      metadata: { port: 8103, protocol: 'a2a' },
    },
  },
  {
    id: 'reviewer-agent',
    type: 'agent',
    position: { x: 720, y: 340 },
    data: {
      id: 'reviewer-agent',
      label: 'Reviewer Agent',
      kind: 'agent',
      status: 'idle',
      capabilities: ['compliance_audit', 'security_review', 'risk_assessment'],
      metadata: { port: 8104, protocol: 'a2a' },
    },
  },
  {
    id: 'custom-agent',
    type: 'agent',
    position: { x: 950, y: 340 },
    data: {
      id: 'custom-agent',
      label: 'Custom Agent',
      kind: 'agent',
      status: 'idle',
      capabilities: ['custom_action', 'blueprint_template'],
      metadata: { port: 8105, protocol: 'a2a' },
    },
  },
  {
    id: 'swarm-mcp',
    type: 'mcp',
    position: { x: 475, y: 530 },
    data: {
      id: 'swarm-mcp',
      label: 'AgentSwarm MCP Server',
      kind: 'mcp',
      status: 'idle',
      tools: [
        'get_system_metrics',
        'analyze_system_telemetry',
        'search_knowledge_base',
        'get_knowledge_document',
        'execute_swarm_action',
        'audit_compliance',
        'get_swarm_health',
      ],
      metadata: { port: 8000, protocol: 'mcp' },
    },
  },
  {
    id: 'data-knowledge',
    type: 'data',
    position: { x: 200, y: 815 },
    data: {
      id: 'data-knowledge',
      label: 'Swarm Knowledge Base',
      kind: 'data',
      status: 'idle',
      description: 'data/knowledge/*.md',
    },
  },
  {
    id: 'data-telemetry',
    type: 'data',
    position: { x: 500, y: 815 },
    data: {
      id: 'data-telemetry',
      label: 'System Telemetry DB',
      kind: 'data',
      status: 'idle',
      description: 'data/telemetry/*.json',
    },
  },
  {
    id: 'data-tasks',
    type: 'data',
    position: { x: 800, y: 815 },
    data: {
      id: 'data-tasks',
      label: 'Swarm Task Catalog',
      kind: 'data',
      status: 'idle',
      description: 'data/tasks/*.json',
    },
  },
];

const INITIAL_EDGES: Edge<ProtocolEdgeData>[] = [
  { id: 'e-user-coord', source: 'user', sourceHandle: 'bottom', target: 'coordinator', targetHandle: 'top', type: 'protocol', data: { protocol: 'user', label: 'QUERY', status: 'idle' } },
  { id: 'e-coord-output', source: 'coordinator', sourceHandle: 'right', target: 'output', targetHandle: 'left', type: 'protocol', data: { protocol: 'application', label: 'SYNTHESIS', status: 'idle' } },
  { id: 'e-coord-analyst', source: 'coordinator', sourceHandle: 'bottom', target: 'analyst-agent', targetHandle: 'top', type: 'protocol', data: { protocol: 'a2a', label: 'A2A', status: 'idle' } },
  { id: 'e-coord-knowledge', source: 'coordinator', sourceHandle: 'bottom', target: 'knowledge-agent', targetHandle: 'top', type: 'protocol', data: { protocol: 'a2a', label: 'A2A', status: 'idle' } },
  { id: 'e-coord-executor', source: 'coordinator', sourceHandle: 'bottom', target: 'executor-agent', targetHandle: 'top', type: 'protocol', data: { protocol: 'a2a', label: 'A2A', status: 'idle' } },
  { id: 'e-coord-reviewer', source: 'coordinator', sourceHandle: 'bottom', target: 'reviewer-agent', targetHandle: 'top', type: 'protocol', data: { protocol: 'a2a', label: 'A2A', status: 'idle' } },
  { id: 'e-coord-custom', source: 'coordinator', sourceHandle: 'bottom', target: 'custom-agent', targetHandle: 'top', type: 'protocol', data: { protocol: 'a2a', label: 'A2A', status: 'idle' } },
  { id: 'e-analyst-mcp', source: 'analyst-agent', sourceHandle: 'bottom', target: 'swarm-mcp', targetHandle: 'top', type: 'protocol', data: { protocol: 'mcp', label: 'MCP', status: 'idle' } },
  { id: 'e-knowledge-mcp', source: 'knowledge-agent', sourceHandle: 'bottom', target: 'swarm-mcp', targetHandle: 'top', type: 'protocol', data: { protocol: 'mcp', label: 'MCP', status: 'idle' } },
  { id: 'e-executor-mcp', source: 'executor-agent', sourceHandle: 'bottom', target: 'swarm-mcp', targetHandle: 'top', type: 'protocol', data: { protocol: 'mcp', label: 'MCP', status: 'idle' } },
  { id: 'e-reviewer-mcp', source: 'reviewer-agent', sourceHandle: 'bottom', target: 'swarm-mcp', targetHandle: 'top', type: 'protocol', data: { protocol: 'mcp', label: 'MCP', status: 'idle' } },
  { id: 'e-custom-mcp', source: 'custom-agent', sourceHandle: 'bottom', target: 'swarm-mcp', targetHandle: 'top', type: 'protocol', data: { protocol: 'mcp', label: 'MCP', status: 'idle' } },
  { id: 'e-mcp-knowledgedata', source: 'swarm-mcp', sourceHandle: 'bottom', target: 'data-knowledge', targetHandle: 'top', type: 'protocol', data: { protocol: 'repository', label: 'Markdown', status: 'idle' } },
  { id: 'e-mcp-telemetrydata', source: 'swarm-mcp', sourceHandle: 'bottom', target: 'data-telemetry', targetHandle: 'top', type: 'protocol', data: { protocol: 'repository', label: 'JSON DB', status: 'idle' } },
  { id: 'e-mcp-taskdata', source: 'swarm-mcp', sourceHandle: 'bottom', target: 'data-tasks', targetHandle: 'top', type: 'protocol', data: { protocol: 'repository', label: 'JSON DB', status: 'idle' } },
];

interface WorkflowState {
  nodes: Node<WorkflowNodeData>[];
  edges: Edge<ProtocolEdgeData>[];
  selectedNode: Node<WorkflowNodeData> | null;
  activeRightTab: 'resolution' | 'inspector';
  onNodesChange: (changes: NodeChange[]) => void;
  onEdgesChange: (changes: EdgeChange[]) => void;
  setSelectedNode: (node: Node<WorkflowNodeData> | null) => void;
  selectNodeById: (id: string) => void;
  setActiveRightTab: (tab: 'resolution' | 'inspector') => void;
  resetExecutionState: () => void;
  applyExecutionEvent: (event: ExecutionEvent) => void;
}

export const useWorkflowStore = create<WorkflowState>((set, get) => ({
  nodes: INITIAL_NODES,
  edges: INITIAL_EDGES,
  selectedNode: null,
  activeRightTab: 'resolution',

  onNodesChange: (changes: NodeChange[]) => {
    set({
      nodes: applyNodeChanges(changes, get().nodes) as Node<WorkflowNodeData>[],
    });
  },

  onEdgesChange: (changes: EdgeChange[]) => {
    set({
      edges: applyEdgeChanges(changes, get().edges) as Edge<ProtocolEdgeData>[],
    });
  },

  setSelectedNode: (node) => set({ selectedNode: node }),

  selectNodeById: (id: string) => {
    const node = get().nodes.find((n) => n.id === id);
    if (node) {
      set({ selectedNode: node, activeRightTab: 'inspector' });
    }
  },

  setActiveRightTab: (tab) => set({ activeRightTab: tab }),

  resetExecutionState: () => {
    set((state) => ({
      nodes: state.nodes.map((n) => ({
        ...n,
        data: {
          ...n.data,
          status: 'idle',
          durationMs: undefined,
          lastInput: undefined,
          lastOutput: undefined,
          error: undefined,
        },
      })),
      edges: state.edges.map((e) => ({
        ...e,
        data: {
          ...e.data!,
          status: 'idle',
          durationMs: undefined,
        },
      })),
    }));
  },

  applyExecutionEvent: (event: ExecutionEvent) => {
    set((state) => {
      let updatedNodes = [...state.nodes];
      let updatedEdges = [...state.edges];

      // 1. Update Component Node State
      if (event.component_id) {
        updatedNodes = updatedNodes.map((n) => {
          if (n.id === event.component_id) {
            const nextStatus = event.status || (event.event === 'component_started' ? 'running' : 'success');
            return {
              ...n,
              data: {
                ...n.data,
                status: nextStatus,
                durationMs: event.duration_ms ?? n.data.durationMs,
                lastInput: event.event === 'component_started' ? event.data : n.data.lastInput,
                lastOutput: event.event === 'component_completed' ? event.data : n.data.lastOutput,
                error: event.error ?? n.data.error,
              },
            };
          }
          return n;
        });
      }

      // 2. Update Protocol Edge State
      if (event.source && event.target) {
        updatedEdges = updatedEdges.map((e) => {
          if (e.source === event.source && e.target === event.target) {
            const isCallStarted = event.event === 'protocol_call_started';
            return {
              ...e,
              data: {
                ...e.data!,
                status: isCallStarted ? 'running' : 'success',
                durationMs: event.duration_ms ?? e.data?.durationMs,
              },
            };
          }
          return e;
        });
      }

      // Update selectedNode if it was modified
      const currentSelected = state.selectedNode;
      const updatedSelected = currentSelected
        ? updatedNodes.find((n) => n.id === currentSelected.id) || null
        : null;

      return {
        nodes: updatedNodes,
        edges: updatedEdges,
        selectedNode: updatedSelected,
      };
    });
  },
}));
