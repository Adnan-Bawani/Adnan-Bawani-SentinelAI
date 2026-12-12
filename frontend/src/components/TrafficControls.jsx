import React, { useState, useEffect } from 'react';
import {
  Zap, Play, ShieldAlert, Sliders, Globe, Server, CheckCircle,
  AlertTriangle, Ban, Info, RefreshCw, Cpu, Activity, Radio
} from 'lucide-react';

const CATEGORIES = [
  {
    name: "Baseline & Safe",
    classes: ["BENIGN"]
  },
  {
    name: "Volumetric Denial of Service (DoS/DDoS)",
    classes: ["DDoS", "DoS Hulk", "DoS GoldenEye"]
  },
  {
    name: "Slow & Low Application DoS",
    classes: ["DoS Slowloris", "DoS SlowHTTPTest"]
  },
  {
    name: "Network Reconnaissance",
    classes: ["PortScan"]
  },
  {
    name: "Credential & Brute Force",
    classes: ["FTP-Patator", "SSH-Patator", "Web Attack - Brute Force"]
  },
  {
    name: "Web Application Exploits",
    classes: ["Web Attack - XSS", "Web Attack - SQL Injection"]
  },
  {
    name: "Advanced Malware & Exploitation",
    classes: ["Bot", "Infiltration", "Heartbleed"]
  }
];

export const ATTACK_METADATA = {
  "BENIGN": { category: "Baseline", severity: "SAFE", port: 80, proto: "TCP", ip: "192.168.1.105", desc: "Routine benign traffic with normal byte entropy and standard protocol handshakes." },
  "DDoS": { category: "Volumetric DoS", severity: "CRITICAL", port: 80, proto: "TCP", ip: "10.0.4.150", desc: "High-volume distributed SYN/ACK flood attempting web service bandwidth saturation." },
  "PortScan": { category: "Reconnaissance", severity: "WARNING", port: 8080, proto: "TCP", ip: "172.16.0.44", desc: "Systematic rapid sweeps across service ports to identify open listening sockets." },
  "Bot": { category: "Malware & C2", severity: "HIGH", port: 8080, proto: "TCP", ip: "192.168.10.15", desc: "Ares botnet command-and-control synchronization and automated task execution." },
  "Infiltration": { category: "APT", severity: "CRITICAL", port: 443, proto: "TCP", ip: "192.168.10.25", desc: "Post-exploitation lateral movement following Dropbear backdoor installation." },
  "Web Attack - Brute Force": { category: "Brute Force", severity: "HIGH", port: 80, proto: "TCP", ip: "192.168.10.50", desc: "High-frequency credential brute force attacking HTTP basic / form authentication." },
  "Web Attack - XSS": { category: "Web Exploitation", severity: "HIGH", port: 80, proto: "TCP", ip: "192.168.10.51", desc: "Cross-site scripting payload injection with anomalous encoded segment lengths." },
  "Web Attack - SQL Injection": { category: "Database Exploit", severity: "CRITICAL", port: 80, proto: "TCP", ip: "192.168.10.52", desc: "Structured SQL relational syntax injection targeting backend database exfiltration." },
  "DoS Slowloris": { category: "Application DoS", severity: "HIGH", port: 80, proto: "TCP", ip: "172.16.0.10", desc: "Connection exhaustion via agonisingly slow incomplete HTTP headers with huge idle gaps." },
  "DoS SlowHTTPTest": { category: "Application DoS", severity: "HIGH", port: 80, proto: "TCP", ip: "172.16.0.11", desc: "Chunked POST body starvation keeping server thread worker pools indefinitely occupied." },
  "DoS Hulk": { category: "Volumetric Web DoS", severity: "CRITICAL", port: 80, proto: "TCP", ip: "172.16.0.12", desc: "Obfuscated HTTP GET flood with randomized query parameters bypassing web caches." },
  "DoS GoldenEye": { category: "Application DoS", severity: "HIGH", port: 80, proto: "TCP", ip: "172.16.0.13", desc: "Multi-threaded keep-alive cache-busting denial of service exhausting TCP sockets." },
  "FTP-Patator": { category: "Brute Force", severity: "HIGH", port: 21, proto: "TCP", ip: "172.16.0.21", desc: "Dictionary credential attacks against FTP daemon on port 21 generating 530 error spikes." },
  "SSH-Patator": { category: "Brute Force", severity: "HIGH", port: 22, proto: "TCP", ip: "172.16.0.22", desc: "Automated dictionary attack against SSH service cycling through encryption handshakes." },
  "Heartbleed": { category: "Memory Disclosure", severity: "CRITICAL", port: 443, proto: "TCP", ip: "192.168.10.88", desc: "OpenSSL TLS Heartbeat length vulnerability leaking 64KB unencrypted memory fragments." }
};

export default function TrafficControls({ onSimulated, onRefresh }) {
  const [selectedClass, setSelectedClass] = useState("DDoS");
  const [generationMode, setGenerationMode] = useState("auto"); // auto, replay, synthetic
  const [customIp, setCustomIp] = useState("10.0.4.150");
  const [autoMitigate, setAutoMitigate] = useState(true);
  const [assetCriticality, setAssetCriticality] = useState(0.6);
  const [isLoading, setIsLoading] = useState(false);
  const [lastResult, setLastResult] = useState(null);
  const [presets, setPresets] = useState([]);

  useEffect(() => {
    fetchPresets();
  }, []);

  useEffect(() => {
    const meta = ATTACK_METADATA[selectedClass];
    if (meta && meta.ip) {
      setCustomIp(meta.ip);
    }
  }, [selectedClass]);

  const fetchPresets = async () => {
    try {
      const res = await fetch('/api/predict/presets');
      if (res.ok) {
        const data = await res.json();
        setPresets(data.presets || []);
      }
    } catch (e) {
      console.error("Failed to load presets", e);
    }
  };

  const handleSimulate = async () => {
    setIsLoading(true);
    try {
      const res = await fetch('/api/predict/simulate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          class_name: selectedClass,
          mode: generationMode,
          custom_ip: customIp,
          auto_mitigate: autoMitigate,
          asset_criticality: parseFloat(assetCriticality)
        })
      });

      if (res.ok) {
        const data = await res.json();
        setLastResult(data);
        if (onSimulated) onSimulated(data);
        if (onRefresh) onRefresh();
      }
    } catch (err) {
      console.error("Simulation failed", err);
    } finally {
      setIsLoading(false);
    }
  };

  const currentMeta = ATTACK_METADATA[selectedClass] || ATTACK_METADATA["BENIGN"];

  return (
    <div className="cyber-panel p-5 space-y-5 radar-sweep">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-3 border-b border-cyber-border gap-2">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-cyber-cyan/15 border border-cyber-cyan/40 flex items-center justify-center text-cyber-cyan shadow-neon-cyan">
            <Radio className="w-5 h-5 animate-pulse" />
          </div>
          <div>
            <h3 className="font-bold text-base text-cyber-text tracking-wide flex items-center gap-2">
              Multi-Vector Attack Generator & Telemetry Studio
              <span className="text-[10px] px-2 py-0.5 rounded bg-cyber-cyan/20 text-cyber-cyan border border-cyber-cyan/40 font-mono">
                15 CIC-IDS2017 SCENARIOS
              </span>
            </h3>
            <p className="text-xs text-cyber-muted">
              Inject realistic packet feature distributions or replay authentic dataset PCAP flows into the inference engine.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 text-xs font-mono text-cyber-muted">
          <span>TARGET PORT:</span>
          <span className="px-2 py-0.5 rounded bg-cyber-surface border border-cyber-border text-cyber-cyan font-bold">
            {currentMeta.port} / {currentMeta.proto}
          </span>
        </div>
      </div>

      {/* Main Controls Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Dropdown: Categorized 15 Attack Classes */}
        <div className="md:col-span-2 space-y-1.5">
          <label className="text-xs font-mono text-cyber-muted uppercase tracking-wider flex items-center justify-between">
            <span>Select Attack Scenario (All 15 Classes):</span>
            <span className={`text-[10px] px-2 py-0.5 rounded font-bold ${
              currentMeta.severity === 'CRITICAL' ? 'bg-cyber-red/20 text-cyber-red' :
              currentMeta.severity === 'HIGH' ? 'bg-cyber-amber/20 text-cyber-amber' :
              currentMeta.severity === 'WARNING' ? 'bg-cyber-cyan/20 text-cyber-cyan' :
              'bg-cyber-green/20 text-cyber-green'
            }`}>
              {currentMeta.severity}
            </span>
          </label>
          <select
            value={selectedClass}
            onChange={(e) => setSelectedClass(e.target.value)}
            className="w-full p-3 rounded-lg bg-cyber-surface border border-cyber-border text-sm font-mono text-cyber-text outline-none focus:border-cyber-cyan transition cursor-pointer"
          >
            {CATEGORIES.map((cat, idx) => (
              <optgroup key={idx} label={`▼ ${cat.name}`} className="bg-cyber-card text-cyber-cyan font-semibold">
                {cat.classes.map((cls) => (
                  <option key={cls} value={cls} className="bg-cyber-surface text-cyber-text font-normal">
                    {cls} — ({ATTACK_METADATA[cls]?.desc.slice(0, 55)}...)
                  </option>
                ))}
              </optgroup>
            ))}
          </select>
          <p className="text-[11px] text-cyber-muted leading-relaxed font-sans">
            <strong className="text-cyber-text">{selectedClass}:</strong> {currentMeta.desc}
          </p>
        </div>

        {/* Source IP and Mode Configuration */}
        <div className="space-y-3">
          <div className="space-y-1.5">
            <label className="text-xs font-mono text-cyber-muted uppercase tracking-wider">
              Simulated Source IP:
            </label>
            <input
              type="text"
              value={customIp}
              onChange={(e) => setCustomIp(e.target.value)}
              placeholder="e.g. 192.168.1.185"
              className="w-full p-2.5 rounded-lg bg-cyber-surface border border-cyber-border text-xs font-mono text-cyber-cyan outline-none focus:border-cyber-cyan transition"
            />
          </div>

          <div className="space-y-1.5">
            <label className="text-xs font-mono text-cyber-muted uppercase tracking-wider">
              Generation Engine:
            </label>
            <select
              value={generationMode}
              onChange={(e) => setGenerationMode(e.target.value)}
              className="w-full p-2.5 rounded-lg bg-cyber-surface border border-cyber-border text-xs font-mono text-cyber-text outline-none focus:border-cyber-cyan transition cursor-pointer"
            >
              <option value="auto">Auto (Dataset Replay Preferred)</option>
              <option value="replay">Dataset Replay (Empirical PCAP Flows)</option>
              <option value="synthetic">Synthetic Signature (Flow Kinetics Synthesis)</option>
            </select>
          </div>
        </div>
      </div>

      {/* Auxiliary Settings Bar */}
      <div className="p-3 rounded-lg bg-cyber-surface/60 border border-cyber-border flex flex-wrap items-center justify-between gap-4 text-xs font-mono">
        <div className="flex items-center gap-4">
          <label className="flex items-center gap-2 cursor-pointer select-none">
            <input
              type="checkbox"
              checked={autoMitigate}
              onChange={(e) => setAutoMitigate(e.target.checked)}
              className="rounded bg-cyber-surface border-cyber-border text-cyber-cyan focus:ring-0 cursor-pointer"
            />
            <span className="text-cyber-text">Autonomous Mitigation (Auto-Drop High Risk)</span>
          </label>
        </div>

        <div className="flex items-center gap-3">
          <span className="text-cyber-muted">Asset Criticality:</span>
          <input
            type="range"
            min="0.1"
            max="1.0"
            step="0.1"
            value={assetCriticality}
            onChange={(e) => setAssetCriticality(e.target.value)}
            className="w-24 accent-cyber-cyan cursor-pointer"
          />
          <span className="text-cyber-cyan font-bold w-8">{assetCriticality}</span>
        </div>

        <button
          onClick={handleSimulate}
          disabled={isLoading}
          className="px-5 py-2.5 rounded-lg bg-cyber-green text-black font-bold text-xs hover:bg-[#00dd55] transition shadow-neon-green flex items-center gap-2 disabled:opacity-50"
        >
          {isLoading ? (
            <>
              <RefreshCw className="w-3.5 h-3.5 animate-spin" />
              <span>Simulating Packet Stream...</span>
            </>
          ) : (
            <>
              <Play className="w-3.5 h-3.5 fill-current" />
              <span>Inject & Classify Telemetry</span>
            </>
          )}
        </button>
      </div>

      {/* Simulation Result Inspection Card */}
      {lastResult && (
        <div className="p-4 rounded-xl bg-cyber-surface border border-cyber-border flex flex-col md:flex-row items-center justify-between gap-4 animate-fade-in">
          <div className="flex items-center gap-4">
            <div className={`w-14 h-14 rounded-xl flex items-center justify-center text-xl font-bold font-mono ${
              lastResult.is_threat
                ? 'bg-cyber-red/20 text-cyber-red border border-cyber-red/40 shadow-neon-red'
                : 'bg-cyber-green/20 text-cyber-green border border-cyber-green/40 shadow-neon-green'
            }`}>
              {lastResult.risk_score}%
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className={`text-[11px] px-2.5 py-0.5 rounded font-mono font-bold uppercase ${
                  lastResult.risk_tier === 'HIGH' ? 'bg-cyber-red/20 text-cyber-red' :
                  lastResult.risk_tier === 'MEDIUM' ? 'bg-cyber-amber/20 text-cyber-amber' :
                  'bg-cyber-green/20 text-cyber-green'
                }`}>
                  {lastResult.risk_tier} RISK
                </span>
                <span className="text-base font-extrabold text-cyber-text">
                  {lastResult.predicted_class}
                </span>
                <span className="text-xs font-mono text-cyber-muted">
                  ({(lastResult.confidence * 100).toFixed(1)}% confidence)
                </span>
              </div>
              <p className="text-xs text-cyber-muted mt-1 max-w-xl">
                {lastResult.explanation}
              </p>
              <div className="text-[10px] text-cyber-muted font-mono mt-1 flex items-center gap-3">
                <span>Mode: <strong className="text-cyber-cyan">{lastResult.generation_mode}</strong></span>
                <span>Source: <strong className="text-cyber-text">{lastResult.source_ip}</strong></span>
                <span>Incident: <strong className="text-cyber-muted">{lastResult.incident_id?.slice(0, 8)}...</strong></span>
              </div>
            </div>
          </div>

          <div className="text-right flex flex-col items-end gap-1">
            <div className="text-[11px] text-cyber-muted font-mono">FIREWALL DISPATCH</div>
            <div className={`font-mono font-bold text-sm px-2.5 py-1 rounded border ${
              lastResult.action_taken === 'AUTO_BLOCKED'
                ? 'bg-cyber-red/20 text-cyber-red border-cyber-red/40'
                : lastResult.action_taken === 'SOFT_QUARANTINE'
                ? 'bg-cyber-amber/20 text-cyber-amber border-cyber-amber/40'
                : 'bg-cyber-green/20 text-cyber-green border-cyber-green/40'
            }`}>
              {lastResult.action_taken}
            </div>
            {lastResult.target_class_requested && (
              <div className="text-[10px] font-mono text-cyber-muted">
                Requested: <span className="text-cyber-text">{lastResult.target_class_requested}</span>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
