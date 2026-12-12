import React, { useState } from 'react';
import {
  Terminal, ShieldAlert, AlertTriangle, CheckCircle, Ban,
  Filter, Search, ExternalLink, ChevronRight, Eye, RefreshCw
} from 'lucide-react';
import { ATTACK_METADATA } from './TrafficControls';

const ALL_15_CLASSES = [
  "BENIGN",
  "DDoS",
  "PortScan",
  "Bot",
  "Infiltration",
  "Web Attack - Brute Force",
  "Web Attack - XSS",
  "Web Attack - SQL Injection",
  "DoS Slowloris",
  "DoS SlowHTTPTest",
  "DoS Hulk",
  "DoS GoldenEye",
  "FTP-Patator",
  "SSH-Patator",
  "Heartbleed"
];

export const getClassBadgeStyle = (cls) => {
  switch (cls) {
    case 'BENIGN':
      return 'bg-cyber-green/15 text-cyber-green border-cyber-green/40';
    case 'DDoS':
    case 'DoS Hulk':
      return 'bg-cyber-red/20 text-cyber-red border-cyber-red/50 shadow-neon-red';
    case 'PortScan':
      return 'bg-cyber-amber/20 text-cyber-amber border-cyber-amber/40';
    case 'Bot':
      return 'bg-cyber-cyan/20 text-cyber-cyan border-cyber-cyan/40';
    case 'Infiltration':
      return 'bg-rose-950/60 text-rose-300 border-rose-500/50';
    case 'Heartbleed':
      return 'bg-purple-950/60 text-purple-300 border-purple-500/50 shadow-neon-red';
    case 'Web Attack - SQL Injection':
      return 'bg-red-950/60 text-red-300 border-red-500/50';
    case 'Web Attack - XSS':
      return 'bg-orange-950/60 text-orange-300 border-orange-500/50';
    case 'Web Attack - Brute Force':
    case 'FTP-Patator':
    case 'SSH-Patator':
      return 'bg-amber-950/60 text-amber-300 border-amber-500/50';
    case 'DoS Slowloris':
    case 'DoS SlowHTTPTest':
    case 'DoS GoldenEye':
      return 'bg-yellow-950/60 text-yellow-300 border-yellow-500/50';
    default:
      return 'bg-cyber-card text-cyber-text border-cyber-border';
  }
};

export default function AttackFeed({
  events = [],
  activeClassFilter = 'ALL',
  onClassFilterChange,
  onBlockIp,
  onRefresh
}) {
  const [tierFilter, setTierFilter] = useState('ALL'); // ALL, HIGH, MEDIUM, LOW, THREATS
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedEvent, setSelectedEvent] = useState(null);

  // Filter events
  const filteredEvents = events.filter((e) => {
    // 1. Class filter
    const matchClass = activeClassFilter === 'ALL' || e.predicted_class === activeClassFilter;

    // 2. Tier filter
    let matchTier = true;
    if (tierFilter === 'THREATS') matchTier = e.is_threat;
    else if (tierFilter !== 'ALL') matchTier = e.risk_tier === tierFilter;

    // 3. Search text
    const searchLower = searchTerm.toLowerCase();
    const matchSearch =
      !searchTerm ||
      e.source_ip?.toLowerCase().includes(searchLower) ||
      e.predicted_class?.toLowerCase().includes(searchLower) ||
      e.incident_id?.toLowerCase().includes(searchLower);

    return matchClass && matchTier && matchSearch;
  });

  return (
    <div className="cyber-panel p-5 space-y-4">
      {/* Header and Filter Toolbar */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-3 pb-3 border-b border-cyber-border">
        <div>
          <h3 className="font-bold text-sm tracking-wide flex items-center gap-2">
            <Terminal className="w-4 h-4 text-cyber-cyan" />
            Live Threat Stream & Incident Ledger
            <span className="text-[10px] px-2 py-0.5 rounded bg-cyber-cyan/15 text-cyber-cyan border border-cyber-cyan/30 font-mono">
              {filteredEvents.length} INCIDENTS
            </span>
          </h3>
          <p className="text-xs text-cyber-muted mt-0.5">
            Streaming multi-vector threat detections and autonomous mitigation responses in real-time.
          </p>
        </div>

        {/* Toolbar: 15-Class Filter, Risk Tier Filter, Search */}
        <div className="flex flex-wrap items-center gap-2">
          {/* 15 Attack Classes Dropdown */}
          <select
            value={activeClassFilter}
            onChange={(e) => onClassFilterChange && onClassFilterChange(e.target.value)}
            className="p-1.5 rounded-lg bg-cyber-surface border border-cyber-border text-xs font-mono text-cyber-text outline-none focus:border-cyber-cyan cursor-pointer"
          >
            <option value="ALL">All 15 Attack Classes</option>
            {ALL_15_CLASSES.map((cls) => (
              <option key={cls} value={cls}>
                {cls} {cls !== 'BENIGN' ? '⚠' : '✓'}
              </option>
            ))}
          </select>

          {/* Tier Filter */}
          <select
            value={tierFilter}
            onChange={(e) => setTierFilter(e.target.value)}
            className="p-1.5 rounded-lg bg-cyber-surface border border-cyber-border text-xs font-mono text-cyber-text outline-none focus:border-cyber-cyan cursor-pointer"
          >
            <option value="ALL">All Risk Tiers</option>
            <option value="THREATS">Threats Only</option>
            <option value="HIGH">High Risk Only</option>
            <option value="MEDIUM">Medium Risk Only</option>
            <option value="LOW">Low Risk (Benign)</option>
          </select>

          {/* Search Input */}
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-cyber-muted absolute left-2.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search IP / Class..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-8 pr-3 py-1.5 rounded-lg bg-cyber-surface border border-cyber-border text-xs font-mono text-cyber-text outline-none focus:border-cyber-cyan w-36 lg:w-44"
            />
          </div>

          {onRefresh && (
            <button
              onClick={onRefresh}
              className="p-1.5 rounded-lg bg-cyber-surface border border-cyber-border text-cyber-muted hover:text-cyber-cyan transition"
              title="Refresh Event Feed"
            >
              <RefreshCw className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      </div>

      {/* Events Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs font-mono">
          <thead>
            <tr className="border-b border-cyber-border text-cyber-muted uppercase tracking-wider text-[11px]">
              <th className="py-2.5 px-3">Timestamp</th>
              <th className="py-2.5 px-3">Attack Class (15-Class)</th>
              <th className="py-2.5 px-3">Source Endpoint</th>
              <th className="py-2.5 px-3">Target Port</th>
              <th className="py-2.5 px-3">Risk Tier</th>
              <th className="py-2.5 px-3">Action</th>
              <th className="py-2.5 px-3 text-right">Inspect</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-cyber-border/60">
            {filteredEvents.length === 0 ? (
              <tr>
                <td colSpan={7} className="py-8 text-center text-cyber-muted">
                  No threat events matching filter criteria. Inject traffic above to observe live classification.
                </td>
              </tr>
            ) : (
              filteredEvents.slice(0, 50).map((event, idx) => {
                const badgeStyle = getClassBadgeStyle(event.predicted_class);
                return (
                  <tr
                    key={event.incident_id || idx}
                    className="hover:bg-cyber-surface/60 transition group"
                  >
                    <td className="py-2.5 px-3 text-cyber-muted whitespace-nowrap">
                      {event.timestamp ? new Date(event.timestamp).toLocaleTimeString() : 'NOW'}
                    </td>
                    <td className="py-2.5 px-3">
                      <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded text-[11px] font-bold border ${badgeStyle}`}>
                        {event.predicted_class}
                      </span>
                    </td>
                    <td className="py-2.5 px-3 text-cyber-text font-bold">
                      {event.source_ip}
                    </td>
                    <td className="py-2.5 px-3 text-cyber-muted">
                      {event.destination_port || 80} / {event.protocol || 'TCP'}
                    </td>
                    <td className="py-2.5 px-3">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        event.risk_tier === 'HIGH' ? 'bg-cyber-red/20 text-cyber-red' :
                        event.risk_tier === 'MEDIUM' ? 'bg-cyber-amber/20 text-cyber-amber' :
                        'bg-cyber-green/20 text-cyber-green'
                      }`}>
                        {event.risk_tier} ({event.risk_score}%)
                      </span>
                    </td>
                    <td className="py-2.5 px-3 font-bold">
                      <span className={
                        event.action_taken === 'AUTO_BLOCKED' ? 'text-cyber-red' :
                        event.action_taken === 'SOFT_QUARANTINE' ? 'text-cyber-amber' :
                        'text-cyber-green'
                      }>
                        {event.action_taken || 'LOGGED'}
                      </span>
                    </td>
                    <td className="py-2.5 px-3 text-right">
                      <button
                        onClick={() => setSelectedEvent(event)}
                        className="px-2 py-1 rounded bg-cyber-surface hover:bg-cyber-cyan/20 border border-cyber-border hover:border-cyber-cyan/50 text-cyber-muted hover:text-cyber-cyan transition text-[11px]"
                      >
                        Inspect
                      </button>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* Forensic Inspection Modal */}
      {selectedEvent && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="cyber-panel max-w-2xl w-full p-6 space-y-4 max-h-[90vh] overflow-y-auto animate-fade-in">
            <div className="flex items-center justify-between pb-3 border-b border-cyber-border">
              <div className="flex items-center gap-2">
                <ShieldAlert className="w-5 h-5 text-cyber-red" />
                <h4 className="font-bold text-base text-cyber-text">
                  Incident Forensic Telemetry Breakdown
                </h4>
              </div>
              <button
                onClick={() => setSelectedEvent(null)}
                className="text-cyber-muted hover:text-white text-lg font-bold px-2"
              >
                ✕
              </button>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs font-mono">
              <div className="p-2.5 rounded bg-cyber-surface border border-cyber-border">
                <div className="text-cyber-muted text-[10px]">INCIDENT ID</div>
                <div className="font-bold text-cyber-text truncate">{selectedEvent.incident_id}</div>
              </div>
              <div className="p-2.5 rounded bg-cyber-surface border border-cyber-border">
                <div className="text-cyber-muted text-[10px]">SOURCE IP</div>
                <div className="font-bold text-cyber-cyan">{selectedEvent.source_ip}</div>
              </div>
              <div className="p-2.5 rounded bg-cyber-surface border border-cyber-border">
                <div className="text-cyber-muted text-[10px]">TARGET DESTINATION</div>
                <div className="font-bold text-cyber-text">{selectedEvent.destination_ip || '192.168.1.1'}:{selectedEvent.destination_port || 80}</div>
              </div>
              <div className="p-2.5 rounded bg-cyber-surface border border-cyber-border">
                <div className="text-cyber-muted text-[10px]">CLASSIFICATION CONFIDENCE</div>
                <div className="font-bold text-cyber-green">{((selectedEvent.confidence || 0) * 100).toFixed(1)}%</div>
              </div>
            </div>

            <div className="p-3 rounded-lg bg-cyber-surface border border-cyber-border space-y-1">
              <div className="text-xs font-bold text-cyber-text flex items-center justify-between">
                <span>Predicted Classification: <strong className="text-cyber-cyan">{selectedEvent.predicted_class}</strong></span>
                <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                  selectedEvent.risk_tier === 'HIGH' ? 'bg-cyber-red/20 text-cyber-red' :
                  selectedEvent.risk_tier === 'MEDIUM' ? 'bg-cyber-amber/20 text-cyber-amber' :
                  'bg-cyber-green/20 text-cyber-green'
                }`}>
                  {selectedEvent.risk_tier} RISK ({selectedEvent.risk_score}%)
                </span>
              </div>
              <p className="text-xs text-cyber-muted leading-relaxed font-sans pt-1">
                {selectedEvent.explanation || "Flow heuristics match canonical statistical distribution for this class."}
              </p>
            </div>

            <div className="flex items-center justify-between pt-3 border-t border-cyber-border text-xs font-mono">
              <span className="text-cyber-muted">
                Mitigation Status: <strong className="text-cyber-text">{selectedEvent.action_taken}</strong>
              </span>
              <div className="flex items-center gap-2">
                {onBlockIp && selectedEvent.source_ip && (
                  <button
                    onClick={() => {
                      onBlockIp(selectedEvent.source_ip, `Forensic block for ${selectedEvent.predicted_class}`);
                      setSelectedEvent(null);
                    }}
                    className="px-3 py-1.5 rounded bg-cyber-red/20 hover:bg-cyber-red/30 border border-cyber-red/50 text-cyber-red font-bold transition flex items-center gap-1.5"
                  >
                    <Ban className="w-3.5 h-3.5" /> Block Endpoint
                  </button>
                )}
                <button
                  onClick={() => setSelectedEvent(null)}
                  className="px-3 py-1.5 rounded bg-cyber-surface hover:bg-cyber-card border border-cyber-border text-cyber-text transition"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
