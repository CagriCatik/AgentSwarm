import React from 'react';
import { Header } from './components/Header';
import { RunPanel } from './features/runs/RunPanel';
import { WorkflowCanvas } from './features/workflow/WorkflowCanvas';
import { NodeInspector } from './features/inspector/NodeInspector';
import { LiveTraceTimeline } from './features/runs/LiveTraceTimeline';

export const App: React.FC = () => {
  return (
    <div className="cockpit-root">
      <Header />

      {/* Main 3-Column Workspace */}
      <div className="cockpit-workspace">
        <RunPanel />
        <WorkflowCanvas />
        <NodeInspector />
      </div>

      <LiveTraceTimeline />
    </div>
  );
};

export default App;
