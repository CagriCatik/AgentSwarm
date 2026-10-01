import React, { useState, useEffect, useRef } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import {
  Info,
  Code,
  CheckCircle,
  Clock,
  Copy,
  Check,
  Maximize2,
  Minimize2,
  Sparkles,
  Bot,
  Cpu,
  LineChart,
  BookOpen,
  Zap,
  ShieldCheck,
  Server,
} from 'lucide-react';
import { useWorkflowStore } from '../../store/workflowStore';
import { useRunStore } from '../../store/runStore';
import { PayloadViewer } from './PayloadViewer';

export const NodeInspector: React.FC = () => {
  const { selectedNode, activeRightTab, setActiveRightTab, selectNodeById } = useWorkflowStore();
  const { finalAnswer } = useRunStore();
  const [copied, setCopied] = useState(false);
  const [isExpanded, setIsExpanded] = useState(false);

  // Drag-to-resize panel width state
  const [panelWidth, setPanelWidth] = useState(() => {
    const saved = localStorage.getItem('agentswarm_inspector_width');
    return saved ? Math.max(420, parseInt(saved, 10)) : 580;
  });
  const [isDragging, setIsDragging] = useState(false);
  const prevWidthRef = useRef(panelWidth);

  // Auto-switch to resolution tab when final answer arrives
  useEffect(() => {
    if (finalAnswer) {
      setActiveRightTab('resolution');
    }
  }, [finalAnswer]);

  // Handle drag-to-resize
  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      if (!isDragging) return;
      const newWidth = window.innerWidth - e.clientX;
      const minW = 400;
      const maxW = Math.max(minW, window.innerWidth - 380);
      const clamped = Math.max(minW, Math.min(newWidth, maxW));
      setPanelWidth(clamped);
      localStorage.setItem('agentswarm_inspector_width', String(clamped));
      if (isExpanded && clamped < 800) {
        setIsExpanded(false);
      }
    };

    const handleMouseUp = () => {
      if (isDragging) {
        setIsDragging(false);
      }
    };

    if (isDragging) {
      document.addEventListener('mousemove', handleMouseMove);
      document.addEventListener('mouseup', handleMouseUp);
      document.body.style.cursor = 'col-resize';
      document.body.style.userSelect = 'none';
    } else {
      document.body.style.cursor = '';
      document.body.style.userSelect = '';
    }

    return () => {
      document.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseup', handleMouseUp);
      document.body.style.cursor = '';
      document.body.style.userSelect = '';
    };
  }, [isDragging, isExpanded]);

  const toggleMaximize = () => {
    if (isExpanded) {
      setPanelWidth(prevWidthRef.current || 580);
      setIsExpanded(false);
    } else {
      prevWidthRef.current = panelWidth;
      const maxWidth = Math.max(760, window.innerWidth - 420);
      setPanelWidth(maxWidth);
      setIsExpanded(true);
    }
  };

  const copyResolution = () => {
    if (finalAnswer) {
      navigator.clipboard.writeText(finalAnswer);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    }
  };

  const quickAgents = [
    { id: 'coordinator', label: 'Coordinator', icon: Cpu, color: 'var(--accent-blue)' },
    { id: 'analyst-agent', label: 'Analyst Specialist', icon: LineChart, color: 'var(--accent-cyan)' },
    { id: 'knowledge-agent', label: 'Knowledge Specialist', icon: BookOpen, color: 'var(--accent-emerald)' },
    { id: 'executor-agent', label: 'Executor Specialist', icon: Zap, color: 'var(--accent-amber)' },
    { id: 'reviewer-agent', label: 'Reviewer Specialist', icon: ShieldCheck, color: 'var(--accent-purple, #8b5cf6)' },
    { id: 'custom-agent', label: 'Custom Specialist', icon: Sparkles, color: 'var(--accent-rose)' },
    { id: 'swarm-mcp', label: 'Swarm MCP Server', icon: Server, color: 'var(--text-muted)' },
  ];

  return (
    <div
      className="inspector-panel"
      style={{
        width: panelWidth,
        transition: isDragging ? 'none' : 'width 0.15s ease',
      }}
    >
      {/* Draggable Splitter Handle on Left Border */}
      <div
        onMouseDown={(e) => {
          e.preventDefault();
          setIsDragging(true);
        }}
        onDoubleClick={toggleMaximize}
        title="Drag horizontally to resize panel (Double click to maximize)"
        className={`inspector-splitter ${isDragging ? 'dragging' : ''}`}
      >
        <div className="inspector-splitter-bar" />
      </div>

      {/* Top Tab Bar & Controls */}
      <div className="inspector-tab-bar">
        <div className="inspector-tabs">
          {/* Resolution Tab */}
          <button
            onClick={() => setActiveRightTab('resolution')}
            id="tab-resolution"
            className={`inspector-tab-btn ${activeRightTab === 'resolution' ? 'active-resolution' : ''}`}
          >
            <Sparkles size={13} color={activeRightTab === 'resolution' ? 'var(--accent-emerald)' : 'var(--text-muted)'} />
            <span>Operational Resolution</span>
            {finalAnswer && (
              <span
                style={{
                  width: 6,
                  height: 6,
                  borderRadius: '50%',
                  backgroundColor: 'var(--accent-emerald)',
                }}
              />
            )}
          </button>

          {/* Component Inspector Tab */}
          <button
            onClick={() => setActiveRightTab('inspector')}
            id="tab-inspector"
            className={`inspector-tab-btn ${activeRightTab === 'inspector' ? 'active-inspector' : ''}`}
          >
            <Info size={13} color={activeRightTab === 'inspector' ? 'var(--accent-blue)' : 'var(--text-muted)'} />
            <span>Component Inspector</span>
            {selectedNode && (
              <span
                style={{
                  fontSize: 9,
                  padding: '1px 5px',
                  borderRadius: 3,
                  background: 'var(--bg-subtle)',
                  color: 'var(--text-secondary)',
                  fontFamily: 'JetBrains Mono, monospace',
                  border: '1px solid var(--border-hover)',
                }}
              >
                {selectedNode.data.label}
              </span>
            )}
          </button>
        </div>

        {/* Action Controls & Resize indicator */}
        <div className="inspector-actions-group">
          <span className="inspector-width-indicator">
            {panelWidth}px
          </span>

          {activeRightTab === 'resolution' && finalAnswer && (
            <button
              onClick={copyResolution}
              id="copy-resolution-button"
              title="Copy Resolution Markdown"
              className="btn-inspector-action"
            >
              {copied ? <Check size={11} color="var(--accent-emerald)" /> : <Copy size={11} />}
              <span>{copied ? 'Copied' : 'Copy'}</span>
            </button>
          )}

          <button
            onClick={toggleMaximize}
            id="toggle-maximize-button"
            title={isExpanded ? 'Restore Width' : 'Maximize Width'}
            className="btn-inspector-action"
          >
            {isExpanded ? <Minimize2 size={12} /> : <Maximize2 size={12} />}
          </button>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="inspector-body">
        {activeRightTab === 'resolution' ? (
          /* ============================================================ */
          /* RESOLUTION VIEW                                             */
          /* ============================================================ */
          <div className="resolution-container">
            {finalAnswer ? (
              <div className="resolution-wrapper">
                {/* Resolution Header Banner */}
                <div className="resolution-header-card">
                  <div className="resolution-header-left">
                    <div className="resolution-icon-box">
                      <Sparkles size={14} />
                    </div>
                    <div>
                      <div className="resolution-title">
                        Synthesized Operational Resolution
                      </div>
                      <div className="resolution-subtitle">
                        Grounded via 4 Specialist Agents & FastMCP Database
                      </div>
                    </div>
                  </div>
                  <span className="resolution-resolved-chip">
                    RESOLVED
                  </span>
                </div>

                {/* Formatted Markdown Resolution */}
                <div className="markdown-body resolution-markdown-panel">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {finalAnswer}
                  </ReactMarkdown>
                </div>
              </div>
            ) : (
              <div className="inspector-empty-state">
                <div className="inspector-empty-icon-circle">
                  <Clock size={22} strokeWidth={1.5} color="var(--text-muted)" />
                </div>
                <div>
                  <div className="inspector-empty-title">
                    Awaiting Pipeline Resolution
                  </div>
                  <div className="inspector-empty-text">
                    Select an incident scenario from the left operations desk and click <b>Execute Pipeline</b> to start autonomous triage.
                  </div>
                </div>
              </div>
            )}
          </div>
        ) : (
          /* ============================================================ */
          /* COMPONENT INSPECTOR VIEW                                    */
          /* ============================================================ */
          <div>
            {!selectedNode ? (
              <div className="inspector-empty-state" style={{ padding: '36px 18px' }}>
                <Bot size={32} strokeWidth={1.5} color="var(--text-muted)" />
                <div>
                  <div className="inspector-empty-title">
                    No Component Selected
                  </div>
                  <div className="inspector-empty-text" style={{ marginBottom: 14 }}>
                    Click any node in the canvas or choose an agent below to inspect live payloads and telemetry:
                  </div>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 6, width: '100%', maxWidth: 420 }}>
                  {quickAgents.map((item) => {
                    const Icon = item.icon;
                    return (
                      <button
                        key={item.id}
                        id={`inspector-select-${item.id}`}
                        onClick={() => selectNodeById(item.id)}
                        className="btn-inspector-action"
                        style={{ padding: '8px 10px', fontWeight: 600 }}
                      >
                        <Icon size={13} color={item.color} />
                        <span>{item.label}</span>
                      </button>
                    );
                  })}
                </div>
              </div>
            ) : (
              /* Selected Component Details */
              <div className="component-details-wrapper">
                {/* Header card */}
                <div className="component-summary-card">
                  <div>
                    <div style={{ fontSize: 14, fontWeight: 700, color: 'var(--text-primary)' }}>
                      {selectedNode.data.label}
                    </div>
                    <div style={{ fontSize: 10, color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase' }}>
                      {selectedNode.data.kind} COMPONENT
                    </div>
                  </div>
                  <div
                    className={`wf-node-status-chip ${
                      selectedNode.data.status === 'success'
                        ? 'status-success'
                        : selectedNode.data.status === 'running'
                        ? 'status-running'
                        : 'status-idle'
                    }`}
                  >
                    {selectedNode.data.status}
                  </div>
                </div>

                {/* Specs overview */}
                <div className="component-specs-table">
                  <div className="component-spec-row">
                    <span style={{ color: 'var(--text-muted)' }}>Protocol Binding</span>
                    <span style={{ color: 'var(--text-primary)', fontWeight: 500 }}>
                      {selectedNode.data.kind === 'agent'
                        ? 'Google A2A v1.0 (JSON-RPC)'
                        : selectedNode.data.kind === 'mcp'
                        ? 'Model Context Protocol (FastMCP)'
                        : selectedNode.data.kind === 'coordinator'
                        ? 'smolagents Multi-Agent Orchestrator'
                        : 'Internal Persistent Store'}
                    </span>
                  </div>

                  {selectedNode.data.metadata?.port && (
                    <div className="component-spec-row">
                      <span style={{ color: 'var(--text-muted)' }}>Dedicated Port</span>
                      <span style={{ color: 'var(--accent-blue)', fontFamily: 'JetBrains Mono, monospace', fontWeight: 600 }}>
                        :{selectedNode.data.metadata.port}
                      </span>
                    </div>
                  )}

                  {selectedNode.data.durationMs !== undefined && (
                    <div className="component-spec-row">
                      <span style={{ color: 'var(--text-muted)' }}>Execution Latency</span>
                      <span style={{ color: 'var(--accent-emerald)', fontFamily: 'JetBrains Mono, monospace', fontWeight: 600 }}>
                        {selectedNode.data.durationMs} ms
                      </span>
                    </div>
                  )}
                </div>

                {/* Capabilities / Tools */}
                {selectedNode.data.capabilities && (
                  <div>
                    <div className="component-section-title">
                      Specialist Capabilities
                    </div>
                    <div className="capabilities-list">
                      {selectedNode.data.capabilities.map((cap) => (
                        <span key={cap} className="capability-chip">
                          {cap}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {selectedNode.data.tools && (
                  <div>
                    <div className="component-section-title">
                      FastMCP Tool Registry ({selectedNode.data.tools.length} Tools)
                    </div>
                    <div className="tool-grid">
                      {selectedNode.data.tools.map((t) => (
                        <div key={t} className="tool-grid-item">
                          <CheckCircle size={11} color="var(--accent-emerald)" />
                          <span>{t}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Live Realtime Output Payload */}
                {selectedNode.data.lastOutput && (
                  <PayloadViewer
                    payload={selectedNode.data.lastOutput}
                    nodeKind={selectedNode.data.kind}
                    nodeId={selectedNode.data.id}
                    nodeLabel={selectedNode.data.label}
                  />
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};
