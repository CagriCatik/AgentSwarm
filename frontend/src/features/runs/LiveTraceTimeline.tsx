import React, { useState, useEffect, useRef } from 'react';
import { Terminal, ChevronUp, ChevronDown, Clock, ArrowRight, Maximize2, Minimize2 } from 'lucide-react';
import { useRunStore } from '../../store/runStore';

export const LiveTraceTimeline: React.FC = () => {
  const { events, traceId } = useRunStore();
  const [collapsed, setCollapsed] = useState(false);
  const [isMaximized, setIsMaximized] = useState(false);
  const [isDragging, setIsDragging] = useState(false);

  // Height state with localStorage persistence
  const [drawerHeight, setDrawerHeight] = useState(() => {
    const saved = localStorage.getItem('agentswarm_trace_height');
    return saved ? Math.max(75, Math.min(700, parseInt(saved, 10))) : 160;
  });

  const prevHeightRef = useRef(drawerHeight);

  // Mouse drag handler for vertical resizing
  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      if (!isDragging) return;
      const newHeight = window.innerHeight - e.clientY;
      const minH = 75;
      const maxH = Math.max(minH, window.innerHeight - 120);
      const clamped = Math.max(minH, Math.min(newHeight, maxH));
      setDrawerHeight(clamped);
      localStorage.setItem('agentswarm_trace_height', String(clamped));
      if (isMaximized) {
        setIsMaximized(false);
      }
    };

    const handleMouseUp = () => {
      setIsDragging(false);
    };

    if (isDragging) {
      window.addEventListener('mousemove', handleMouseMove);
      window.addEventListener('mouseup', handleMouseUp);
      document.body.style.cursor = 'row-resize';
      document.body.style.userSelect = 'none';
    }

    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
      window.removeEventListener('mouseup', handleMouseUp);
      document.body.style.cursor = '';
      document.body.style.userSelect = '';
    };
  }, [isDragging, isMaximized]);

  const handleMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
    if (collapsed) setCollapsed(false);
  };

  const handleResetDefault = (e: React.MouseEvent) => {
    e.stopPropagation();
    setDrawerHeight(160);
    localStorage.setItem('agentswarm_trace_height', '160');
    setIsMaximized(false);
  };

  const toggleMaximize = (e: React.MouseEvent) => {
    e.stopPropagation();
    if (isMaximized) {
      setDrawerHeight(prevHeightRef.current || 160);
      setIsMaximized(false);
    } else {
      prevHeightRef.current = drawerHeight;
      const maxHeight = Math.max(250, window.innerHeight - 140);
      setDrawerHeight(maxHeight);
      setIsMaximized(true);
      setCollapsed(false);
    }
  };

  return (
    <div
      className={`trace-drawer ${isDragging ? 'is-dragging' : ''}`}
      style={{
        height: collapsed ? 34 : drawerHeight,
        transition: isDragging ? 'none' : 'height 0.16s cubic-bezier(0.16, 1, 0.3, 1)',
      }}
    >
      {/* Draggable Top Splitter */}
      <div
        className={`trace-resizer ${isDragging ? 'dragging' : ''}`}
        onMouseDown={handleMouseDown}
        onDoubleClick={handleResetDefault}
        title="Drag vertically to adjust trace height (Double-click to reset)"
      >
        <div className="trace-resizer-grip" />
      </div>

      {/* Drawer Header */}
      <div
        onClick={() => setCollapsed(!collapsed)}
        className="trace-drawer-header"
      >
        <div className="trace-drawer-title-group">
          <Terminal size={13} color="var(--accent-blue)" />
          <span>REALTIME EXECUTION TRACE</span>
          {traceId && (
            <span style={{ color: 'var(--text-muted)', fontWeight: 500, fontFamily: 'JetBrains Mono, monospace' }}>
              &bull; trace_id: {traceId}
            </span>
          )}
          <span className="trace-event-badge">
            {events.length} events
          </span>
          {!collapsed && (
            <span
              style={{
                fontSize: 9,
                color: 'var(--text-muted)',
                fontFamily: 'JetBrains Mono, monospace',
                padding: '1px 5px',
                borderRadius: 3,
                background: 'rgba(255, 255, 255, 0.03)',
              }}
            >
              {drawerHeight}px
            </span>
          )}
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 6, color: 'var(--text-muted)' }}>
          <button
            type="button"
            onClick={toggleMaximize}
            className="trace-header-btn"
            title={isMaximized ? "Restore Height" : "Maximize Trace View"}
          >
            {isMaximized ? <Minimize2 size={13} /> : <Maximize2 size={13} />}
          </button>
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              setCollapsed(!collapsed);
            }}
            className="trace-header-btn"
            title={collapsed ? "Expand Trace Drawer" : "Collapse Trace Drawer"}
          >
            {collapsed ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
          </button>
        </div>
      </div>

      {/* Events Stream Table */}
      {!collapsed && (
        <div className="trace-drawer-content">
          {events.length === 0 ? (
            <div style={{ color: 'var(--text-muted)', textAlign: 'center', padding: 18 }}>
              No execution events yet. Select a scenario and execute the pipeline to observe protocol calls and specialist handoffs.
            </div>
          ) : (
            events.map((ev, i) => {
              const isA2A = ev.protocol === 'a2a';
              const isMcp = ev.protocol === 'mcp';
              const isDone = ev.event.includes('completed') || ev.event === 'run_finished';

              return (
                <div
                  key={`${ev.sequence}-${i}`}
                  className={`trace-entry-row ${isDone ? 'completed' : ''}`}
                >
                  <span style={{ color: 'var(--text-muted)', width: 20 }}>#{ev.sequence}</span>
                  <span style={{ color: 'var(--text-muted)', width: 70 }}>
                    {ev.timestamp ? ev.timestamp.slice(11, 19) : ''}
                  </span>

                  {/* Protocol Badge */}
                  {ev.protocol ? (
                    <span
                      style={{
                        padding: '1px 4px',
                        borderRadius: 3,
                        fontSize: 9,
                        fontWeight: 700,
                        textTransform: 'uppercase',
                        background: isA2A
                          ? 'var(--accent-blue-subtle)'
                          : isMcp
                          ? 'var(--accent-amber-subtle)'
                          : 'var(--bg-card)',
                        color: isA2A ? 'var(--accent-blue)' : isMcp ? 'var(--accent-amber)' : 'var(--text-secondary)',
                        width: 44,
                        textAlign: 'center',
                        border: '1px solid var(--border-subtle)',
                      }}
                    >
                      {ev.protocol}
                    </span>
                  ) : (
                    <span style={{ width: 44 }} />
                  )}

                  {/* Flow description */}
                  <div style={{ flex: 1, display: 'flex', alignItems: 'center', gap: 6 }}>
                    {ev.source && ev.target ? (
                      <>
                        <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{ev.source}</span>
                        <ArrowRight size={10} color="var(--text-muted)" />
                        <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{ev.target}</span>
                        {ev.operation && (
                          <span style={{ color: 'var(--text-secondary)' }}>({ev.operation})</span>
                        )}
                      </>
                    ) : (
                      <>
                        <span style={{ color: 'var(--accent-blue)' }}>{ev.component_id || ev.event}</span>
                        {ev.event === 'run_finished' && (
                          <span style={{ color: 'var(--accent-emerald)', fontWeight: 700 }}>&bull; PIPELINE SUCCESS</span>
                        )}
                      </>
                    )}
                  </div>

                  {/* Latency */}
                  {ev.duration_ms !== undefined && (
                    <div style={{ display: 'flex', alignItems: 'center', gap: 4, color: 'var(--accent-emerald)' }}>
                      <Clock size={10} />
                      <span>{ev.duration_ms}ms</span>
                    </div>
                  )}
                </div>
              );
            })
          )}
        </div>
      )}
    </div>
  );
};
