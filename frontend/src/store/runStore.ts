import { create } from 'zustand';
import { ExecutionEvent, RuntimeStatus } from '../types/workflow';
import { useWorkflowStore } from './workflowStore';

interface RunState {
  currentRunId: string | null;
  traceId: string | null;
  status: RuntimeStatus;
  query: string;
  finalAnswer: string | null;
  error: string | null;
  events: ExecutionEvent[];
  isStreaming: boolean;
  activeModel: string;
  setActiveModel: (model: string) => void;
  startRun: (message: string) => Promise<void>;
  resetRun: () => void;
  handleIncomingEvent: (ev: ExecutionEvent, eventSource: EventSource) => void;
}

export const useRunStore = create<RunState>((set, get) => ({
  currentRunId: null,
  traceId: null,
  status: 'idle',
  query: '',
  finalAnswer: null,
  error: null,
  events: [],
  isStreaming: false,
  activeModel: 'gpt-oss:120b-cloud',

  setActiveModel: (model: string) => set({ activeModel: model }),

  resetRun: () => {
    useWorkflowStore.getState().resetExecutionState();
    set({
      currentRunId: null,
      traceId: null,
      status: 'idle',
      query: '',
      finalAnswer: null,
      error: null,
      events: [],
      isStreaming: false,
    });
  },

  startRun: async (message: string) => {
    if (!message.trim() || get().isStreaming) return;

    // Reset visual graph & state
    useWorkflowStore.getState().resetExecutionState();
    set({
      status: 'running',
      query: message,
      finalAnswer: null,
      error: null,
      events: [],
      isStreaming: true,
    });

    try {
      // 1. Post run creation
      const res = await fetch('/api/runs', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message, model: get().activeModel }),
      });

      if (!res.ok) {
        throw new Error(`Failed to create run: HTTP ${res.status}`);
      }

      const runData = await res.json();
      const runId = runData.run_id;
      const traceId = runData.trace_id;

      set({ currentRunId: runId, traceId });

      // 2. Open Server-Sent Events stream
      const eventSource = new EventSource(`/api/runs/${runId}/events`);

      eventSource.onmessage = (e) => {
        // SSE default message
        try {
          const ev: ExecutionEvent = JSON.parse(e.data);
          get().handleIncomingEvent(ev, eventSource);
        } catch (err) {
          // ignore keepalive comments
        }
      };

      // Listen to specific custom event names as well
      const eventNames = [
        'component_started',
        'component_completed',
        'protocol_call_started',
        'protocol_call_completed',
        'run_finished',
      ];

      eventNames.forEach((name) => {
        eventSource.addEventListener(name, (e: MessageEvent) => {
          try {
            const ev: ExecutionEvent = JSON.parse(e.data);
            get().handleIncomingEvent(ev, eventSource);
          } catch (err) {
            console.error('Error parsing SSE event:', err);
          }
        });
      });

      eventSource.onerror = () => {
        eventSource.close();
        set({ isStreaming: false });
      };
    } catch (err: any) {
      console.error('Run execution error:', err);
      set({
        status: 'error',
        error: err.message || 'Unknown error starting run',
        isStreaming: false,
      });
    }
  },

  handleIncomingEvent: (ev: ExecutionEvent, eventSource: EventSource) => {
    // Add to event timeline
    set((state) => ({ events: [...state.events, ev] }));

    // Apply to visual XYFlow graph
    useWorkflowStore.getState().applyExecutionEvent(ev);

    // If run completed
    if (ev.event === 'run_finished') {
      eventSource.close();
      const finalAnswer = ev.data?.final_answer || (ev.error ? `Error: ${ev.error}` : 'Execution completed');
      set({
        status: ev.status || (ev.error ? 'error' : 'success'),
        finalAnswer,
        error: ev.error || null,
        isStreaming: false,
      });
    }
  },
}));
