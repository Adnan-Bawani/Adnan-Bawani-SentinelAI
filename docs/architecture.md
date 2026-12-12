# SentinelAI — System Architecture & Technical Specifications

---

## 1. System Overview & Architecture Diagram

SentinelAI follows a modular, decoupled, event-driven architecture designed for packet feature processing, low-latency machine learning inference, autonomous defensive firewall orchestration, and interactive cybersecurity visualization.

```mermaid
flowchart TD
    subgraph INGESTION["Layer 1: Network Ingestion & Multi-Vector Traffic Generator"]
        TG["Traffic Generator (engine/traffic_generator.py)"]
        EXEMP["Dataset Exemplar Replay (15 CIC-IDS2017 Classes)"]
        SYNTH["Synthetic Signature Kinetics (Port Sweeps, Bursts, Starvation)"]
        TG --> EXEMP
        TG --> SYNTH
    end

    subgraph PREPROCESSING["Layer 2: Standardized Feature Pipeline (67 Features)"]
        VEC["67-Feature Continuous Vector"]
        SCALER["StandardScaler Transformation (ml/saved_models/scaler.joblib)"]
        TG --> VEC --> SCALER
    end

    subgraph INTELLIGENCE["Layer 3: ML Inference & Heuristic Explainability"]
        SCALER --> PRED["Threat Predictor Engine (ml/prediction/predictor.py)"]
        PRED --> XGB["XGBoost Classifier (100 Trees, Hist Method, Champion)"]
        PRED --> RF["Random Forest Classifier (100 Trees, Balanced Weights)"]
        PRED --> EXP["Forensic Attribution & Heuristic Explainability"]
        PRED --> PROBS["15-Class Probability Distribution"]
    end

    subgraph ARBITRATION["Layer 4: Calibrated Tri-Tier Risk Scorer"]
        PRED --> RISK["Composite Risk Scorer: P_ML + Severity + Asset Index"]
        RISK -->|0% - 39%| T1["LOW RISK: Log & Continuous Telemetry"]
        RISK -->|40% - 74%| T2["MEDIUM RISK: Soft Quarantine & Prompt"]
        RISK -->|75% - 100%| T3["HIGH RISK: Instant Autonomous Block (< 5ms)"]
    end

    subgraph MITIGATION["Layer 5: Controlled Defensive Mitigation"]
        T3 --> FWM["Defensive Firewall Manager (mitigation/firewall_manager.py)"]
        T2 --> FWM
        T1 --> FWM
        WL["Inviolable Whitelist (127.0.0.1, Gateways, DNS 8.8.8.8, 1.1.1.1)"]
        VEL["Velocity Rate Limiter (Max 50 blocks / rolling minute)"]
        WL --> FWM
        VEL --> FWM
    end

    subgraph PERSISTENCE["Layer 6: Dual-Engine Database & Memory Ledger"]
        FWM --> DB[(Dual Dialect: MySQL with SQLite Transparent Fallback)]
        RISK --> DB
        DB --> T_USER["users"]
        DB --> T_EVENT["detection_events"]
        DB --> T_MIT["mitigation_actions"]
        DB --> T_REP["ip_reputation (Exponential Half-Life Decay)"]
    end

    subgraph PRESENTATION["Layer 7: Cyber-SOC Dashboard & API Gateway"]
        DB --> API["FastAPI REST Endpoints (Port 8000)"]
        API --> UI["React 18 Single Page Application (frontend/dist)"]
        UI --> C1["TrafficControls.jsx (15-Class Categorized Selector)"]
        UI --> C2["MetricsOverview.jsx (KPIs & 15-Class Matrix)"]
        UI --> C3["AttackFeed.jsx (15-Class Filter & Badges)"]
    end
```

---

## 2. End-to-End System Data Flow

```mermaid
sequenceDiagram
    autonumber
    participant Op as Security Analyst
    participant UI as Cyber-SOC UI (React 18)
    participant API as FastAPI REST Gateway
    participant Gen as Traffic Generator (engine)
    participant ML as ML Inference Engine (XGB/RF)
    participant FW as Defensive Firewall Manager
    participant DB as SQLite / MySQL Database

    Op->>UI: Selects Attack Scenario (e.g. Heartbleed / DoS Slowloris)
    UI->>API: POST /api/predict/simulate { class_name, auto_mitigate: true }
    API->>Gen: generate_flow(class_name, mode="auto")
    Gen-->>API: Returns 67-Feature Flow Vector (Port 443/80, IAT, Bytes, Flags)
    API->>ML: ThreatPredictor.predict(features)
    ML->>ML: StandardScaler transform -> Model predict & predict_proba
    ML-->>API: Returns Class, Confidence, 15-Class Probabilities, Risk Score, Tier
    
    alt Risk Tier == HIGH (Score >= 75%)
        API->>FW: block_ip(source_ip, reason, tier="HIGH", operator="SYSTEM_AUTONOMOUS")
        FW->>FW: Check Inviolable Whitelist & Velocity Rate Limiter
        FW-->>API: Block Confirmed (Status: AUTO_BLOCKED)
    else Risk Tier == MEDIUM (Score 40% - 74%)
        API->>FW: Apply Soft Quarantine / 10-Minute Hold
    else Risk Tier == LOW (Score < 40%)
        API->>API: Telemetry Logged
    end

    API->>DB: Persist DetectionEvent & MitigationAction
    API-->>UI: Return Comprehensive JSON (Class, Probabilities, Action, Explanation)
    UI->>UI: Update MetricsOverview, 15-Class Matrix, and AttackFeed in Real-Time
```

---

## 3. Project Directory Architecture

```text
major project/
│
├── backend/                             # FastAPI Python Backend
│   ├── app/
│   │   ├── config.py                    # Environment settings, secret keys, paths
│   │   └── database.py                  # Dual MySQL/SQLite connection & session management
│   ├── models/
│   │   └── models.py                    # SQLAlchemy ORM: User, DetectionEvent, MitigationAction, IPReputation
│   ├── routes/
│   │   ├── auth_routes.py               # Authentication & JWT tokens (/api/auth)
│   │   ├── mitigation_routes.py         # Block, unblock, whitelist (/api/mitigation)
│   │   ├── model_routes.py              # Empirical benchmarks & hot model switching (/api/models)
│   │   ├── prediction_routes.py         # Prediction, simulation, presets (/api/predict)
│   │   └── telemetry_routes.py          # Real-time KPIs, class distribution (/api/telemetry)
│   ├── services/
│   │   └── auth_service.py              # Bcrypt password hashing, JWT lifecycle, admin seed
│   ├── data/
│   │   └── sentinel_ai.db               # SQLite database file (zero-config local persistence)
│   └── main.py                          # Application entrypoint & static frontend mounting
│
├── engine/                              # Multi-Vector Traffic & Attack Simulation Engine
│   ├── __init__.py
│   └── traffic_generator.py             # 15-class authentic replay & realistic signature synthesis
│
├── frontend/                            # React 18 Cyber-SOC Single Page Application
│   ├── src/
│   │   ├── components/
│   │   │   ├── TrafficControls.jsx      # Categorized 15-class attack selector & simulation controls
│   │   │   ├── MetricsOverview.jsx      # High-level KPIs & live 15-class detection matrix
│   │   │   └── AttackFeed.jsx           # Live event stream with 15-class badges & forensic inspector
│   │   ├── App.jsx                      # Main Cyber-SOC shell, navigation, 6 view modules
│   │   ├── index.css                    # Tailwind CSS tokens, radar animations, neon glowing effects
│   │   └── main.jsx                     # React root DOM bootstrap
│   ├── dist/                            # Production compiled bundle served by FastAPI
│   ├── package.json                     # NPM dependencies (React, Vite, Lucide-react, Tailwind)
│   └── vite.config.js                   # Vite configuration with proxy to port 8000
│
├── ml/                                  # Machine Learning Training, Evaluation & Inference Pipelines
│   ├── dataset/
│   │   ├── raw/                         # 8 genuine CICIDS2017 PCAP-derived CSV files (2.83M rows)
│   │   └── processed/
│   │       ├── exemplar_samples_15_classes.json # Verified raw samples for all 15 classes
│   │       ├── test_sample_1000.csv     # Stratified sample dataset
│   │       ├── train_data.npz           # Serialized training splits (540,592 samples)
│   │       └── test_data.npz            # Serialized test splits (135,149 samples)
│   ├── evaluation/
│   │   ├── evaluate.py                  # Benchmarking script across Accuracy, F1, Latency, CV
│   │   ├── evaluation_report.md         # Full empirical benchmark metrics report
│   │   └── evaluation_results.json      # Structured benchmark data for frontend display
│   ├── prediction/
│   │   └── predictor.py                 # ThreatPredictor with StandardScaler & 15-class probabilities
│   ├── preprocessing/
│   │   ├── inspect_dataset.py           # Multi-file CSV exploratory analysis
│   │   └── preprocess.py                # Data cleaning, deduplication, infinite/NaN handling
│   ├── saved_models/
│   │   ├── feature_columns.json         # 67 continuous flow feature schema
│   │   ├── label_mapping.json           # Canonical 15-class label-to-id bidirectional mapping
│   │   ├── random_forest.joblib         # Serialized 100-tree Random Forest classifier (5.81 MB)
│   │   ├── scaler.joblib                # Fitted StandardScaler artifact
│   │   ├── training_metadata.json       # Training durations, hyperparameters, sample counts
│   │   └── xgboost.joblib               # Serialized gradient boosted classifier (1.25 MB)
│   └── training/
│       └── train.py                     # Multi-threaded training pipeline with balanced weighting
│
├── mitigation/                          # Defensive Firewall Subsystem
│   └── firewall_manager.py              # Inviolable whitelist, velocity limiter, quarantine expiry
│
├── database/                            # Schema definitions
│   └── schema/                          # Relational table specifications
│
├── docs/                                # Technical Documentation & Architectural Specifications
│   ├── README.md                        # Documentation overview & index
│   ├── architecture.md                  # System architecture, data flow, folder structure
│   ├── design.md                        # UI/UX design system & token definitions
│   ├── memory.md                        # Attack memory schema, dynamic risk decay math
│   ├── phases.md                        # Implementation phases & milestone records
│   ├── prd.md                           # Product requirements document
│   └── rules.md                         # Risk rules, AI guardrails, mathematical formulas
│
├── tests/                               # Automated Test Suites
│   ├── test_api.py                      # Integration tests for health, auth, prediction, mitigation
│   ├── test_prediction.py               # Unit tests for ML predictor, scaler, and risk engine
│   └── test_traffic_generator.py        # Unit tests for traffic generator and all 15 classes
│
├── run_platform.py                      # Unified Single-Entrypoint Platform Launcher
├── requirements.txt                     # Python dependencies
└── README.md                            # Repository root documentation
```

---

## 4. The 67-Feature Flow Schema

The ML engine ingests standard statistical network telemetry:
- **Port & Identifiers:** `Destination Port`
- **Flow Kinetics:** `Flow Duration`, `Flow Bytes/s`, `Flow Packets/s`
- **Inter-Arrival Times (IAT):** `Flow IAT Mean`, `Flow IAT Std`, `Flow IAT Max`, `Flow IAT Min`, `Fwd IAT Total`, `Fwd IAT Mean`, `Fwd IAT Std`, `Fwd IAT Max`, `Fwd IAT Min`, `Bwd IAT Total`, `Bwd IAT Mean`, `Bwd IAT Std`, `Bwd IAT Max`, `Bwd IAT Min`
- **Packet Length Distribution:** `Total Fwd Packets`, `Total Backward Packets`, `Total Length of Fwd Packets`, `Total Length of Bwd Packets`, `Fwd Packet Length Max/Min/Mean/Std`, `Bwd Packet Length Max/Min/Mean/Std`, `Min Packet Length`, `Max Packet Length`, `Packet Length Mean/Std/Variance`, `Average Packet Size`
- **TCP Flag Counters:** `FIN Flag Count`, `SYN Flag Count`, `RST Flag Count`, `PSH Flag Count`, `ACK Flag Count`, `URG Flag Count`, `ECE Flag Count`, `Fwd PSH Flags`
- **Header & Segment Characteristics:** `Fwd Header Length`, `Bwd Header Length`, `Fwd Packets/s`, `Bwd Packets/s`, `Avg Fwd Segment Size`, `Avg Bwd Segment Size`, `min_seg_size_forward`, `act_data_pkt_fwd`, `Init_Win_bytes_forward`, `Init_Win_bytes_backward`
- **Subflow Kinetics:** `Subflow Fwd Packets`, `Subflow Fwd Bytes`, `Subflow Bwd Packets`, `Subflow Bwd Bytes`, `Down/Up Ratio`
- **Activity & Idle Windows:** `Active Mean/Std/Max/Min`, `Idle Mean/Std/Max/Min`

---

## 5. Technology Stack & Design Decisions

| Subsystem | Technologies Selected | Design Justification |
| :--- | :--- | :--- |
| **Backend REST API** | Python 3.13, FastAPI, Uvicorn, Pydantic v2 | High-concurrency async I/O, strict schema validation, automatic OpenAPI / Swagger generation. |
| **ML Inference Engine** | XGBoost 2.1, Scikit-Learn 1.5, Joblib, NumPy | Low latency inference ($0.450\text{ ms}$), high throughput ($263,429\text{ samples/s}$), parallelized tree evaluation. |
| **Persistent Storage** | SQLAlchemy 2.0, SQLite (Default), MySQL (Optional) | Transparent SQLite fallback enables zero-setup instant local execution while maintaining production MySQL compatibility. |
| **Defensive Mitigation**| In-Memory Cache, Rate Limiting, Python Logging | Inviolable whitelist safeguards against catastrophic lockouts; velocity rate limiting prevents table saturation. |
| **Frontend UI** | React 18, Vite 5, Tailwind CSS, Lucide Icons | Responsive Cyber-SOC aesthetic, sub-second HMR development, lightweight bundle ($226\text{ KB}$ JS gzip: $63\text{ KB}$). |
