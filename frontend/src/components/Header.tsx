import React, { useEffect, useState } from 'react';
import { Layers, Activity, Cpu } from 'lucide-react';
import { useRunStore } from '../store/runStore';
import { SystemHealth } from '../types/workflow';

export const Header: React.FC = () => {
  const { traceId, activeModel, setActiveModel } = useRunStore();
  const [health, setHealth] = useState<SystemHealth | null>(null);

  useEffect(() => {
    fetch('/api/health')
      .then((res) => res.json())
      .then((data) => setHealth(data))
      .catch(() => {});
  }, []);

  return (
    <header className="cockpit-header">
      {/* Brand & Platform Identity */}
      <div className="header-brand-group">
        <div className="header-logo-box">
          <Layers size={17} strokeWidth={2.2} />
        </div>
        <div>
          <div className="header-title-row">
            <span className="header-brand-title">AgentSwarm</span>
            {/* <span className="header-badge">SWARM CONTROL</span> */}
          </div>
          <div className="header-brand-subtitle">
            Production-Grade Multi-Agent Swarm Orchestration
          </div>
        </div>
      </div>

      {/* Right Controls: Model Selector & Infrastructure Nodes */}
      <div className="header-controls-group">
        {/* Model Selector */}
        <div className="header-model-pill">
          <Cpu size={13} color="var(--text-secondary)" />
          <span style={{ color: 'var(--text-muted)' }}>Inference:</span>
          <select
            value={activeModel}
            onChange={(e) => setActiveModel(e.target.value)}
            className="header-model-select"
          >
            <option value="gpt-oss:120b-cloud" style={{ background: '#0e121a', color: '#f8fafc' }}>
              gpt-oss:120b-cloud (Cloud)
            </option>
            <option value="gpt-oss:20b-cloud" style={{ background: '#0e121a', color: '#f8fafc' }}>
              gpt-oss:20b-cloud (Fast)
            </option>
            <option value="qwen3.5:9b" style={{ background: '#0e121a', color: '#f8fafc' }}>
              qwen3.5:9b (Local)
            </option>
          </select>
        </div>

        {/* Infrastructure Status Badges */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
          <div className="header-status-badge">
            <div style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--accent-emerald)' }} />
            <span>FastMCP :8000</span>
          </div>

          <div className="header-status-badge">
            <div style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--accent-blue)' }} />
            <span>Google A2A :8101-:8105</span>
          </div>

          {traceId && (
            <div className="header-trace-badge">
              <Activity size={12} color="var(--accent-blue)" />
              <span>trace={traceId}</span>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
