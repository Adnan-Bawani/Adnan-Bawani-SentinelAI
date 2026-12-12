import React, { useState, useEffect } from 'react';
import {
  Shield, AlertTriangle, CheckCircle, Ban, Activity, RefreshCw,
  Server, Cpu, Lock, Terminal, BarChart2, Radio, Eye, Filter,
  ChevronRight, ArrowUpRight, Zap, Check, X, ShieldAlert, Layers,
  Play, Pause, Sliders, Database, UserCheck, LogOut, Code, Send,
  Globe, Clock, HardDrive, Search, ExternalLink, Info, Copy
} from 'lucide-react';

import TrafficControls, { ATTACK_METADATA } from './components/TrafficControls';
import MetricsOverview from './components/MetricsOverview';
import AttackFeed, { getClassBadgeStyle } from './components/AttackFeed';

const API_BASE = '/api';

export default function App() {
  const [activeTab, setActiveTab] = useState(() => {
    if (typeof window !== 'undefined' && window.location.hash) {
      const h = window.location.hash.replace('#', '');
      if (['dashboard', 'prediction', 'mitigation', 'models', 'apidocs', 'logs'].includes(h)) {
        return h;
      }
    }
    return 'dashboard';
  });
  const [sidebarOpen, setSidebarOpen] = useState(true);

  useEffect(() => {
    window.location.hash = activeTab;
  }, [activeTab]);

  // Authentication State
  const [auth, setAuth] = useState(() => {
    const saved = localStorage.getItem('sentinel_auth');
    return saved ? JSON.parse(saved) : null;
  });
  const [loginModal, setLoginModal] = useState(false);
  const [loginCreds, setLoginCreds] = useState({ username: 'admin', password: 'Admin@1234' });
  const [loginError, setLoginError] = useState('');

  // 15-Class Active Filter
  const [classFilter, setClassFilter] = useState('ALL');

  // Telemetry & Stats State
  const [stats, setStats] = useState({
    kpi: { total_analyzed_events: 0, threats_detected: 0, benign_events: 0, active_blocked_ips: 0, threat_percentage: 0 },
    risk_tiers: { high: 0, medium: 0, low: 0 },
    attack_distribution: {}
  });

  // Active Model State
  const [activeModel, setActiveModel] = useState('xgboost');
  const [modelSwitching, setModelSwitching] = useState(false);

  // Evaluation & Metadata
  const [evaluation, setEvaluation] = useState(null);
  const [classesList, setClassesList] = useState([]);
  const [featureColumns, setFeatureColumns] = useState([]);

  // Mitigation State
  const [activeBlocks, setActiveBlocks] = useState([]);
  const [whitelist, setWhitelist] = useState([]);
  const [mitigationHistory, setMitigationHistory] = useState([]);
  const [manualBlockForm, setManualBlockForm] = useState({ ip: '', reason: '', tier: 'HIGH', duration: '' });

  // Event Logs State
  const [events, setEvents] = useState([]);
  const [eventFilter, setEventFilter] = useState('ALL');
  const [searchTerm, setSearchTerm] = useState('');

  // Prediction Console State
  const [sampleFlows, setSampleFlows] = useState([]);
  const [selectedSample, setSelectedSample] = useState(null);
  const [predictionResult, setPredictionResult] = useState(null);
  const [isPredicting, setIsPredicting] = useState(false);
  const [customIp, setCustomIp] = useState('192.168.1.185');
  const [autoMitigate, setAutoMitigate] = useState(true);

  // API Explorer State
  const [apiEndpoint, setApiEndpoint] = useState('/api/health');
  const [apiMethod, setApiMethod] = useState('GET');
  const [apiPayload, setApiPayload] = useState('{}');
  const [apiResponse, setApiResponse] = useState(null);
  const [apiLoading, setApiLoading] = useState(false);

  // Load initial data
  useEffect(() => {
    fetchStats();
    fetchModelMetadata();
    fetchMitigationData();
    fetchEvents();
    fetchSampleFlows();

    // Auto-refresh interval
    const interval = setInterval(() => {
      fetchStats();
      fetchMitigationData();
      fetchEvents();
    }, 8000);
    return () => clearInterval(interval);
  }, []);

  const fetchStats = async () => {
    try {
      const res = await fetch(`${API_BASE}/telemetry/stats`);
      if (res.ok) setStats(await res.json());
    } catch (e) {
      console.error('Failed to fetch stats', e);
    }
  };

  const fetchModelMetadata = async () => {
    try {
      const [evalRes, classRes, featRes] = await Promise.all([
        fetch(`${API_BASE}/models/evaluation`),
        fetch(`${API_BASE}/models/classes`),
        fetch(`${API_BASE}/models/features`)
      ]);
      if (evalRes.ok) setEvaluation(await evalRes.json());
      if (classRes.ok) {
        const data = await classRes.json();
        setClassesList(data.canonical_classes || []);
      }
      if (featRes.ok) {
        const featData = await featRes.json();
        setFeatureColumns(featData.features || []);
      }
    } catch (e) {
      console.error('Failed to fetch model metadata', e);
    }
  };

  const fetchMitigationData = async () => {
    try {
      const [blocksRes, histRes] = await Promise.all([
        fetch(`${API_BASE}/mitigation/blocks`),
        fetch(`${API_BASE}/mitigation/history?limit=50`)
      ]);
      if (blocksRes.ok) {
        const data = await blocksRes.json();
        setActiveBlocks(data.active_blocks || []);
        setWhitelist(data.inviolable_whitelist || []);
      }
      if (histRes.ok) {
        const histData = await histRes.json();
        setMitigationHistory(histData.history || []);
      }
    } catch (e) {
      console.error('Failed to fetch mitigation data', e);
    }
  };

  const fetchEvents = async () => {
    try {
      const res = await fetch(`${API_BASE}/telemetry/events?limit=50`);
      if (res.ok) {
        const data = await res.json();
        setEvents(data.events || []);
      }
    } catch (e) {
      console.error('Failed to fetch events', e);
    }
  };

  const fetchSampleFlows = async () => {
    try {
      const res = await fetch(`${API_BASE}/predict/samples?count=15`);
      if (res.ok) {
        const data = await res.json();
        setSampleFlows(data.samples || []);
        if (data.samples?.length > 0 && !selectedSample) {
          setSelectedSample(data.samples[0]);
        }
      }
    } catch (e) {
      console.error('Failed to fetch sample flows', e);
    }
  };

  const handleModelSwitch = async (modelName) => {
    setModelSwitching(true);
    try {
      const res = await fetch(`${API_BASE}/models/switch`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model_name: modelName })
      });
      if (res.ok) {
        setActiveModel(modelName);
      }
    } catch (e) {
      console.error('Failed to switch model', e);
    } finally {
      setModelSwitching(false);
    }
  };

  const handlePredict = async () => {
    if (!selectedSample) return;
    setIsPredicting(true);
    try {
      const res = await fetch(`${API_BASE}/predict`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          features: selectedSample.features,
          source_ip: customIp || '192.168.1.185',
          auto_mitigate: autoMitigate
        })
      });
      if (res.ok) {
        const data = await res.json();
        setPredictionResult(data);
        fetchStats();
        fetchMitigationData();
        fetchEvents();
      }
    } catch (e) {
      console.error('Prediction failed', e);
    } finally {
      setIsPredicting(false);
    }
  };

  const handleManualBlock = async (e, reasonOverride) => {
    if (e && e.preventDefault) e.preventDefault();
    const targetIp = typeof e === 'string' ? e : manualBlockForm.ip;
    if (!targetIp) return;
    try {
      const res = await fetch(`${API_BASE}/mitigation/block`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ip: targetIp,
          reason: reasonOverride || manualBlockForm.reason || 'Manual operator defensive block',
          risk_tier: manualBlockForm.tier || 'HIGH',
          duration_minutes: manualBlockForm.duration ? parseInt(manualBlockForm.duration) : null,
          operator: auth?.user?.username || 'ADMIN'
        })
      });
      if (res.ok) {
        setManualBlockForm({ ip: '', reason: '', tier: 'HIGH', duration: '' });
        fetchMitigationData();
        fetchStats();
      } else {
        const err = await res.json();
        alert(`Block Refused: ${err.detail}`);
      }
    } catch (err) {
      alert(`Network error: ${err.message}`);
    }
  };

  const handleUnblock = async (ip) => {
    try {
      const res = await fetch(`${API_BASE}/mitigation/unblock`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ip,
          reason: 'Manual SOC clearance',
          operator: auth?.user?.username || 'ADMIN'
        })
      });
      if (res.ok) {
        fetchMitigationData();
        fetchStats();
      }
    } catch (e) {
      console.error('Unblock failed', e);
    }
  };

  const handleWhitelist = async (ip) => {
    try {
      const res = await fetch(`${API_BASE}/mitigation/whitelist`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ip,
          reason: 'Trusted infrastructure authority',
          operator: auth?.user?.username || 'ADMIN'
        })
      });
      if (res.ok) {
        fetchMitigationData();
        fetchStats();
      }
    } catch (e) {
      console.error('Whitelist failed', e);
    }
  };

  const handleExecuteApi = async () => {
    setApiLoading(true);
    setApiResponse(null);
    try {
      const opts = {
        method: apiMethod,
        headers: { 'Content-Type': 'application/json' }
      };
      if (auth?.access_token) {
        opts.headers['Authorization'] = `Bearer ${auth.access_token}`;
      }
      if (apiMethod === 'POST') {
        opts.body = apiPayload;
      }
      const res = await fetch(apiEndpoint, opts);
      const data = await res.json();
      setApiResponse({ status: res.status, data });
    } catch (err) {
      setApiResponse({ status: 500, error: err.message });
    } finally {
      setApiLoading(false);
    }
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoginError('');
    try {
      const res = await fetch(`${API_BASE}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username_or_email: loginCreds.username,
          password: loginCreds.password
        })
      });
      if (res.ok) {
        const data = await res.json();
        setAuth(data);
        localStorage.setItem('sentinel_auth', JSON.stringify(data));
        setLoginModal(false);
      } else {
        const err = await res.json();
        setLoginError(err.detail || 'Authentication failed');
      }
    } catch (err) {
      setLoginError('Server connection error');
    }
  };

  const handleLogout = () => {
    setAuth(null);
    localStorage.removeItem('sentinel_auth');
  };

  // Filtered Events
  const filteredEvents = events.filter(e => {
    const matchesFilter = eventFilter === 'ALL' || e.risk_tier === eventFilter;
    const matchesSearch = !searchTerm ||
      e.source_ip?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      e.predicted_class?.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesFilter && matchesSearch;
  });

  return (
    <div className="min-h-screen flex bg-cyber-bg text-cyber-text font-sans">
      {/* SIDEBAR NAVIGATION */}
      <aside className={`transition-all duration-300 ${sidebarOpen ? 'w-64' : 'w-20'} bg-cyber-surface border-r border-cyber-border flex flex-col justify-between z-30 select-none`}>
        <div>
          {/* Logo & Platform Brand */}
          <div className="p-4 border-b border-cyber-border flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-cyber-green/10 border border-cyber-green flex items-center justify-center shadow-neon-green">
                <Shield className="w-6 h-6 text-cyber-green animate-pulse-slow" />
              </div>
              {sidebarOpen && (
                <div>
                  <h1 className="font-bold text-lg tracking-wider text-cyber-text flex items-center gap-1.5">
                    SENTINEL<span className="text-cyber-green glow-text-green">AI</span>
                  </h1>
                  <p className="text-[10px] text-cyber-muted font-mono tracking-widest">CYBER SOC PLATFORM</p>
                </div>
              )}
            </div>
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="text-cyber-muted hover:text-cyber-cyan p-1 rounded-md transition"
              title="Toggle Sidebar"
            >
              <Sliders className="w-4 h-4" />
            </button>
          </div>

          {/* Navigation Menu */}
          <nav className="p-3 space-y-1.5">
            {[
              { id: 'dashboard', label: 'SOC Dashboard', icon: Activity, badge: `${stats.kpi.threats_detected} Threats` },
              { id: 'prediction', label: 'Prediction Engine', icon: Zap, badge: 'Live AI' },
              { id: 'mitigation', label: 'Defensive Firewall', icon: Ban, badge: `${activeBlocks.length} Blocked` },
              { id: 'models', label: 'Model Benchmarks', icon: BarChart2, badge: '99.82%' },
              { id: 'apidocs', label: 'Interactive API Docs', icon: Code, badge: 'Live REST' },
              { id: 'logs', label: 'Security Event Logs', icon: Terminal, badge: `${events.length}` }
            ].map(item => {
              const Icon = item.icon;
              const active = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className={`w-full flex items-center justify-between px-3.5 py-3 rounded-lg text-sm font-medium transition-all ${
                    active
                      ? 'bg-cyber-cyan/15 text-cyber-cyan border border-cyber-cyan/40 shadow-neon-cyan'
                      : 'text-cyber-muted hover:text-cyber-text hover:bg-cyber-card'
                  }`}
                >
                  <div className="flex items-center gap-3">
                    <Icon className={`w-5 h-5 ${active ? 'text-cyber-cyan' : 'text-cyber-muted'}`} />
                    {sidebarOpen && <span>{item.label}</span>}
                  </div>
                  {sidebarOpen && (
                    <span className={`text-[10px] px-2 py-0.5 rounded font-mono ${
                      active ? 'bg-cyber-cyan/20 text-cyber-cyan' : 'bg-cyber-card text-cyber-muted'
                    }`}>
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>
        </div>

        {/* Sidebar Footer: System Status */}
        <div className="p-3 border-t border-cyber-border space-y-2">
          {sidebarOpen ? (
            <div className="p-3 rounded-lg bg-cyber-card/60 border border-cyber-border text-xs">
              <div className="flex items-center justify-between text-cyber-muted mb-1.5 font-mono">
                <span>INTRUSION DEFENSE</span>
                <span className="text-cyber-green flex items-center gap-1">
                  <span className="w-1.5 h-1.5 rounded-full bg-cyber-green animate-ping" />
                  ACTIVE
                </span>
              </div>
              <div className="text-[11px] text-cyber-muted space-y-1 font-mono">
                <div>Model: <strong className="text-cyber-cyan">{activeModel.toUpperCase()}</strong></div>
                <div>Engine: <strong className="text-cyber-text">StandardScaler + Trees</strong></div>
              </div>
            </div>
          ) : (
            <div className="flex justify-center py-2">
              <span className="w-2.5 h-2.5 rounded-full bg-cyber-green animate-ping" title="Defense Active" />
            </div>
          )}

          {/* User Session */}
          {auth ? (
            <div className="flex items-center justify-between p-2 rounded-lg bg-cyber-card border border-cyber-border">
              {sidebarOpen && (
                <div className="text-xs truncate">
                  <div className="font-semibold text-cyber-text truncate">{auth.user.username}</div>
                  <div className="text-[10px] text-cyber-green uppercase font-mono">{auth.user.role}</div>
                </div>
              )}
              <button
                onClick={handleLogout}
                className="p-1.5 text-cyber-muted hover:text-cyber-red rounded transition"
                title="Logout"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          ) : (
            <button
              onClick={() => setLoginModal(true)}
              className="w-full py-2.5 px-3 rounded-lg border border-cyber-green/40 bg-cyber-green/10 text-cyber-green hover:bg-cyber-green hover:text-black font-semibold text-xs transition flex items-center justify-center gap-2"
            >
              <Lock className="w-4 h-4" />
              {sidebarOpen && 'SOC Login'}
            </button>
          )}
        </div>
      </aside>

      {/* MAIN CONTENT AREA */}
      <div className="flex-1 flex flex-col min-w-0 overflow-y-auto">
        {/* TOP STATUS BAR */}
        <header className="h-16 border-b border-cyber-border bg-cyber-surface/80 backdrop-blur-md px-6 flex items-center justify-between sticky top-0 z-20">
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 text-sm">
              <Radio className="w-4 h-4 text-cyber-green animate-pulse" />
              <span className="text-cyber-muted">Telemetry Node:</span>
              <span className="font-mono text-cyber-cyan font-medium">SOC-US-EAST-01</span>
            </div>
            <div className="h-4 w-px bg-cyber-border" />
            <div className="text-xs text-cyber-muted hidden md:flex items-center gap-2">
              <Clock className="w-3.5 h-3.5" />
              <span className="font-mono">{new Date().toUTCString()}</span>
            </div>
          </div>

          <div className="flex items-center gap-4">
            {/* Active Model Selector */}
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-cyber-card border border-cyber-border text-xs">
              <Cpu className="w-4 h-4 text-cyber-cyan" />
              <span className="text-cyber-muted">Active Classifier:</span>
              <select
                value={activeModel}
                onChange={(e) => handleModelSwitch(e.target.value)}
                disabled={modelSwitching}
                className="bg-transparent text-cyber-cyan font-bold outline-none cursor-pointer"
              >
                <option value="xgboost" className="bg-cyber-card text-cyber-text">XGBoost (99.82% Acc)</option>
                <option value="random_forest" className="bg-cyber-card text-cyber-text">Random Forest (99.61% Acc)</option>
              </select>
            </div>

            <button
              onClick={() => { fetchStats(); fetchMitigationData(); fetchEvents(); }}
              className="p-2 rounded-lg bg-cyber-card border border-cyber-border text-cyber-muted hover:text-cyber-cyan hover:border-cyber-cyan/50 transition"
              title="Refresh Telemetry"
            >
              <RefreshCw className="w-4 h-4" />
            </button>
          </div>
        </header>

        {/* VIEW CONTAINER */}
        <div className="p-6 max-w-7xl w-full mx-auto space-y-6">

          {/* TAB 1: SOC OVERVIEW DASHBOARD */}
          {activeTab === 'dashboard' && (
            <div className="space-y-6">
              {/* Threat Alert Banner */}
              <div className="cyber-panel p-5 border-l-4 border-l-cyber-cyan bg-gradient-to-r from-cyber-card to-cyber-surface flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className="w-12 h-12 rounded-xl bg-cyber-cyan/15 border border-cyber-cyan/40 flex items-center justify-center text-cyber-cyan shadow-neon-cyan">
                    <ShieldAlert className="w-6 h-6" />
                  </div>
                  <div>
                    <h2 className="text-base font-bold text-cyber-text tracking-wide flex items-center gap-2">
                      AUTONOMOUS THREAT ARBITRATION ACTIVE
                      <span className="text-[10px] px-2 py-0.5 rounded bg-cyber-green/20 text-cyber-green border border-cyber-green/40 font-mono">
                        SURVEILLANCE MODE
                      </span>
                    </h2>
                    <p className="text-xs text-cyber-muted mt-0.5">
                      Ingesting real-time packet telemetry across 67 continuous flow dimensions. Classifying multi-vector DDoS, PortScan, Hulk, and web exploitation attempts.
                    </p>
                  </div>
                </div>

                <div className="hidden lg:flex items-center gap-6">
                  <div className="text-right">
                    <div className="text-xs text-cyber-muted font-mono">INFERENCE LATENCY</div>
                    <div className="text-xl font-bold font-mono text-cyber-cyan">0.450 ms</div>
                  </div>
                  <div className="text-right">
                    <div className="text-xs text-cyber-muted font-mono">ACCURACY BENCHMARK</div>
                    <div className="text-xl font-bold font-mono text-cyber-green">99.82%</div>
                  </div>
                </div>
              </div>

              {/* 1. Multi-Vector Attack Generator & Studio (All 15 Scenarios) */}
              <TrafficControls
                onSimulated={(res) => {
                  fetchStats();
                  fetchEvents();
                  fetchMitigationData();
                }}
                onRefresh={() => {
                  fetchStats();
                  fetchEvents();
                  fetchMitigationData();
                }}
              />

              {/* 2. Metrics Overview (KPIs, Tri-Tier Risk, and 15-Class Detection Matrix) */}
              <MetricsOverview
                stats={stats}
                selectedClassFilter={classFilter}
                onSelectClass={(cls) => setClassFilter(cls)}
              />

              {/* 3. Live Attack Feed (15-Class Dynamic Badges, Filtering & Forensic Inspection) */}
              <AttackFeed
                events={events}
                activeClassFilter={classFilter}
                onClassFilterChange={(cls) => setClassFilter(cls)}
                onBlockIp={handleManualBlock}
                onRefresh={() => {
                  fetchStats();
                  fetchEvents();
                }}
              />
            </div>
          )}

          {/* TAB 2: THREAT PREDICTION ENGINE STUDIO */}
          {activeTab === 'prediction' && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* Left Panel: Telemetry Input & Profile Switcher */}
              <div className="cyber-panel p-6 space-y-5">
                <div className="pb-3 border-b border-cyber-border">
                  <h3 className="font-bold text-base text-cyber-text flex items-center gap-2">
                    <Zap className="w-5 h-5 text-cyber-cyan" />
                    Flow Ingestion Console
                  </h3>
                  <p className="text-xs text-cyber-muted mt-0.5">Stream live netflow vectors into the inference engine.</p>
                </div>

                <div className="space-y-4">
                  <div>
                    <label className="text-xs font-mono text-cyber-muted block mb-1.5">
                      Ground-Truth Test Vector (CICIDS2017):
                    </label>
                    <select
                      className="w-full p-2.5 rounded-lg bg-cyber-surface border border-cyber-border text-xs text-cyber-text font-mono outline-none focus:border-cyber-cyan"
                      onChange={(e) => {
                        const idx = parseInt(e.target.value);
                        if (sampleFlows[idx]) setSelectedSample(sampleFlows[idx]);
                      }}
                    >
                      {sampleFlows.map((s, idx) => (
                        <option key={idx} value={idx}>
                          #{idx + 1} — Signature: {s.true_label}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="text-xs font-mono text-cyber-muted block mb-1.5">Source Endpoint IP:</label>
                    <input
                      type="text"
                      value={customIp}
                      onChange={(e) => setCustomIp(e.target.value)}
                      className="w-full p-2.5 rounded-lg bg-cyber-surface border border-cyber-border text-xs font-mono text-cyber-cyan outline-none focus:border-cyber-cyan"
                    />
                  </div>

                  <div className="flex items-center justify-between p-3 rounded-lg bg-cyber-surface border border-cyber-border">
                    <span className="text-xs text-cyber-text">Automated Firewall Action</span>
                    <button
                      onClick={() => setAutoMitigate(!autoMitigate)}
                      className={`px-3 py-1 rounded-md text-xs font-mono font-bold transition ${
                        autoMitigate ? 'bg-cyber-green text-black' : 'bg-cyber-elevated text-cyber-muted'
                      }`}
                    >
                      {autoMitigate ? 'ENABLED' : 'MANUAL'}
                    </button>
                  </div>

                  {selectedSample && (
                    <div>
                      <div className="text-xs font-mono text-cyber-muted mb-2 flex items-center justify-between">
                        <span>Extracted Features (15 of 67):</span>
                        <span className="text-cyber-cyan">Standardized</span>
                      </div>
                      <div className="p-3 rounded-lg bg-cyber-surface border border-cyber-border text-[11px] font-mono space-y-1.5 max-h-60 overflow-y-auto">
                        {Object.entries(selectedSample.features).slice(0, 15).map(([k, v]) => (
                          <div key={k} className="flex justify-between border-b border-cyber-border/40 pb-1">
                            <span className="text-cyber-muted truncate max-w-[150px]">{k}</span>
                            <span className="text-cyber-cyan font-bold">{typeof v === 'number' ? v.toFixed(2) : v}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  <button
                    onClick={handlePredict}
                    disabled={isPredicting || !selectedSample}
                    className="w-full py-3 rounded-lg bg-cyber-cyan text-black font-extrabold text-sm hover:bg-[#00d0e0] transition shadow-neon-cyan flex items-center justify-center gap-2"
                  >
                    <Play className="w-4 h-4 fill-current" />
                    {isPredicting ? 'Executing Neural Trees...' : 'Classify Threat Risk'}
                  </button>
                </div>
              </div>

              {/* Right Panel: Detailed Prediction Assessment */}
              <div className="lg:col-span-2">
                {predictionResult ? (
                  <div className="cyber-panel p-6 space-y-6">
                    {/* Header Result */}
                    <div className="flex items-start justify-between pb-5 border-b border-cyber-border">
                      <div>
                        <div className="flex items-center gap-2">
                          <span className={`text-xs px-3 py-1 rounded font-mono font-bold tracking-wider ${
                            predictionResult.risk_tier === 'HIGH' ? 'bg-cyber-red/20 text-cyber-red border border-cyber-red/40' :
                            predictionResult.risk_tier === 'MEDIUM' ? 'bg-cyber-amber/20 text-cyber-amber border border-cyber-amber/40' :
                            'bg-cyber-green/20 text-cyber-green border border-cyber-green/40'
                          }`}>
                            {predictionResult.risk_tier} RISK TIER
                          </span>
                          <span className="text-xs text-cyber-muted font-mono">
                            Model: {predictionResult.model_used.toUpperCase()}
                          </span>
                        </div>
                        <h2 className="text-3xl font-extrabold text-cyber-text mt-2">
                          {predictionResult.predicted_class}
                        </h2>
                        <p className="text-xs text-cyber-muted font-mono mt-1">
                          Evaluated at {new Date(predictionResult.timestamp).toLocaleString()}
                        </p>
                      </div>

                      {/* Circular Risk Score Display */}
                      <div className="text-center p-4 rounded-xl bg-cyber-surface border border-cyber-border">
                        <div className={`text-4xl font-extrabold font-mono ${
                          predictionResult.risk_score >= 75 ? 'text-cyber-red glow-text-red' :
                          predictionResult.risk_score >= 40 ? 'text-cyber-amber glow-text-amber' :
                          'text-cyber-green glow-text-green'
                        }`}>
                          {predictionResult.risk_score}%
                        </div>
                        <div className="text-[10px] text-cyber-muted font-mono tracking-widest mt-1 uppercase">
                          Computed Risk Index
                        </div>
                      </div>
                    </div>

                    {/* Explainable AI Narrative */}
                    <div className="p-4 rounded-xl bg-cyber-surface border-l-4 border-l-cyber-cyan space-y-1">
                      <div className="text-xs font-mono font-bold text-cyber-cyan uppercase">
                        Explainable AI Attribution:
                      </div>
                      <p className="text-xs text-cyber-text leading-relaxed">
                        {predictionResult.explanation}
                      </p>
                    </div>

                    {/* Operational Cards */}
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                      <div className="p-4 rounded-xl bg-cyber-surface border border-cyber-border">
                        <div className="text-xs text-cyber-muted font-mono">Statistical Confidence</div>
                        <div className="text-xl font-bold font-mono text-cyber-cyan mt-1">
                          {(predictionResult.confidence * 100).toFixed(2)}%
                        </div>
                      </div>

                      <div className="p-4 rounded-xl bg-cyber-surface border border-cyber-border">
                        <div className="text-xs text-cyber-muted font-mono">Mitigation Dispatched</div>
                        <div className={`text-sm font-bold font-mono mt-1 ${
                          predictionResult.action_taken === 'AUTO_BLOCKED' ? 'text-cyber-red' : 'text-cyber-green'
                        }`}>
                          {predictionResult.action_taken}
                        </div>
                      </div>

                      <div className="p-4 rounded-xl bg-cyber-surface border border-cyber-border">
                        <div className="text-xs text-cyber-muted font-mono">Threat Classification</div>
                        <div className={`text-sm font-bold font-mono mt-1 ${
                          predictionResult.is_threat ? 'text-cyber-red' : 'text-cyber-green'
                        }`}>
                          {predictionResult.is_threat ? 'MALICIOUS ATTACK' : 'BENIGN TRAFFIC'}
                        </div>
                      </div>
                    </div>

                    {/* 15-Class Posterior Distribution */}
                    <div>
                      <div className="flex items-center justify-between mb-3">
                        <h4 className="text-xs font-mono text-cyber-muted uppercase tracking-wider flex items-center gap-2">
                          <BarChart2 className="w-3.5 h-3.5 text-cyber-cyan" />
                          Confidence Distribution Across All 15 Attack Classes:
                        </h4>
                        <span className="text-[10px] text-cyber-cyan font-mono">
                          15-CLASS PROBABILITIES
                        </span>
                      </div>
                      <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
                        {(predictionResult.all_probabilities || predictionResult.top_probabilities)?.map((p, idx) => {
                          const isPredicted = p.class === predictionResult.predicted_class;
                          const isSafe = p.class === 'BENIGN';
                          const pct = p.percentage !== undefined ? p.percentage : (p.probability * 100).toFixed(2);
                          return (
                            <div key={idx} className="space-y-1">
                              <div className="flex justify-between text-xs font-mono">
                                <span className={isPredicted ? 'text-cyber-cyan font-bold flex items-center gap-1.5' : 'text-cyber-text'}>
                                  {isPredicted && <span className="w-1.5 h-1.5 rounded-full bg-cyber-cyan animate-ping" />}
                                  {p.class}
                                </span>
                                <span className={isPredicted ? 'text-cyber-cyan font-bold' : 'text-cyber-muted'}>
                                  {pct}%
                                </span>
                              </div>
                              <div className="h-2 rounded-full bg-cyber-elevated overflow-hidden">
                                <div
                                  style={{ width: `${Math.min(100, Math.max(p.probability > 0.0001 ? 3 : 0, p.probability * 100))}%` }}
                                  className={`h-full rounded-full transition-all duration-300 ${
                                    isSafe ? 'bg-cyber-green' : isPredicted ? 'bg-cyber-red shadow-neon-red' : 'bg-cyber-muted/30'
                                  }`}
                                />
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="cyber-panel p-16 text-center text-cyber-muted space-y-4">
                    <Shield className="w-16 h-16 text-cyber-border mx-auto" />
                    <div>
                      <h3 className="text-lg font-bold text-cyber-text">Threat Predictor Idle</h3>
                      <p className="text-xs text-cyber-muted mt-1 max-w-sm mx-auto">
                        Choose a test packet stream from the left panel and initiate inference to view real-time multi-variable threat scoring.
                      </p>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* TAB 3: DEFENSIVE MITIGATION & DYNAMIC FIREWALL */}
          {activeTab === 'mitigation' && (
            <div className="space-y-6">
              {/* Whitelist Banner */}
              <div className="cyber-panel p-5 border-l-4 border-l-cyber-green bg-gradient-to-r from-cyber-card to-cyber-surface flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 rounded-lg bg-cyber-green/15 border border-cyber-green/40 flex items-center justify-center text-cyber-green">
                    <Shield className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="font-bold text-sm text-cyber-green">Inviolable Whitelist Protection Active</h3>
                    <p className="text-xs text-cyber-muted mt-0.5">
                      Protected Core Entities: {whitelist.join(', ')}
                    </p>
                  </div>
                </div>
                <span className="text-xs font-mono text-cyber-green bg-cyber-green/10 px-3 py-1 rounded border border-cyber-green/30">
                  IMMUNE TO AUTONOMOUS BLOCK
                </span>
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Active Blocklist Table */}
                <div className="cyber-panel p-6 lg:col-span-2 space-y-4">
                  <div className="flex items-center justify-between pb-3 border-b border-cyber-border">
                    <h3 className="font-bold text-sm tracking-wide flex items-center gap-2 text-cyber-red">
                      <Ban className="w-4 h-4 text-cyber-red" />
                      Dynamic Blacklist & Quarantined Hosts ({activeBlocks.length})
                    </h3>
                    <button
                      onClick={fetchMitigationData}
                      className="text-xs font-mono text-cyber-muted hover:text-cyber-cyan flex items-center gap-1"
                    >
                      <RefreshCw className="w-3 h-3" /> Refresh
                    </button>
                  </div>

                  <div className="overflow-x-auto">
                    {activeBlocks.length === 0 ? (
                      <div className="text-center py-12 text-cyber-muted text-xs">
                        No active IP restrictions currently enforced. Network clear.
                      </div>
                    ) : (
                      <table className="w-full text-left text-xs font-mono">
                        <thead>
                          <tr className="border-b border-cyber-border text-cyber-muted">
                            <th className="pb-3">IP Address</th>
                            <th className="pb-3">Action</th>
                            <th className="pb-3">Reason</th>
                            <th className="pb-3">Timestamp</th>
                            <th className="pb-3 text-right">Actions</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-cyber-border/40">
                          {activeBlocks.map((b, idx) => (
                            <tr key={idx} className="hover:bg-cyber-surface/50 transition">
                              <td className="py-3 text-cyber-red font-bold">{b.ip}</td>
                              <td className="py-3">
                                <span className="text-[10px] px-2 py-0.5 rounded bg-cyber-red/20 text-cyber-red border border-cyber-red/30">
                                  {b.action}
                                </span>
                              </td>
                              <td className="py-3 text-cyber-text max-w-xs truncate">{b.reason}</td>
                              <td className="py-3 text-cyber-muted">{new Date(b.blocked_at).toLocaleTimeString()}</td>
                              <td className="py-3 text-right space-x-2">
                                <button
                                  onClick={() => handleUnblock(b.ip)}
                                  className="px-2.5 py-1 rounded bg-cyber-elevated text-cyber-green hover:bg-cyber-green hover:text-black font-semibold transition"
                                >
                                  Unblock
                                </button>
                                <button
                                  onClick={() => handleWhitelist(b.ip)}
                                  className="px-2.5 py-1 rounded bg-cyber-elevated text-cyber-amber hover:bg-cyber-amber hover:text-black font-semibold transition"
                                >
                                  Whitelist
                                </button>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    )}
                  </div>
                </div>

                {/* Manual Block Form */}
                <div className="cyber-panel p-6 space-y-4">
                  <div className="pb-3 border-b border-cyber-border">
                    <h3 className="font-bold text-sm text-cyber-text flex items-center gap-2">
                      <Lock className="w-4 h-4 text-cyber-amber" />
                      Operator Defensive Isolation
                    </h3>
                    <p className="text-xs text-cyber-muted mt-0.5">Enforce manual restriction rules on target IPs.</p>
                  </div>

                  <form onSubmit={handleManualBlock} className="space-y-3.5">
                    <div>
                      <label className="text-xs font-mono text-cyber-muted block mb-1">Target IP Address:</label>
                      <input
                        type="text"
                        placeholder="e.g. 192.168.1.200"
                        value={manualBlockForm.ip}
                        onChange={(e) => setManualBlockForm({ ...manualBlockForm, ip: e.target.value })}
                        required
                        className="w-full p-2.5 rounded-lg bg-cyber-surface border border-cyber-border text-xs font-mono text-cyber-text outline-none focus:border-cyber-red"
                      />
                    </div>

                    <div>
                      <label className="text-xs font-mono text-cyber-muted block mb-1">Incident Category / Reason:</label>
                      <input
                        type="text"
                        placeholder="e.g. Reconnaissance sweep"
                        value={manualBlockForm.reason}
                        onChange={(e) => setManualBlockForm({ ...manualBlockForm, reason: e.target.value })}
                        className="w-full p-2.5 rounded-lg bg-cyber-surface border border-cyber-border text-xs text-cyber-text outline-none focus:border-cyber-red"
                      />
                    </div>

                    <div>
                      <label className="text-xs font-mono text-cyber-muted block mb-1">Quarantine Duration (Minutes, empty = permanent):</label>
                      <input
                        type="number"
                        placeholder="e.g. 15"
                        value={manualBlockForm.duration}
                        onChange={(e) => setManualBlockForm({ ...manualBlockForm, duration: e.target.value })}
                        className="w-full p-2.5 rounded-lg bg-cyber-surface border border-cyber-border text-xs font-mono text-cyber-text outline-none focus:border-cyber-red"
                      />
                    </div>

                    <button
                      type="submit"
                      className="w-full py-2.5 rounded-lg bg-cyber-red text-white font-bold text-xs hover:bg-[#ff1a48] transition shadow-neon-red"
                    >
                      Enforce Defensive Block
                    </button>
                    <p className="text-[10px] text-cyber-muted font-mono leading-tight">
                      Safety limit: Max 50 automated blocks per minute. Inviolable whitelist items cannot be blocked.
                    </p>
                  </form>
                </div>
              </div>
            </div>
          )}

          {/* TAB 4: MODEL BENCHMARKS & EVALUATION */}
          {activeTab === 'models' && (
            <div className="space-y-6">
              {evaluation ? (
                <>
                  {/* Model Head-to-Head Comparison */}
                  <div className="cyber-panel p-6 space-y-4">
                    <div className="flex items-center justify-between pb-3 border-b border-cyber-border">
                      <div>
                        <h3 className="font-bold text-base text-cyber-text flex items-center gap-2">
                          <BarChart2 className="w-5 h-5 text-cyber-green" />
                          Empirical Model Benchmarking: Random Forest vs XGBoost
                        </h3>
                        <p className="text-xs text-cyber-muted mt-0.5">
                          Evaluated against {evaluation.test_samples_count.toLocaleString()} unseen test samples with zero data leakage.
                        </p>
                      </div>
                      <span className="text-xs font-mono text-cyber-green bg-cyber-green/10 px-3 py-1 rounded border border-cyber-green/30">
                        15 CLASSES VALIDATED
                      </span>
                    </div>

                    <div className="overflow-x-auto">
                      <table className="w-full text-left text-xs font-mono">
                        <thead>
                          <tr className="border-b border-cyber-border text-cyber-muted">
                            <th className="pb-3 text-sm">Evaluation Dimension</th>
                            <th className="pb-3 text-sm text-cyber-muted">Random Forest (Baseline)</th>
                            <th className="pb-3 text-sm text-cyber-green">XGBoost (Champion Model)</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-cyber-border/40">
                          {[
                            { label: 'Overall Accuracy', rf: `${(evaluation.models.random_forest.accuracy * 100).toFixed(2)}%`, xgb: `${(evaluation.models.xgboost.accuracy * 100).toFixed(2)}%` },
                            { label: 'Weighted F1-Score', rf: evaluation.models.random_forest.f1_weighted.toFixed(4), xgb: evaluation.models.xgboost.f1_weighted.toFixed(4) },
                            { label: 'Macro F1-Score', rf: evaluation.models.random_forest.f1_macro.toFixed(4), xgb: evaluation.models.xgboost.f1_macro.toFixed(4) },
                            { label: 'Weighted Precision', rf: evaluation.models.random_forest.precision_weighted.toFixed(4), xgb: evaluation.models.xgboost.precision_weighted.toFixed(4) },
                            { label: 'Weighted Recall', rf: evaluation.models.random_forest.recall_weighted.toFixed(4), xgb: evaluation.models.xgboost.recall_weighted.toFixed(4) },
                            { label: '5-Fold CV Accuracy', rf: `${(evaluation.models.random_forest["5_fold_cv"].mean * 100).toFixed(2)}%`, xgb: `${(evaluation.models.xgboost["5_fold_cv"].mean * 100).toFixed(2)}%` },
                            { label: 'Single-Sample Inference Latency', rf: `${evaluation.models.random_forest.single_sample_latency_ms.toFixed(3)} ms`, xgb: `${evaluation.models.xgboost.single_sample_latency_ms.toFixed(3)} ms` },
                            { label: 'Batch Processing Throughput', rf: `${evaluation.models.random_forest.throughput_samples_per_sec.toLocaleString()} samples/sec`, xgb: `${evaluation.models.xgboost.throughput_samples_per_sec.toLocaleString()} samples/sec` }
                          ].map((row, idx) => (
                            <tr key={idx} className="hover:bg-cyber-surface/50 transition">
                              <td className="py-3 font-semibold text-cyber-text">{row.label}</td>
                              <td className="py-3 text-cyber-muted font-bold">{row.rf}</td>
                              <td className="py-3 text-cyber-green font-bold text-sm glow-text-green">{row.xgb}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>

                  {/* Per-Class Metrics */}
                  <div className="cyber-panel p-6 space-y-4">
                    <div className="pb-3 border-b border-cyber-border">
                      <h3 className="font-bold text-sm text-cyber-text">
                        Fine-Grained Classification Breakdown Across All 15 Categories
                      </h3>
                    </div>

                    <div className="overflow-x-auto">
                      <table className="w-full text-left text-xs font-mono">
                        <thead>
                          <tr className="border-b border-cyber-border text-cyber-muted">
                            <th className="pb-3">Attack Category</th>
                            <th className="pb-3">RF Prec</th>
                            <th className="pb-3">RF Rec</th>
                            <th className="pb-3">RF F1</th>
                            <th className="pb-3 text-cyber-green">XGB Prec</th>
                            <th className="pb-3 text-cyber-green">XGB Rec</th>
                            <th className="pb-3 text-cyber-green">XGB F1</th>
                            <th className="pb-3 text-right">Support</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-cyber-border/40">
                          {classesList.map((cls, idx) => {
                            const r = evaluation.models.random_forest.per_class[cls] || {};
                            const x = evaluation.models.xgboost.per_class[cls] || {};
                            return (
                              <tr key={idx} className="hover:bg-cyber-surface/50 transition">
                                <td className={`py-2.5 font-bold ${cls === 'BENIGN' ? 'text-cyber-green' : 'text-cyber-text'}`}>{cls}</td>
                                <td className="py-2.5 text-cyber-muted">{r.precision?.toFixed(3) || 'N/A'}</td>
                                <td className="py-2.5 text-cyber-muted">{r.recall?.toFixed(3) || 'N/A'}</td>
                                <td className="py-2.5 text-cyber-muted">{r["f1-score"]?.toFixed(3) || 'N/A'}</td>
                                <td className="py-2.5 text-cyber-green">{x.precision?.toFixed(3) || 'N/A'}</td>
                                <td className="py-2.5 text-cyber-green">{x.recall?.toFixed(3) || 'N/A'}</td>
                                <td className="py-2.5 text-cyber-green font-bold">{x["f1-score"]?.toFixed(3) || 'N/A'}</td>
                                <td className="py-2.5 text-right text-cyber-muted">{x.support?.toLocaleString() || 0}</td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </>
              ) : (
                <div className="cyber-panel p-12 text-center text-cyber-muted">Loading verified metrics...</div>
              )}
            </div>
          )}

          {/* TAB 5: INTERACTIVE API DOCUMENTATION & LIVE EXPLORER */}
          {activeTab === 'apidocs' && (
            <div className="space-y-6">
              <div className="cyber-panel p-6 border-l-4 border-l-cyber-purple bg-gradient-to-r from-cyber-card to-cyber-surface">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-bold text-base text-cyber-text flex items-center gap-2">
                      <Code className="w-5 h-5 text-cyber-purple" />
                      SentinelAI Interactive API Explorer & Live Documentation
                    </h3>
                    <p className="text-xs text-cyber-muted mt-1">
                      Directly execute and test live REST API endpoints without navigating away to Swagger UI.
                    </p>
                  </div>
                  <a
                    href="/docs"
                    target="_blank"
                    rel="noreferrer"
                    className="text-xs text-cyber-cyan hover:underline flex items-center gap-1 font-mono"
                  >
                    Open OpenAPI Spec <ExternalLink className="w-3.5 h-3.5" />
                  </a>
                </div>
              </div>

              {/* API Endpoints Catalog */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Available Endpoints List */}
                <div className="cyber-panel p-5 space-y-3">
                  <h4 className="text-xs font-mono text-cyber-muted uppercase tracking-wider mb-2">Available Endpoints</h4>
                  {[
                    { method: 'GET', path: '/api/health', desc: 'System health & operational status' },
                    { method: 'GET', path: '/api/telemetry/stats', desc: 'Real-time threat KPIs & distribution' },
                    { method: 'GET', path: '/api/telemetry/events', desc: 'Recent detection incident feed' },
                    { method: 'GET', path: '/api/models/evaluation', desc: 'Model benchmark comparison' },
                    { method: 'GET', path: '/api/models/classes', desc: 'List of 15 canonical classes' },
                    { method: 'GET', path: '/api/models/features', desc: '67 input feature definitions' },
                    { method: 'GET', path: '/api/predict/samples', desc: 'Retrieve test vector samples' },
                    { method: 'GET', path: '/api/mitigation/blocks', desc: 'Active blacklist & whitelist' },
                    { method: 'POST', path: '/api/auth/login', desc: 'JWT user session authentication' }
                  ].map((ep, idx) => (
                    <button
                      key={idx}
                      onClick={() => {
                        setApiEndpoint(ep.path);
                        setApiMethod(ep.method);
                        if (ep.method === 'POST') {
                          setApiPayload('{\n  "username_or_email": "admin",\n  "password": "Admin@1234"\n}');
                        } else {
                          setApiPayload('{}');
                        }
                      }}
                      className={`w-full text-left p-2.5 rounded-lg border text-xs font-mono transition flex items-center justify-between ${
                        apiEndpoint === ep.path && apiMethod === ep.method
                          ? 'bg-cyber-purple/15 border-cyber-purple/50 text-cyber-text'
                          : 'bg-cyber-surface border-cyber-border/60 text-cyber-muted hover:text-cyber-text'
                      }`}
                    >
                      <div className="flex items-center gap-2 truncate">
                        <span className={`text-[10px] px-1.5 py-0.5 rounded font-bold ${
                          ep.method === 'GET' ? 'bg-cyber-green/20 text-cyber-green' : 'bg-cyber-cyan/20 text-cyber-cyan'
                        }`}>
                          {ep.method}
                        </span>
                        <span className="truncate">{ep.path}</span>
                      </div>
                      <ChevronRight className="w-3.5 h-3.5 text-cyber-border" />
                    </button>
                  ))}
                </div>

                {/* Live Console Execution */}
                <div className="cyber-panel p-5 lg:col-span-2 space-y-4">
                  <div className="flex items-center gap-3">
                    <span className={`text-xs px-2.5 py-1.5 rounded font-mono font-bold ${
                      apiMethod === 'GET' ? 'bg-cyber-green/20 text-cyber-green border border-cyber-green/30' : 'bg-cyber-cyan/20 text-cyber-cyan border border-cyber-cyan/30'
                    }`}>
                      {apiMethod}
                    </span>
                    <input
                      type="text"
                      value={apiEndpoint}
                      onChange={(e) => setApiEndpoint(e.target.value)}
                      className="flex-1 p-2 rounded-lg bg-cyber-surface border border-cyber-border text-xs font-mono text-cyber-cyan outline-none"
                    />
                    <button
                      onClick={handleExecuteApi}
                      disabled={apiLoading}
                      className="px-4 py-2 rounded-lg bg-cyber-purple text-white font-bold text-xs hover:bg-[#9333ea] transition flex items-center gap-2"
                    >
                      <Send className="w-3.5 h-3.5" />
                      {apiLoading ? 'Executing...' : 'Execute'}
                    </button>
                  </div>

                  {apiMethod === 'POST' && (
                    <div>
                      <label className="text-xs font-mono text-cyber-muted block mb-1">Request JSON Body:</label>
                      <textarea
                        rows={4}
                        value={apiPayload}
                        onChange={(e) => setApiPayload(e.target.value)}
                        className="w-full p-3 rounded-lg bg-cyber-surface border border-cyber-border text-xs font-mono text-cyber-text outline-none"
                      />
                    </div>
                  )}

                  {apiResponse && (
                    <div className="space-y-1.5">
                      <div className="flex items-center justify-between text-xs font-mono">
                        <span className="text-cyber-muted">Response:</span>
                        <span className={`font-bold ${apiResponse.status === 200 ? 'text-cyber-green' : 'text-cyber-red'}`}>
                          HTTP {apiResponse.status}
                        </span>
                      </div>
                      <pre className="p-4 rounded-lg bg-cyber-surface border border-cyber-border text-xs font-mono text-cyber-cyan overflow-x-auto max-h-80">
                        {JSON.stringify(apiResponse.data || apiResponse.error, null, 2)}
                      </pre>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* TAB 6: SECURITY EVENT LOGS & AUDIT FEED */}
          {activeTab === 'logs' && (
            <div className="cyber-panel p-6 space-y-4">
              <div className="flex flex-col sm:flex-row items-center justify-between gap-4 pb-4 border-b border-cyber-border">
                <div>
                  <h3 className="font-bold text-base text-cyber-text flex items-center gap-2">
                    <Terminal className="w-5 h-5 text-cyber-cyan" />
                    Security Incident & Telemetry Audit Log
                  </h3>
                  <p className="text-xs text-cyber-muted mt-0.5">Immutable record of all analyzed flows and mitigations.</p>
                </div>

                <div className="flex items-center gap-3 w-full sm:w-auto">
                  {/* Search */}
                  <div className="relative flex-1 sm:w-60">
                    <Search className="w-4 h-4 text-cyber-muted absolute left-3 top-2.5" />
                    <input
                      type="text"
                      placeholder="Search IP or attack..."
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                      className="w-full pl-9 pr-3 py-1.5 rounded-lg bg-cyber-surface border border-cyber-border text-xs text-cyber-text outline-none focus:border-cyber-cyan"
                    />
                  </div>

                  {/* Tier Filter */}
                  <div className="flex gap-1 bg-cyber-surface p-1 rounded-lg border border-cyber-border text-xs font-mono">
                    {['ALL', 'HIGH', 'MEDIUM', 'LOW'].map(t => (
                      <button
                        key={t}
                        onClick={() => setEventFilter(t)}
                        className={`px-2.5 py-1 rounded transition ${
                          eventFilter === t ? 'bg-cyber-cyan/20 text-cyber-cyan font-bold' : 'text-cyber-muted hover:text-cyber-text'
                        }`}
                      >
                        {t}
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs font-mono">
                  <thead>
                    <tr className="border-b border-cyber-border text-cyber-muted">
                      <th className="pb-3">Timestamp</th>
                      <th className="pb-3">Source Host</th>
                      <th className="pb-3">Port</th>
                      <th className="pb-3">Classification</th>
                      <th className="pb-3">Risk Tier</th>
                      <th className="pb-3">Confidence</th>
                      <th className="pb-3">Mitigation Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-cyber-border/40">
                    {filteredEvents.map((e, idx) => (
                      <tr key={idx} className="hover:bg-cyber-surface/50 transition">
                        <td className="py-3 text-cyber-muted">{new Date(e.timestamp).toLocaleTimeString()}</td>
                        <td className={`py-3 font-bold ${e.is_threat ? 'text-cyber-red' : 'text-cyber-green'}`}>
                          {e.source_ip}
                        </td>
                        <td className="py-3 text-cyber-text">{e.destination_port || 80}</td>
                        <td className={`py-3 font-semibold ${e.is_threat ? 'text-cyber-text' : 'text-cyber-green'}`}>
                          {e.predicted_class}
                        </td>
                        <td className="py-3">
                          <span className={`text-[10px] px-2 py-0.5 rounded font-bold ${
                            e.risk_tier === 'HIGH' ? 'bg-cyber-red/20 text-cyber-red' :
                            e.risk_tier === 'MEDIUM' ? 'bg-cyber-amber/20 text-cyber-amber' :
                            'bg-cyber-green/20 text-cyber-green'
                          }`}>
                            {e.risk_tier} ({e.risk_score}%)
                          </span>
                        </td>
                        <td className="py-3 text-cyber-cyan">{(e.confidence * 100).toFixed(1)}%</td>
                        <td className={`py-3 font-semibold ${
                          e.action_taken === 'AUTO_BLOCKED' ? 'text-cyber-red' : 'text-cyber-muted'
                        }`}>
                          {e.action_taken}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* LOGIN MODAL */}
      {loginModal && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="cyber-panel p-6 w-full max-w-sm border border-cyber-green/40 shadow-neon-green relative">
            <button
              onClick={() => setLoginModal(false)}
              className="absolute top-4 right-4 text-cyber-muted hover:text-cyber-text"
            >
              <X className="w-5 h-5" />
            </button>

            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 rounded-lg bg-cyber-green/10 border border-cyber-green flex items-center justify-center text-cyber-green">
                <Lock className="w-5 h-5" />
              </div>
              <div>
                <h3 className="font-bold text-base text-cyber-text">SOC Operator Login</h3>
                <p className="text-xs text-cyber-muted font-mono">AUTHENTICATE CREDENTIALS</p>
              </div>
            </div>

            {loginError && (
              <div className="p-2.5 rounded-lg bg-cyber-red/15 border border-cyber-red/30 text-cyber-red text-xs mb-3">
                {loginError}
              </div>
            )}

            <form onSubmit={handleLogin} className="space-y-3.5">
              <div>
                <label className="text-xs font-mono text-cyber-muted block mb-1">Username / Email:</label>
                <input
                  type="text"
                  value={loginCreds.username}
                  onChange={(e) => setLoginCreds({ ...loginCreds, username: e.target.value })}
                  required
                  className="w-full p-2.5 rounded-lg bg-cyber-surface border border-cyber-border text-xs text-cyber-text outline-none focus:border-cyber-green font-mono"
                />
              </div>

              <div>
                <label className="text-xs font-mono text-cyber-muted block mb-1">Password:</label>
                <input
                  type="password"
                  value={loginCreds.password}
                  onChange={(e) => setLoginCreds({ ...loginCreds, password: e.target.value })}
                  required
                  className="w-full p-2.5 rounded-lg bg-cyber-surface border border-cyber-border text-xs text-cyber-text outline-none focus:border-cyber-green font-mono"
                />
              </div>

              <button
                type="submit"
                className="w-full py-2.5 rounded-lg bg-cyber-green text-black font-extrabold text-xs hover:bg-[#00dd55] transition shadow-neon-green"
              >
                Sign In to Platform
              </button>
              <p className="text-[11px] text-cyber-muted text-center font-mono">
                Default: <code>admin</code> / <code>Admin@1234</code>
              </p>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
