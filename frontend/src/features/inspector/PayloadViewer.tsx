import React, { useState, useMemo } from 'react';
import {
  Code,
  Copy,
  Check,
  Layers,
  LineChart,
  BookOpen,
  Zap,
  ShieldCheck,
  Sparkles,
  FileText,
  CheckCircle,
  AlertTriangle,
  Clock,
  Activity,
  ExternalLink,
  Hash,
  Shield,
  CheckSquare,
  Server,
} from 'lucide-react';

interface PayloadViewerProps {
  payload: any;
  nodeKind?: string;
  nodeId?: string;
  nodeLabel?: string;
}

export const PayloadViewer: React.FC<PayloadViewerProps> = ({
  payload,
  nodeId,
}) => {
  const [viewMode, setViewMode] = useState<'overview' | 'json'>('overview');
  const [copied, setCopied] = useState(false);

  // Safely parse JSON if passed as string
  const data = useMemo(() => {
    if (payload === null || payload === undefined) return null;
    if (typeof payload === 'string') {
      try {
        return JSON.parse(payload);
      } catch {
        return payload;
      }
    }
    return payload;
  }, [payload]);

  const copyJson = () => {
    const textToCopy = typeof payload === 'string' ? payload : JSON.stringify(payload, null, 2);
    navigator.clipboard.writeText(textToCopy);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  if (!data) return null;

  // Determine domain payload category for AgentSwarm
  const isAnalyst = Boolean(
    data &&
    typeof data === 'object' &&
    ('anomaly_detected' in data || 'key_metrics' in data || (nodeId?.includes('analyst') && 'service' in data))
  );

  const isKnowledge = Boolean(
    data &&
    typeof data === 'object' &&
    ('matched_documents' in data || 'extracted_rules' in data || 'document_id' in data || nodeId?.includes('knowledge'))
  );

  const isExecutor = Boolean(
    data &&
    typeof data === 'object' &&
    ('action_type' in data || 'action_id' in data || (nodeId?.includes('executor') && 'target_service' in data))
  );

  const isReviewer = Boolean(
    data &&
    typeof data === 'object' &&
    ('risk_level' in data || 'audit_id' in data || 'compliant' in data || nodeId?.includes('reviewer'))
  );

  const isTelemetry = Boolean(
    data &&
    typeof data === 'object' &&
    ('metrics' in data || 'anomalies' in data || nodeId?.includes('telemetry'))
  );

  const isCustom = Boolean(
    data &&
    typeof data === 'object' &&
    ('agent_name' in data || nodeId?.includes('custom'))
  );

  return (
    <div className="payload-viewer-container">
      {/* Header bar with View Mode Switcher and Copy Button */}
      <div className="json-payload-header">
        <div className="payload-header-left">
          <div className="payload-segmented-control">
            <button
              onClick={() => setViewMode('overview')}
              className={`payload-segment-btn ${viewMode === 'overview' ? 'active' : ''}`}
              title="Rendered visual overview for operational analysis"
            >
              <Layers size={11} />
              <span>Overview</span>
            </button>
            <button
              onClick={() => setViewMode('json')}
              className={`payload-segment-btn ${viewMode === 'json' ? 'active' : ''}`}
              title="Raw JSON payload view"
            >
              <Code size={11} />
              <span>Raw JSON</span>
            </button>
          </div>
        </div>

        <button
          onClick={copyJson}
          className="btn-inspector-action"
          id="copy-payload-json-btn"
          title="Copy JSON Payload"
        >
          {copied ? <Check size={11} color="var(--accent-emerald)" /> : <Copy size={11} />}
          <span>{copied ? 'Copied' : 'Copy JSON'}</span>
        </button>
      </div>

      {/* Body View */}
      {viewMode === 'json' || typeof data !== 'object' ? (
        <pre className="json-payload-viewer">
          {typeof data === 'string' ? data : JSON.stringify(data, null, 2)}
        </pre>
      ) : (
        <div className="payload-overview-body">
          {isAnalyst && renderAnalystOverview(data)}
          {isKnowledge && renderKnowledgeOverview(data)}
          {isExecutor && renderExecutorOverview(data)}
          {isReviewer && renderReviewerOverview(data)}
          {isTelemetry && renderTelemetryOverview(data)}
          {isCustom && renderCustomOverview(data)}

          {/* Universal Fallback for Generic Objects */}
          {!isAnalyst && !isKnowledge && !isExecutor && !isReviewer && !isTelemetry && !isCustom && (
            renderGenericOverview(data)
          )}
        </div>
      )}
    </div>
  );
};

// ============================================================================
// 1. Analyst Specialist Analysis Renderer
// ============================================================================
function renderAnalystOverview(data: any) {
  const isAnomaly = Boolean(data.anomaly_detected);

  return (
    <div className="payload-section-group">
      <div className="payload-metric-grid">
        {data.service && (
          <div className="payload-metric-card">
            <span className="payload-metric-label">
              <Server size={10} />
              <span>Target Service</span>
            </span>
            <span className="payload-metric-value font-mono accent-blue">
              {data.service}
            </span>
          </div>
        )}

        {data.status && (
          <div className="payload-metric-card">
            <span className="payload-metric-label">Status</span>
            <span className={`payload-status-badge ${isAnomaly ? 'status-critical_alert' : 'status-success'}`}>
              {data.status}
            </span>
          </div>
        )}

        <div className="payload-metric-card">
          <span className="payload-metric-label">Anomaly Flag</span>
          <span className={`payload-status-badge ${isAnomaly ? 'status-critical_alert' : 'status-success'}`}>
            {isAnomaly ? 'ANOMALY DETECTED' : 'NOMINAL'}
          </span>
        </div>
      </div>

      {/* Key Metrics */}
      {data.key_metrics && typeof data.key_metrics === 'object' && (
        <div className="payload-list-section">
          <div className="payload-subheading">
            <Activity size={11} color="var(--accent-cyan)" />
            <span>Key Metrics</span>
          </div>
          <div className="payload-metric-grid">
            {Object.entries(data.key_metrics).map(([metricKey, val]) => (
              <div key={metricKey} className="payload-metric-card">
                <span className="payload-metric-label">{metricKey}</span>
                <span className="payload-metric-value font-mono accent-cyan">
                  {typeof val === 'number' ? val.toFixed(2) : String(val)}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Root Cause Callout */}
      {data.root_cause && (
        <div className="payload-callout-card highlight-issue">
          <div className="payload-callout-title">
            <AlertTriangle size={11} color="var(--accent-rose)" />
            <span>Diagnosed Root Cause</span>
          </div>
          <div className="payload-callout-text font-mono">
            {data.root_cause}
          </div>
        </div>
      )}

      {/* Recommended Action */}
      {data.recommended_action && (
        <div className="payload-callout-card">
          <div className="payload-callout-title">
            <Zap size={11} color="var(--accent-amber)" />
            <span>Recommended Action</span>
          </div>
          <div className="payload-callout-text">
            {data.recommended_action}
          </div>
        </div>
      )}

      {/* Raw Evidence List */}
      {Array.isArray(data.raw_evidence) && data.raw_evidence.length > 0 && (
        <div className="payload-list-section">
          <div className="payload-subheading">
            <CheckCircle size={11} color="var(--accent-emerald)" />
            <span>Diagnostic Evidence ({data.raw_evidence.length})</span>
          </div>
          <div className="payload-items-list">
            {data.raw_evidence.map((item: string, idx: number) => (
              <div key={idx} className="payload-evidence-row">
                <span className="evidence-idx font-mono">{idx + 1}</span>
                <span className="evidence-content">{item}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// ============================================================================
// 2. Knowledge Specialist Recommendation Renderer
// ============================================================================
function renderKnowledgeOverview(data: any) {
  return (
    <div className="payload-section-group">
      <div className="payload-banner-card">
        <div className="payload-banner-left">
          <div className="payload-banner-icon knowledge">
            <BookOpen size={14} />
          </div>
          <div>
            <div className="payload-banner-title">
              {data.title || data.sop_reference || 'Knowledge Search Result'}
            </div>
            <div className="payload-banner-subtitle font-mono">
              QUERY: {data.query || data.document_id || 'knowledge_base'}
            </div>
          </div>
        </div>
        {data.confidence !== undefined && (
          <span className="payload-chip font-mono accent-emerald">
            {Math.round(data.confidence * 100)}% match
          </span>
        )}
      </div>

      {data.key_findings && (
        <div className="payload-callout-card">
          <div className="payload-callout-title">
            <FileText size={11} color="var(--accent-blue)" />
            <span>Key Findings</span>
          </div>
          <div className="payload-callout-text">
            {data.key_findings}
          </div>
        </div>
      )}

      {Array.isArray(data.matched_documents) && data.matched_documents.length > 0 && (
        <div className="payload-list-section">
          <div className="payload-subheading">
            <ExternalLink size={11} color="var(--accent-cyan)" />
            <span>Matched Documents ({data.matched_documents.length})</span>
          </div>
          <div className="payload-chips-wrap">
            {data.matched_documents.map((doc: string, idx: number) => (
              <span key={idx} className="payload-hub-chip">
                <BookOpen size={9} />
                <span>{doc}</span>
              </span>
            ))}
          </div>
        </div>
      )}

      {Array.isArray(data.extracted_rules) && data.extracted_rules.length > 0 && (
        <div className="payload-list-section">
          <div className="payload-subheading">
            <CheckSquare size={11} color="var(--accent-emerald)" />
            <span>Extracted Guidelines & Rules ({data.extracted_rules.length})</span>
          </div>
          <div className="payload-steps-list">
            {data.extracted_rules.map((rule: string, idx: number) => (
              <div key={idx} className="payload-step-card">
                <div className="payload-step-badge">
                  <span>RULE {idx + 1}</span>
                </div>
                <div className="payload-step-content">
                  {rule}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// ============================================================================
// 3. Executor Specialist Action Renderer
// ============================================================================
function renderExecutorOverview(data: any) {
  const isSuccess = data.status === 'executed' || data.status === 'success';

  return (
    <div className="payload-section-group">
      <div className="payload-metric-grid">
        {data.action_id && (
          <div className="payload-metric-card">
            <span className="payload-metric-label">
              <Hash size={10} />
              <span>Action ID</span>
            </span>
            <span className="payload-metric-value font-mono accent-blue">
              {data.action_id}
            </span>
          </div>
        )}

        {data.action_type && (
          <div className="payload-metric-card">
            <span className="payload-metric-label">Action Type</span>
            <span className="payload-metric-value font-mono accent-amber">
              {data.action_type}
            </span>
          </div>
        )}

        {data.status && (
          <div className="payload-metric-card">
            <span className="payload-metric-label">Execution Status</span>
            <span className={`payload-status-badge ${isSuccess ? 'status-success' : 'status-critical_alert'}`}>
              {String(data.status).toUpperCase()}
            </span>
          </div>
        )}

        {data.target_service && (
          <div className="payload-metric-card">
            <span className="payload-metric-label">
              <Server size={10} />
              <span>Target Service</span>
            </span>
            <span className="payload-metric-value">
              {data.target_service}
            </span>
          </div>
        )}
      </div>

      {data.details && (
        <div className="payload-callout-card">
          <div className="payload-callout-title">
            <Zap size={11} color="var(--accent-amber)" />
            <span>Execution Details</span>
          </div>
          <div className="payload-callout-text">
            {data.details}
          </div>
        </div>
      )}

      {data.parameters && typeof data.parameters === 'object' && (
        <div className="payload-list-section">
          <div className="payload-subheading">
            <Code size={11} color="var(--accent-cyan)" />
            <span>Action Parameters</span>
          </div>
          <pre className="json-payload-viewer" style={{ maxHeight: 150 }}>
            {JSON.stringify(data.parameters, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}

// ============================================================================
// 4. Reviewer Specialist Audit Renderer
// ============================================================================
function renderReviewerOverview(data: any) {
  const isCompliant = Boolean(data.compliant);
  const risk = String(data.risk_level || 'low').toLowerCase();

  return (
    <div className="payload-section-group">
      <div className="payload-banner-card escalation">
        <div className="payload-banner-left">
          <div className="payload-banner-icon escalation">
            <ShieldCheck size={14} />
          </div>
          <div>
            <div className="payload-banner-title font-mono">
              {data.audit_id || 'COMPLIANCE AUDIT'}
            </div>
            <div className="payload-banner-subtitle">
              Component: {data.target_component || 'System Core'}
            </div>
          </div>
        </div>
        <span className={`payload-status-badge ${isCompliant ? 'status-success' : 'status-critical_alert'}`}>
          {isCompliant ? 'COMPLIANT' : 'NON-COMPLIANT'}
        </span>
      </div>

      <div className="payload-metric-grid">
        <div className="payload-metric-card">
          <span className="payload-metric-label">Assessed Risk Level</span>
          <span className={`payload-metric-value font-mono ${risk === 'high' || risk === 'critical' ? 'accent-rose' : risk === 'medium' ? 'accent-amber' : 'accent-emerald'}`}>
            {risk.toUpperCase()}
          </span>
        </div>

        {data.timestamp && (
          <div className="payload-metric-card">
            <span className="payload-metric-label">
              <Clock size={10} />
              <span>Timestamp</span>
            </span>
            <span className="payload-metric-value font-mono">
              {data.timestamp}
            </span>
          </div>
        )}
      </div>

      {Array.isArray(data.findings) && data.findings.length > 0 && (
        <div className="payload-list-section">
          <div className="payload-subheading">
            <Shield size={11} color="var(--accent-amber)" />
            <span>Audit Findings ({data.findings.length})</span>
          </div>
          <div className="payload-items-list">
            {data.findings.map((f: string, idx: number) => (
              <div key={idx} className="payload-evidence-row">
                <span className="evidence-idx font-mono">{idx + 1}</span>
                <span className="evidence-content">{f}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {Array.isArray(data.remediation_steps) && data.remediation_steps.length > 0 && (
        <div className="payload-list-section">
          <div className="payload-subheading">
            <CheckSquare size={11} color="var(--accent-emerald)" />
            <span>Remediation Roadmap ({data.remediation_steps.length} Steps)</span>
          </div>
          <div className="payload-steps-list">
            {data.remediation_steps.map((step: string, idx: number) => (
              <div key={idx} className="payload-step-card">
                <div className="payload-step-badge">
                  <span>STEP {idx + 1}</span>
                </div>
                <div className="payload-step-content">
                  {step}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// ============================================================================
// 5. Telemetry & Metrics Renderer
// ============================================================================
function renderTelemetryOverview(data: any) {
  const anomalies = data.anomalies || [];

  return (
    <div className="payload-section-group">
      <div className="payload-metric-grid">
        <div className="payload-metric-card">
          <span className="payload-metric-label">Monitored Service</span>
          <span className="payload-metric-value font-mono accent-blue">
            {data.service || 'Cluster'}
          </span>
        </div>

        <div className="payload-metric-card">
          <span className="payload-metric-label">Anomalies Detected</span>
          <span className={`payload-metric-value font-mono ${anomalies.length > 0 ? 'accent-rose' : 'accent-emerald'}`}>
            {anomalies.length}
          </span>
        </div>
      </div>

      {anomalies.length > 0 && (
        <div className="payload-list-section">
          <div className="payload-subheading">
            <AlertTriangle size={11} color="var(--accent-rose)" />
            <span>Telemetry Anomalies</span>
          </div>
          <div className="payload-items-list">
            {anomalies.map((anom: string, idx: number) => (
              <div key={idx} className="payload-evidence-row">
                <span className="evidence-idx font-mono">{idx + 1}</span>
                <span className="evidence-content accent-rose">{anom}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// ============================================================================
// 6. Custom Blueprint Agent Renderer
// ============================================================================
function renderCustomOverview(data: any) {
  return (
    <div className="payload-section-group">
      <div className="payload-banner-card">
        <div className="payload-banner-left">
          <div className="payload-banner-icon" style={{ background: 'rgba(244, 63, 94, 0.15)', color: 'var(--accent-rose)' }}>
            <Sparkles size={14} />
          </div>
          <div>
            <div className="payload-banner-title">
              {data.agent_name || 'Custom Specialist'}
            </div>
            <div className="payload-banner-subtitle font-mono">
              INTENT: {data.intent || 'generic_task'}
            </div>
          </div>
        </div>
        <span className="payload-status-badge status-success">
          {data.processed ? 'PROCESSED' : 'PENDING'}
        </span>
      </div>

      {data.summary && (
        <div className="payload-callout-card">
          <div className="payload-callout-title">
            <FileText size={11} color="var(--accent-blue)" />
            <span>Summary</span>
          </div>
          <div className="payload-callout-text">{data.summary}</div>
        </div>
      )}
    </div>
  );
}

// ============================================================================
// 7. Universal Smart Key-Value Matrix Fallback
// ============================================================================
function renderGenericOverview(data: Record<string, any>) {
  const entries = Object.entries(data);

  return (
    <div className="payload-section-group">
      <div className="payload-kv-table">
        {entries.map(([key, val]) => {
          let renderedVal: React.ReactNode;

          if (val === null || val === undefined) {
            renderedVal = <span className="kv-val-null">null</span>;
          } else if (typeof val === 'boolean') {
            renderedVal = (
              <span className={`payload-status-badge ${val ? 'status-success' : 'status-unallocated'}`}>
                {val ? 'TRUE' : 'FALSE'}
              </span>
            );
          } else if (typeof val === 'number') {
            renderedVal = <span className="font-mono accent-blue">{val}</span>;
          } else if (Array.isArray(val)) {
            renderedVal = (
              <div className="kv-array-wrap">
                {val.map((item, i) => (
                  <span key={i} className="kv-array-chip">
                    {typeof item === 'object' ? JSON.stringify(item) : String(item)}
                  </span>
                ))}
              </div>
            );
          } else if (typeof val === 'object') {
            renderedVal = (
              <pre className="kv-nested-json font-mono">
                {JSON.stringify(val, null, 2)}
              </pre>
            );
          } else {
            renderedVal = <span>{String(val)}</span>;
          }

          return (
            <div key={key} className="payload-kv-row">
              <span className="payload-kv-key font-mono">{key}</span>
              <div className="payload-kv-value">{renderedVal}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
