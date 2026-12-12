import React, { useState } from 'react';
import {
  Activity, AlertTriangle, CheckCircle, Ban, Shield,
  BarChart2, Layers, Search, Filter, ArrowUpRight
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

export default function MetricsOverview({ stats, onSelectClass, selectedClassFilter }) {
  const [searchQuery, setSearchQuery] = useState('');
  const [filterSeverity, setFilterSeverity] = useState('ALL');

  const totalEvents = stats?.kpi?.total_analyzed_events || 0;
  const threatsDetected = stats?.kpi?.threats_detected || 0;
  const benignEvents = stats?.kpi?.benign_events || 0;
  const activeBlocked = stats?.kpi?.active_blocked_ips || 0;
  const threatPercentage = stats?.kpi?.threat_percentage || 0;
  const riskTiers = stats?.risk_tiers || { high: 0, medium: 0, low: 0 };
  const attackDistribution = stats?.attack_distribution || {};

  // Compute stats across all 15 classes
  const classBreakdown = ALL_15_CLASSES.map((cls) => {
    const count = attackDistribution[cls] || 0;
    const pct = totalEvents > 0 ? ((count / totalEvents) * 100).toFixed(1) : '0.0';
    const meta = ATTACK_METADATA[cls] || {
      category: "General",
      severity: cls === "BENIGN" ? "SAFE" : "HIGH",
      desc: ""
    };
    return {
      name: cls,
      count,
      pct: parseFloat(pct),
      category: meta.category,
      severity: meta.severity,
      desc: meta.desc,
      isThreat: cls !== "BENIGN"
    };
  });

  // Filter classes based on search and severity
  const filteredClasses = classBreakdown.filter((item) => {
    const matchSearch = item.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
                        item.category.toLowerCase().includes(searchQuery.toLowerCase());
    const matchSeverity = filterSeverity === 'ALL' || item.severity === filterSeverity;
    return matchSearch && matchSeverity;
  });

  const maxCount = Math.max(...classBreakdown.map(c => c.count), 1);

  return (
    <div className="space-y-6">
      {/* 4 KPI METRIC CARDS */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="cyber-panel p-5">
          <div className="flex items-center justify-between text-cyber-muted text-xs uppercase tracking-wider font-mono">
            <span>Total Flows Evaluated</span>
            <Activity className="w-4 h-4 text-cyber-cyan" />
          </div>
          <div className="text-3xl font-extrabold font-mono text-cyber-text mt-3 tracking-tight">
            {totalEvents.toLocaleString()}
          </div>
          <div className="text-[11px] text-cyber-cyan flex items-center gap-1 mt-2 font-mono">
            <CheckCircle className="w-3 h-3" /> Ingesting 67 Flow Dimensions
          </div>
        </div>

        <div className="cyber-panel p-5">
          <div className="flex items-center justify-between text-cyber-muted text-xs uppercase tracking-wider font-mono">
            <span>Threats Intercepted</span>
            <AlertTriangle className="w-4 h-4 text-cyber-red" />
          </div>
          <div className="text-3xl font-extrabold font-mono text-cyber-red mt-3 tracking-tight glow-text-red">
            {threatsDetected.toLocaleString()}
          </div>
          <div className="text-[11px] text-cyber-muted flex items-center justify-between mt-2 font-mono">
            <span>Threat Ratio:</span>
            <span className="font-bold text-cyber-red">{threatPercentage}%</span>
          </div>
        </div>

        <div className="cyber-panel p-5">
          <div className="flex items-center justify-between text-cyber-muted text-xs uppercase tracking-wider font-mono">
            <span>Safe Baseline Traffic</span>
            <CheckCircle className="w-4 h-4 text-cyber-green" />
          </div>
          <div className="text-3xl font-extrabold font-mono text-cyber-green mt-3 tracking-tight glow-text-green">
            {benignEvents.toLocaleString()}
          </div>
          <div className="text-[11px] text-cyber-muted flex items-center gap-1 mt-2 font-mono">
            <span>Normal Enterprise Operation</span>
          </div>
        </div>

        <div className="cyber-panel p-5">
          <div className="flex items-center justify-between text-cyber-muted text-xs uppercase tracking-wider font-mono">
            <span>Active Firewall Drops</span>
            <Ban className="w-4 h-4 text-cyber-amber" />
          </div>
          <div className="text-3xl font-extrabold font-mono text-cyber-amber mt-3 tracking-tight glow-text-amber">
            {activeBlocked}
          </div>
          <div className="text-[11px] text-cyber-muted flex items-center gap-1 mt-2 font-mono">
            <span>Dynamic Inviolable Blacklist</span>
          </div>
        </div>
      </div>

      {/* RISK STRATIFICATION & CLASS BREAKDOWN MATRIX */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left: Tri-Tier Risk Stratification */}
        <div className="cyber-panel p-5 space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-cyber-border">
            <h3 className="font-bold text-sm tracking-wide flex items-center gap-2">
              <Shield className="w-4 h-4 text-cyber-cyan" />
              Tri-Tier Risk Stratification
            </h3>
            <span className="text-[10px] text-cyber-muted font-mono">SCORES 0–100%</span>
          </div>

          {/* Continuous Multi-Color Bar */}
          <div className="h-4 rounded-full bg-cyber-elevated overflow-hidden flex shadow-inner">
            <div
              style={{ width: `${totalEvents ? (riskTiers.high / totalEvents) * 100 : 0}%` }}
              className="bg-cyber-red transition-all duration-500 shadow-neon-red"
              title="High Risk"
            />
            <div
              style={{ width: `${totalEvents ? (riskTiers.medium / totalEvents) * 100 : 0}%` }}
              className="bg-cyber-amber transition-all duration-500 shadow-neon-amber"
              title="Medium Risk"
            />
            <div
              style={{ width: `${totalEvents ? (riskTiers.low / totalEvents) * 100 : 100}%` }}
              className="bg-cyber-green transition-all duration-500 shadow-neon-green"
              title="Low Risk"
            />
          </div>

          <div className="space-y-2.5">
            <div className="p-3 rounded-lg bg-cyber-surface border-l-4 border-l-cyber-red flex items-center justify-between">
              <div>
                <div className="font-bold text-xs text-cyber-red">High Risk (75% – 100%)</div>
                <div className="text-[10px] text-cyber-muted">Instant autonomous drop rule</div>
              </div>
              <div className="text-base font-mono font-bold text-cyber-red">{riskTiers.high}</div>
            </div>

            <div className="p-3 rounded-lg bg-cyber-surface border-l-4 border-l-cyber-amber flex items-center justify-between">
              <div>
                <div className="font-bold text-xs text-cyber-amber">Medium Risk (40% – 74%)</div>
                <div className="text-[10px] text-cyber-muted">Soft quarantine hold & prompt</div>
              </div>
              <div className="text-base font-mono font-bold text-cyber-amber">{riskTiers.medium}</div>
            </div>

            <div className="p-3 rounded-lg bg-cyber-surface border-l-4 border-l-cyber-green flex items-center justify-between">
              <div>
                <div className="font-bold text-xs text-cyber-green">Low Risk (0% – 39%)</div>
                <div className="text-[10px] text-cyber-muted">Standard flow inspection</div>
              </div>
              <div className="text-base font-mono font-bold text-cyber-green">{riskTiers.low}</div>
            </div>
          </div>
        </div>

        {/* Right: Comprehensive 15-Class Detection Matrix */}
        <div className="cyber-panel p-5 lg:col-span-2 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-3 border-b border-cyber-border gap-2">
            <div>
              <h3 className="font-bold text-sm tracking-wide flex items-center gap-2">
                <BarChart2 className="w-4 h-4 text-cyber-green" />
                Live 15-Class Attack Detection Matrix & Statistics
              </h3>
              <p className="text-[11px] text-cyber-muted">
                Tracking all 15 canonical attack vectors from the CIC-IDS2017 benchmark. Click any category to filter feed.
              </p>
            </div>

            <div className="flex items-center gap-2">
              <input
                type="text"
                placeholder="Search class..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="px-2.5 py-1 rounded bg-cyber-surface border border-cyber-border text-xs font-mono text-cyber-text outline-none focus:border-cyber-cyan w-32"
              />
              <select
                value={filterSeverity}
                onChange={(e) => setFilterSeverity(e.target.value)}
                className="px-2 py-1 rounded bg-cyber-surface border border-cyber-border text-xs font-mono text-cyber-muted outline-none focus:border-cyber-cyan cursor-pointer"
              >
                <option value="ALL">All Severities</option>
                <option value="CRITICAL">Critical</option>
                <option value="HIGH">High</option>
                <option value="WARNING">Warning</option>
                <option value="SAFE">Safe</option>
              </select>
            </div>
          </div>

          {/* Matrix Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2.5 max-h-80 overflow-y-auto pr-1">
            {filteredClasses.map((item, idx) => {
              const isSelected = selectedClassFilter === item.name;
              const barWidth = maxCount > 0 ? Math.max(item.count > 0 ? 10 : 0, (item.count / maxCount) * 100) : 0;

              return (
                <div
                  key={idx}
                  onClick={() => onSelectClass && onSelectClass(isSelected ? 'ALL' : item.name)}
                  className={`p-2.5 rounded-lg border transition cursor-pointer select-none ${
                    isSelected
                      ? 'bg-cyber-cyan/15 border-cyber-cyan shadow-neon-cyan'
                      : 'bg-cyber-surface hover:bg-cyber-card border-cyber-border'
                  }`}
                >
                  <div className="flex items-center justify-between gap-1">
                    <span className="font-bold text-xs font-mono truncate text-cyber-text" title={item.name}>
                      {item.name}
                    </span>
                    <span className={`text-[9px] px-1.5 py-0.2 rounded font-mono font-bold ${
                      item.severity === 'CRITICAL' ? 'bg-cyber-red/20 text-cyber-red' :
                      item.severity === 'HIGH' ? 'bg-cyber-amber/20 text-cyber-amber' :
                      item.severity === 'WARNING' ? 'bg-cyber-cyan/20 text-cyber-cyan' :
                      'bg-cyber-green/20 text-cyber-green'
                    }`}>
                      {item.severity}
                    </span>
                  </div>

                  <div className="flex items-baseline justify-between mt-2 text-xs font-mono">
                    <span className="text-cyber-muted text-[10px]">{item.category}</span>
                    <span className="font-bold text-cyber-text">
                      {item.count.toLocaleString()} <span className="text-cyber-muted text-[10px]">({item.pct}%)</span>
                    </span>
                  </div>

                  {/* Horizontal distribution bar */}
                  <div className="w-full h-1.5 rounded-full bg-cyber-elevated mt-1.5 overflow-hidden">
                    <div
                      style={{ width: `${barWidth}%` }}
                      className={`h-full rounded-full transition-all duration-300 ${
                        item.severity === 'CRITICAL' ? 'bg-cyber-red' :
                        item.severity === 'HIGH' ? 'bg-cyber-amber' :
                        item.severity === 'WARNING' ? 'bg-cyber-cyan' :
                        'bg-cyber-green'
                      }`}
                    />
                  </div>
                </div>
              );
            })}
          </div>

          {selectedClassFilter && selectedClassFilter !== 'ALL' && (
            <div className="flex items-center justify-between text-xs font-mono text-cyber-cyan bg-cyber-cyan/10 p-2 rounded border border-cyber-cyan/30">
              <span>Active Class Filter: <strong>{selectedClassFilter}</strong></span>
              <button
                onClick={() => onSelectClass && onSelectClass('ALL')}
                className="text-[11px] underline hover:text-white"
              >
                Clear Filter
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
