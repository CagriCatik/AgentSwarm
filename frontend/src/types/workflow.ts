export type RuntimeStatus = "idle" | "queued" | "running" | "success" | "error" | "skipped";

export type ComponentKind = "user" | "coordinator" | "agent" | "mcp" | "tool" | "data" | "output";

export type Protocol = "a2a" | "mcp" | "application" | "repository" | "user";

export interface WorkflowNodeData {
  id: string;
  label: string;
  kind: ComponentKind;
  status: RuntimeStatus;
  description?: string;
  capabilities?: string[];
  tools?: string[];
  durationMs?: number;
  lastInput?: any;
  lastOutput?: any;
  error?: string;
  metadata?: Record<string, any>;
  [key: string]: unknown;
}

export interface ProtocolEdgeData {
  protocol: Protocol;
  label?: string;
  status: RuntimeStatus;
  durationMs?: number;
  traceId?: string;
  [key: string]: unknown;
}

export interface ExecutionEvent {
  trace_id: string;
  run_id: string;
  sequence: number;
  event: string;
  timestamp: string;
  component_id?: string;
  source?: string;
  target?: string;
  protocol?: Protocol;
  operation?: string;
  duration_ms?: number;
  status?: RuntimeStatus;
  data?: any;
  error?: string;
}

export interface SystemHealth {
  status: string;
  system?: string;
  active_model: string;
  services: {
    mcp: string;
    analyst_a2a?: string;
    knowledge_a2a?: string;
    executor_a2a?: string;
    reviewer_a2a?: string;
    custom_a2a?: string;
    [key: string]: string | undefined;
  };
}
