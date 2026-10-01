import React, { useState } from 'react';
import {
  Play,
  RotateCcw,
  AlertTriangle,
  LineChart,
  Clock,
  Sliders,
  Cpu,
  BookOpen,
  Zap,
  ShieldCheck,
  Sparkles,
  Server,
  Bot,
  Activity,
} from 'lucide-react';
import { useRunStore } from '../../store/runStore';
import { useWorkflowStore } from '../../store/workflowStore';

export const RunPanel: React.FC = () => {
  const { startRun, resetRun, isStreaming, status, error } = useRunStore();
  const { nodes, selectedNode, selectNodeById, setActiveRightTab } = useWorkflowStore();
  const [inputVal, setInputVal] = useState('Investigate auth-service latency spike, retrieve incident response playbook, and execute remediation.');
  const [selectedScenarioIndex, setSelectedScenarioIndex] = useState(0);

  const scenarios = [
    {
      id: 'INCIDENT-TRIAGE',
      title: 'Service Incident & Outage Triage',
      desc: 'auth-service: 420ms latency excursion and error rate surge',
      text: 'Investigate auth-service latency spike and error rates, retrieve incident response playbook, execute remediation if needed, and audit security compliance.',
      badge: 'Incident Triage',
      badgeColor: 'var(--accent-cyan)',
    },
    {
      id: 'COMPLIANCE-AUDIT',
      title: 'Data Governance & Compliance Audit',
      desc: 'data-pipeline: RBAC authorization and PII masking check',
      text: 'Audit data-pipeline service for PII masking policies, RBAC access logs, and generate a compliance risk assessment report.',
      badge: 'Security Audit',
      badgeColor: 'var(--accent-purple, #8b5cf6)',
    },
    {
      id: 'TELEMETRY-ANOMALY',
      title: 'Cluster Telemetry & Anomaly Analysis',
      desc: 'payment-gateway: Elevated error rate 3.4% and throughput spike',
      text: 'Analyze system telemetry metrics for payment-gateway, check anomaly thresholds against service SLOs, and recommend operational adjustments.',
      badge: 'Telemetry',
      badgeColor: 'var(--accent-amber)',
    },
    {
      id: 'ROLLOUT-VERIFICATION',
      title: 'Deployment Verification & Remediation',
      desc: 'notification-service: Canary release health check & rollback verification',
      text: 'Check deployment verification guide for notification-service, evaluate canary metrics, and determine if an automated rollback action is required.',
      badge: 'Deployment',
      badgeColor: 'var(--accent-emerald)',
    },
    {
      id: 'CUSTOM-DIRECTIVE',
      title: 'Universal Swarm Directive',
      desc: 'Custom operator directive dispatched across the agent swarm',
      text: 'Summarize active system health across all monitored services and identify any compliance or performance risks.',
      badge: 'Universal',
      badgeColor: 'var(--accent-blue)',
    },
  ];

  const agentRoster = [
    {
      id: 'coordinator',
      name: 'Coordinator Orchestrator',
      role: 'smolagents + Ollama',
      port: '8000',
      protocol: 'A2A',
      icon: Cpu,
      color: 'var(--accent-blue)',
    },
    {
      id: 'analyst-agent',
      name: 'Analyst Specialist',
      role: 'Telemetry & Anomaly Diagnosis',
      port: '8101',
      protocol: 'A2A',
      icon: LineChart,
      color: 'var(--accent-cyan)',
    },
    {
      id: 'knowledge-agent',
      name: 'Knowledge Specialist',
      role: 'Knowledge Base & Policy Retrieval',
      port: '8102',
      protocol: 'A2A',
      icon: BookOpen,
      color: 'var(--accent-emerald)',
    },
    {
      id: 'executor-agent',
      name: 'Executor Specialist',
      role: 'Action Execution & Remediation',
      port: '8103',
      protocol: 'A2A',
      icon: Zap,
      color: 'var(--accent-amber)',
    },
    {
      id: 'reviewer-agent',
      name: 'Reviewer Specialist',
      role: 'Compliance & Security Audit',
      port: '8104',
      protocol: 'A2A',
      icon: ShieldCheck,
      color: 'var(--accent-purple, #8b5cf6)',
    },
    {
      id: 'custom-agent',
      name: 'Custom Specialist',
      role: 'Blueprint Extension Template',
      port: '8105',
      protocol: 'A2A',
      icon: Sparkles,
      color: 'var(--accent-rose)',
    },
    {
      id: 'swarm-mcp',
      name: 'AgentSwarm MCP Server',
      role: '7 Operational FastMCP Tools',
      port: '8000',
      protocol: 'FastMCP',
      icon: Server,
      color: 'var(--text-muted)',
    },
  ];

  const handleRun = () => {
    if (inputVal.trim()) {
      setActiveRightTab('resolution');
      startRun(inputVal);
    }
  };

  return (
    <div className="run-panel">
      {/* Header bar */}
      <div className="run-panel-header">
        <div className="run-panel-title">
          <Sliders size={13} color="var(--text-secondary)" />
          <span>OPERATIONS DESK</span>
        </div>
        <div
          className={`run-panel-status-pill ${
            status === 'running'
              ? 'status-running'
              : status === 'success'
              ? 'status-success'
              : 'status-idle'
          }`}
        >
          {status === 'running' && (
            <div className="status-dot-active" style={{ width: 5, height: 5, borderRadius: '50%', background: 'var(--accent-blue)' }} />
          )}
          {status}
        </div>
      </div>

      <div className="run-panel-content">
        {/* Incident Scenarios Section */}
        <div>
          <div className="section-label-row">
            <span>Verified Incident Scenarios</span>
            <span style={{ fontSize: 9, color: 'var(--text-muted)' }}>5 Presets</span>
          </div>

          <div className="scenario-list">
            {scenarios.map((sc, i) => {
              const isSelected = selectedScenarioIndex === i;
              const scId = `scenario-${sc.id.toLowerCase().replace(/[^a-z0-9]/g, '')}`;
              return (
                <div
                  key={i}
                  id={scId}
                  onClick={() => {
                    setSelectedScenarioIndex(i);
                    setInputVal(sc.text);
                    if (!isStreaming) {
                      setActiveRightTab('resolution');
                      startRun(sc.text);
                    }
                  }}
                  className={`scenario-card ${isSelected ? 'active' : ''} ${isStreaming ? 'disabled' : ''}`}
                  style={{
                    borderLeft: isSelected ? `3px solid ${sc.badgeColor}` : undefined,
                  }}
                >
                  <div className="scenario-top-row">
                    <div className="scenario-id-title">
                      <span className="scenario-id">{sc.id}</span>
                      <span className="scenario-title">{sc.title}</span>
                    </div>
                    <span className="scenario-badge" style={{ color: sc.badgeColor }}>
                      {sc.badge}
                    </span>
                  </div>
                  <div className="scenario-desc">
                    {sc.desc}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Operational Query Directive Input */}
        <div>
          <div className="section-label-row">
            <span>Operational Directive</span>
          </div>

          <textarea
            value={inputVal}
            onChange={(e) => setInputVal(e.target.value)}
            disabled={isStreaming}
            rows={3}
            className="directive-textarea"
          />

          <div className="directive-button-row">
            <button
              onClick={handleRun}
              disabled={isStreaming || !inputVal.trim()}
              id="run-button"
              className="btn-execute"
            >
              <Play size={12} fill="currentColor" />
              <span>{isStreaming ? 'Executing Triage...' : 'Execute Pipeline'}</span>
            </button>

            <button
              onClick={resetRun}
              disabled={isStreaming}
              id="reset-button"
              title="Reset Run"
              className="btn-icon-secondary"
            >
              <RotateCcw size={12} />
            </button>
          </div>
        </div>

        {/* Clickable Agent Swarm Directory */}
        <div style={{ marginTop: 2 }}>
          <div className="section-label-row">
            <div style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
              <Bot size={12} color="var(--text-muted)" />
              <span>Agent Swarm Topology</span>
            </div>
            <span style={{ fontSize: 9, color: 'var(--text-muted)' }}>Click to inspect</span>
          </div>

          <div className="agent-directory-list">
            {agentRoster.map((agent) => {
              const liveNode = nodes.find((n) => n.id === agent.id);
              const nodeStatus = liveNode?.data.status || 'idle';
              const duration = liveNode?.data.durationMs;
              const isSelected = selectedNode?.id === agent.id;
              const Icon = agent.icon;

              return (
                <div
                  key={agent.id}
                  id={`agent-card-${agent.id}`}
                  onClick={() => selectNodeById(agent.id)}
                  className={`agent-dir-card ${isSelected ? 'selected' : ''}`}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, overflow: 'hidden' }}>
                    <div className="agent-dir-icon-box" style={{ color: agent.color }}>
                      <Icon size={13} />
                    </div>
                    <div className="agent-dir-info">
                      <span className="agent-dir-name" style={{ color: isSelected ? 'var(--accent-blue)' : 'var(--text-primary)' }}>
                        {agent.name}
                      </span>
                      <span className="agent-dir-role">{agent.role}</span>
                    </div>
                  </div>

                  <div className="agent-dir-metrics">
                    <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                      <span style={{ fontSize: 8, fontFamily: 'JetBrains Mono, monospace', color: 'var(--text-muted)' }}>
                        :{agent.port}
                      </span>
                      <span
                        className={`wf-node-status-chip ${
                          nodeStatus === 'running'
                            ? 'status-running'
                            : nodeStatus === 'success'
                            ? 'status-success'
                            : 'status-idle'
                        }`}
                        style={{ fontSize: 8, padding: '1px 4px' }}
                      >
                        {nodeStatus}
                      </span>
                    </div>
                    {duration !== undefined && (
                      <span style={{ fontSize: 8, color: 'var(--accent-blue)', fontFamily: 'JetBrains Mono, monospace' }}>
                        {duration}ms
                      </span>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Global Error Banner */}
        {error && (
          <div
            style={{
              padding: 9,
              borderRadius: 6,
              background: 'var(--accent-rose-subtle)',
              border: '1px solid rgba(225, 29, 72, 0.25)',
              color: '#fda4af',
              fontSize: 11,
            }}
          >
            {error}
          </div>
        )}
      </div>
    </div>
  );
};
