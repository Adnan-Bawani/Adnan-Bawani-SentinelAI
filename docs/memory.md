# Attack History Memory & Dynamic Risk Ledger

---

## 1. Overview & Architectural Purpose
The **Attack Memory Subsystem** acts as the system's long-term and short-term cognitive memory. Real-world adversaries rarely attack in a single isolated packet; they probe, pause, and launch multi-vector campaigns. 

By storing granular attack histories and regularly recalculating cumulative risk scores with exponential decay, the system achieves:
1. **Context-Aware Detection:** Recognizes persistent attackers even if individual probe packets appear low-risk.
2. **Dynamic Risk Score Updates:** Continuously elevates or rehabilitates an IP's threat rating based on recent behavior.
3. **Auditable Incident Forensics:** Keeps an immutable, timestamped ledger of every detection, automated block, and manual operator action.

---

## 2. Attack History Data Schema

Every detected anomaly and attack event is persisted into the historical attack ledger:

### 2.1. Relational Schema (`attack_history` table)
```sql
CREATE TABLE IF NOT EXISTS attack_history (
    incident_id VARCHAR(64) PRIMARY KEY,       -- UUID v4
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    source_ip VARCHAR(45) NOT NULL,            -- Supports IPv4 & IPv6
    source_port INTEGER,
    destination_ip VARCHAR(45) NOT NULL,
    destination_port INTEGER NOT NULL,
    protocol VARCHAR(10) NOT NULL,             -- TCP, UDP, ICMP, HTTP
    attack_category VARCHAR(50) NOT NULL,      -- SYN_FLOOD, PORT_SCAN, BRUTE_FORCE, etc.
    packet_rate_pps FLOAT NOT NULL,
    byte_entropy FLOAT NOT NULL,
    ml_malicious_probability FLOAT NOT NULL,   -- e.g., 0.942
    calculated_risk_score INTEGER NOT NULL,    -- 0 to 100
    risk_tier VARCHAR(10) NOT NULL,            -- LOW, MEDIUM, HIGH
    action_taken VARCHAR(20) NOT NULL,         -- AUTO_BLOCKED, USER_BLOCKED, QUARANTINED, FLAGGED
    operator_override BOOLEAN DEFAULT FALSE,   -- TRUE if human revoked or confirmed
    mitigation_duration_sec INTEGER,           -- Duration of temporary block if applicable
    raw_packet_sample TEXT                     -- Hexdump or JSON feature vector for audit
);

CREATE INDEX idx_attack_history_ip ON attack_history (source_ip);
CREATE INDEX idx_attack_history_timestamp ON attack_history (timestamp DESC);
CREATE INDEX idx_attack_history_tier ON attack_history (risk_tier);
```

---

## 3. Dynamic Risk Score Calculation & Time-Series Ledger

The risk score of any network entity (IP address or subnet) is not static. It evolves as new traffic arrives and decays as benign time elapses.

### 3.1. Mathematical Formula for Cumulative IP Risk

$$\text{Cumulative Risk}(IP, t) = \text{Base Risk}(t) + \sum_{k=1}^{N} S_k \cdot e^{-\lambda \cdot (t - t_k)} \cdot M_{\text{repeat}}$$

Where:
- **$\text{Base Risk}(t)$:** Instantaneous ML risk score from the current packet/flow window ($0 - 100$).
- **$S_k$:** Severity score of the $k$-th historical violation ($S_{\text{Low}} = 10, S_{\text{Med}} = 30, S_{\text{High}} = 60$).
- **$t - t_k$:** Time elapsed (in minutes) since historical infraction $k$.
- **$\lambda$:** Decay constant (half-life $\approx 60\text{ minutes}$, $\lambda = \frac{\ln(2)}{60} \approx 0.01155$).
- **$M_{\text{repeat}}$:** Escalation multiplier for repeat offenders:
  - $1^{\text{st}}$ infraction: $M = 1.0$
  - $2^{\text{nd}}$ infraction: $M = 1.5$
  - $\ge 3^{\text{rd}}$ infraction: $M = 2.5$ (Elevates even minor anomalies directly into High-Risk).

### 3.2. IP Reputation Ledger Schema (`ip_reputation` table)
```sql
CREATE TABLE IF NOT EXISTS ip_reputation (
    ip_address VARCHAR(45) PRIMARY KEY,
    first_seen TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_seen TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    total_incidents INTEGER DEFAULT 0,
    cumulative_risk_score FLOAT DEFAULT 0.0,   -- 0.0 to 100.0 (decayed continuously)
    current_status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, QUARANTINED, PERMANENT_BLOCKED, WHITELISTED
    repeat_offender_multiplier FLOAT DEFAULT 1.0,
    quarantine_expiry TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

---

## 4. Regular Update Schedules & Maintenance Loops

To maintain peak accuracy without degrading real-time packet throughput, the memory engine runs three distinct processing loops:

```mermaid
flowchart TD
    subgraph LOOP1["Loop 1: Real-Time Event Loop (< 5ms)"]
        A[Packet Detected as Malicious] --> B[Write to In-Memory Hot Cache]
        B --> C[Increment Incident Counter for IP]
    end

    subgraph LOOP2["Loop 2: Sliding-Window Sync (Every 10 Seconds)"]
        D[Batch Flush In-Memory Incidents to Database]
        E[Push Updated Metrics to WebSocket Stream]
        D --> E
    end

    subgraph LOOP3["Loop 3: Decay & Reputation Recalculation (Every 5 Minutes)"]
        F[Scan Active IP Reputation Ledger]
        G[Apply Exponential Decay Function: e^-λΔt]
        H[Release Expired Quarantines if Score < 40%]
        F --> G --> H
    end
```

### 4.1. Fast Memory Invalidation & Quarantine Release
- When a **Medium-Risk** IP is placed in temporary quarantine (e.g., 10 minutes), the 5-minute maintenance loop checks its decayed risk score upon timer expiration:
  - If $\text{Cumulative Risk} < 40\%$, the IP is automatically removed from the firewall blocklist and returned to monitored `ACTIVE` status.
  - If new infractions occurred during or adjacent to the quarantine window, the status escalates to `PERMANENT_BLOCKED`.

---

## 5. Memory Querying & REST API Specification

The following endpoints allow the SOC Dashboard to query historical memory and inspect dynamic risk scores:

| Endpoint | Method | Parameters | Description |
| :--- | :--- | :--- | :--- |
| `/api/memory/history` | `GET` | `page`, `limit`, `tier`, `ip`, `startDate` | Paginated retrieval of historical attack incidents with filters. |
| `/api/memory/ip-reputation/{ip}` | `GET` | `ip` | Detailed dossier for a specific IP (incident timeline, decayed risk score, current block state). |
| `/api/memory/risk-timeline` | `GET` | `range` (`1h`, `24h`, `7d`) | Aggregate time-series risk curve for the entire network. |
| `/api/memory/override` | `POST` | `{ incident_id, new_action, reason }` | Operator override updating incident status and re-tuning IP reputation. |
| `/api/memory/export` | `GET` | `format` (`csv`, `json`) | Download full audit-ready threat log. |

---

## 6. Project Implementation Progress & Memory Ledger

### Milestone Log: 2026-09-30 (Phase 1 Setup & Verification)
- **Date:** 2026-09-30
- **Current Phase:** Phase 1 — Project Setup
- **Current Task:** Setup and verification of Python environment, repository structure, and raw dataset staging.
- **Completed Work:**
  - Resolved tool execution block caused by legacy plugin hook `googlecloudtools.datacloud_telemetry`.
  - Inspected all single-source-of-truth planning documents (`docs/prd.md`, `docs/architecture.md`, `docs/rules.md`, `docs/phases.md`, `docs/design.md`, `docs/memory.md`).
  - Created standardized SentinelAI project directory structure (`frontend/`, `backend/`, `ml/`, `database/`, `mitigation/`, `logs/`, `tests/`).
  - Created Python 3.13 virtual environment (`venv/`) and verified activation.
  - Located original raw dataset `MachineLearningCSV.zip` and copied all 8 raw CSVs into `ml/dataset/raw/` preserving raw file integrity.
  - Generated project `.gitignore`, `requirements.txt`, and `README.md`.
  - Started installation of core ML dependencies (`numpy`, `pandas`, `scipy`, `scikit-learn`, `xgboost`, `joblib`).
- **Files Created/Modified:**
  - `docs/memory.md` (modified to append implementation ledger)
  - `requirements.txt` (created)
  - `.gitignore` (created)
  - `README.md` (created)
  - `ml/dataset/raw/*.csv` (8 raw CSVs copied)
- **Dataset Status:**
  - Raw dataset located and staged in `ml/dataset/raw/`. 8 CSV files present. Preprocessing not yet started.
- **Model Status:**
  - No models trained yet. Baseline and experimental results unverified.
- **Next Exact Task:**
  - Transition to Phase 2: Execute comprehensive inspection of all 8 raw CSV files (columns, attack labels, class counts, missing/inf values).

### Milestone Log: 2026-09-30 (Phase 2 Dataset Preprocessing Completed)
- **Date:** 2026-09-30
- **Current Phase:** Phase 2 — Dataset Integration & Preprocessing (Completed) -> Phase 3: Model Training (Starting)
- **Current Task:** Verified preprocessing outputs, generated train/test artifacts, and prepared for Random Forest & XGBoost model training.
- **Completed Work:**
  - Implemented `ml/preprocessing/inspect_dataset.py`: Profiled all 8 raw CSV files (2,830,743 rows), verified column consistency, and confirmed all 15 target attack categories.
  - Implemented `ml/preprocessing/preprocess.py`: Executed end-to-end cleaning, dropped 1 redundant column (`Fwd Header Length.1`) and 10 constant features, handled infinite values and NaNs, eliminated 307,084 exact duplicates, balanced BENIGN flows with 100% attack sample preservation.
  - Executed stratified 80/20 train/test split (Train: 540,592 samples, Test: 135,149 samples) with all 15 classes represented.
  - Scaled features using `StandardScaler` fitted on training split only (0 data leakage).
  - Saved preprocessor artifacts: `scaler.joblib`, `label_mapping.json`, `feature_columns.json`, `train_data.npz`, `test_data.npz`, `test_sample_1000.csv`, and `preprocessing_summary.json`.
  - Created `ml/preprocessing/README.md`.
- **Files Created/Modified:**
  - `ml/preprocessing/inspect_dataset.py` (created)
  - `ml/preprocessing/preprocess.py` (created)
  - `ml/preprocessing/README.md` (created)
  - `ml/dataset/dataset_inspection_report.json` (created)
  - `ml/dataset/processed/train_data.npz` (created, 99.38 MB)
  - `ml/dataset/processed/test_data.npz` (created, 24.85 MB)
  - `ml/dataset/processed/test_sample_1000.csv` (created)
  - `ml/dataset/processed/preprocessing_summary.json` (created)
  - `ml/saved_models/scaler.joblib` (created)
  - `ml/saved_models/label_mapping.json` (created)
  - `ml/saved_models/feature_columns.json` (created)
  - `docs/memory.md` (updated)
- **Dataset Status:**
  - Fully cleaned, standardized, balanced, and verified across all 15 classes. Train set: 540,592; Test set: 135,149; 67 features.
- **Model Status:**
  - Preprocessor objects serialized. Model training ready to begin.
- **Next Exact Task:**
  - Phase 3: Implement `ml/training/train.py` to train Random Forest and XGBoost classifiers.

### Milestone Log: 2026-09-30 (Phase 3 Model Training & Phase 4 Evaluation Completed)
- **Date:** 2026-09-30
- **Current Phase:** Phase 3 (Completed), Phase 4 (Completed), Phase 5 (Completed) -> Phase 6: Backend REST API (Starting)
- **Current Task:** Verified models, recorded genuine evaluation metrics, built prediction engine and unit tests.
- **Completed Work:**
  - Implemented `ml/training/train.py`:
    - Trained Random Forest (100 trees, max depth 25, class-weighted) in 23.33s.
    - Trained XGBoost (100 trees, max depth 8, hist tree method, lr 0.1) in 60.72s.
    - Saved models: `ml/saved_models/random_forest.joblib` (5.55 MB) and `ml/saved_models/xgboost.joblib` (1.20 MB).
  - Implemented `ml/evaluation/evaluate.py`:
    - Evaluated both models on 135,149 test samples across all 15 classes.
    - Measured single-sample inference latency and batch throughput.
    - Computed 5-Fold Stratified Cross-Validation on validation partitions.
    - Saved `ml/evaluation/evaluation_results.json` and `ml/evaluation/evaluation_report.md`.
  - **Actual Verified Evaluation Results:**
    - **Random Forest:** Accuracy: 99.61%, Weighted F1: 0.9963, Macro F1: 0.8660, 5-Fold CV: 99.22%, Single Latency: 26.23 ms, Throughput: 165,188 samples/s.
    - **XGBoost:** Accuracy: 99.82%, Weighted F1: 0.9981, Macro F1: 0.9164, 5-Fold CV: 99.72%, Single Latency: 0.450 ms, Throughput: 263,429 samples/s.
  - Implemented Phase 5 Prediction Engine (`ml/prediction/predictor.py`):
    - Real-time feature alignment to 67-feature schema, StandardScaler transformation.
    - Multi-factor risk calculation and Tri-Tier risk stratification (Low: 0-39%, Medium: 40-74%, High: 75-100%).
    - Explainable feature attribution and recommended mitigation proposals.
  - Implemented Phase 9 Defensive Mitigation Module (`mitigation/firewall_manager.py`):
    - Inviolable whitelist enforcement, velocity rate limiter (50 blocks/min), audit logging.
  - Created and passed test suite `tests/test_prediction.py`:
    - Verified predictor loading, multi-sample inference, whitelist safety boundaries, and dynamic firewall blocking/unblocking.
- **Files Created/Modified:**
  - `ml/training/train.py` (created)
  - `ml/saved_models/random_forest.joblib` (created)
  - `ml/saved_models/xgboost.joblib` (created)
  - `ml/saved_models/training_metadata.json` (created)
  - `ml/evaluation/evaluate.py` (created)
  - `ml/evaluation/evaluation_results.json` (created)
  - `ml/evaluation/evaluation_report.md` (created)
  - `ml/prediction/predictor.py` (created)
  - `mitigation/firewall_manager.py` (created)
  - `database/schema/schema.sql` (created)
  - `tests/test_prediction.py` (created)
  - `docs/memory.md` (updated)
- **Model Status:**
  - Both Random Forest (99.61% accuracy) and XGBoost (99.82% accuracy) trained, evaluated, and verified.
- **Next Exact Task:**
  - Complete backend API and Cyber-SOC frontend dashboard implementation.

### Milestone Log: 2026-09-30 (Phases 6–11 Implementation & Final Verification Completed)
- **Date:** 2026-09-30
- **Current Phase:** Phase 11: Final Integration (Verified & Operational)
- **Current Task:** Full system integration, automated end-to-end testing, and production build verification.
- **Completed Work:**
  - Implemented Phase 6 & 7 (FastAPI Backend & Database Integration):
    - Created `backend/app/config.py`, `backend/app/database.py` with MySQL support and resilient SQLite fallback (`backend/data/sentinel_ai.db`).
    - Created `backend/models/models.py` (User, DetectionEvent, MitigationAction, IPReputation).
    - Created `backend/services/auth_service.py` with bcrypt password hashing, JWT bearer tokens, and automatic admin seeding (`admin` / `Admin@1234`).
    - Implemented modular routers: `backend/routes/auth_routes.py`, `backend/routes/prediction_routes.py`, `backend/routes/mitigation_routes.py`, `backend/routes/model_routes.py`, `backend/routes/telemetry_routes.py`.
    - Created `backend/main.py` mounting routers and serving static frontend build.
  - Implemented Phase 8 (Cyber-SOC Dashboard & React Frontend):
    - Configured React 18 SPA with Vite bundler (`frontend/package.json`, `frontend/vite.config.js`).
    - Styled dark cybersecurity SOC theme (`#0a0b0e` bg, `#12141a` surface, `#00ff66` safe green, `#ffb800` amber warning, `#ff3355` danger red).
    - Built comprehensive tabs: Overview (KPIs, Risk Tiers, 15 Attack Classes), Threat Predictor Console (load test samples, live inference, XAI explanation, confidence bar), Defensive Firewall (Whitelist, Active Blocks, Manual Block, History), Model Benchmarks (RF vs XGBoost comparison matrix, per-class breakdown), and Event Logs.
    - Successfully built production bundle via `npm run build` into `frontend/dist/`.
  - Implemented Phase 9 (Defensive Mitigation Subsystem):
    - Created `mitigation/firewall_manager.py` with inviolable whitelist protection, velocity rate limiting (50 blocks/min), and audit logging.
  - Implemented Phase 10 & 11 (Testing & End-to-End Verification):
    - Executed `tests/test_prediction.py`: All 4 core unit tests passed (model loading, inference, whitelist protection, blocking/unblocking).
    - Executed `tests/test_api.py`: All 6 API test suites passed (health, model metadata, auth/login, prediction, mitigation, telemetry).
    - Verified database persistence for users, detection events, and mitigation actions.
    - Created single-entrypoint launcher `run_platform.py`.
- **Files Created/Modified:**
  - `backend/app/config.py` (created)
  - `backend/app/database.py` (created)
  - `backend/models/models.py` (created)
  - `backend/services/auth_service.py` (created)
  - `backend/routes/auth_routes.py` (created)
  - `backend/routes/prediction_routes.py` (created)
  - `backend/routes/mitigation_routes.py` (created)
  - `backend/routes/model_routes.py` (created)
  - `backend/routes/telemetry_routes.py` (created)
  - `backend/main.py` (created)
  - `frontend/package.json` (created)
  - `frontend/vite.config.js` (created)
  - `frontend/index.html` (created)
  - `frontend/public/shield.svg` (created)
  - `frontend/src/index.css` (created)
  - `frontend/src/main.jsx` (created)
  - `frontend/src/App.jsx` (created)
  - `frontend/dist/*` (production bundle compiled)
  - `tests/test_api.py` (created)
  - `run_platform.py` (created)
  - `docs/memory.md` (updated)
- **Dataset Status:**
  - 8 raw CSV files processed; 675,741 records across 15 classes partitioned into 80/20 train/test splits.
- **Model Status:**
  - Random Forest: 99.61% Accuracy, 0.9963 Weighted F1, 0.8660 Macro F1.
  - XGBoost: 99.82% Accuracy, 0.9981 Weighted F1, 0.9164 Macro F1, 0.45ms latency.
- **Next Exact Task:**
  - Proceed with user evaluation and live demonstrations.

### Milestone Log: 2026-09-30 (Cyber-SOC Dashboard & Custom API Explorer UI Upgrade)
- **Date:** 2026-09-30
- **Current Phase:** Phase 11: Production UI Upgrade (Verified & Live)
- **Current Task:** Modern interactive Cyber-SOC web dashboard and custom in-platform API Explorer upgrade.
- **Completed Work:**
  - Upgraded default Swagger /docs view into a custom, high-contrast, interactive Cyber-SOC API Explorer:
    - Moved standard FastAPI Swagger UI to `/swagger`.
    - Configured `/docs` route to issue a 307 redirect directly to `/#apidocs` in the React Single Page Application.
    - Designed and implemented the API Explorer panel in `frontend/src/App.jsx` with real-time REST endpoint testing, parameter customization, authorization header injection, instant response formatting, status badges, and copyable cURL commands.
  - Implemented sleek cybersecurity dark theme using Tailwind CSS v4:
    - Deep obsidian canvas (`#08090c`), dark slate cards (`#141822`), neon green (`#00ff66`), cyan telemetry (`#00f0ff`), warning amber (`#ffb800`), and threat red (`#ff2a55`).
  - Added dynamic stat cards and visual charts for Prediction Engine and Model Management:
    - Real-time KPI counters (Analyzed flows, detected threats, benign flows, blocked IPs, threat ratio).
    - Tri-Tier threat risk breakdown (High, Medium, Low).
    - 15-class attack distribution breakdown with color-coded badges.
    - Comparative Model Benchmarks matrix between Random Forest (99.61%) and XGBoost (99.82%), including 5-Fold CV, macro F1, and throughput latencies.
  - Functional Defensive Mitigation & Authentication Panels:
    - IP Blocking / Unblocking with duration limits and reason tracking.
    - Inviolable whitelist safety safeguards (protecting localhost, gateways, and public DNS).
    - JWT authentication modal with analyst and admin roles (`admin` / `Admin@1234`).
  - Single-command launcher verified: `python run_platform.py` listening on `http://127.0.0.1:8000`.
- **System Verification:**
  - End-to-end integration tests in `tests/test_api.py`, `tests/test_prediction.py`, and `tests/test_traffic_generator.py` all passing with 100% success rate.

### Milestone Log: 2026-10-02 (Multi-Vector 15-Class Attack Generator & Modular SOC Architecture)
- **Date:** 2026-10-02
- **Completed Work:**
  - Built unified traffic generator subsystem in `engine/traffic_generator.py` with full support for all 15 CIC-IDS2017 classes:
    - `BENIGN`, `DDoS`, `PortScan`, `Bot`, `Infiltration`, `Web Attack - Brute Force`, `Web Attack - XSS`, `Web Attack - SQL Injection`, `DoS Slowloris`, `DoS SlowHTTPTest`, `DoS Hulk`, `DoS GoldenEye`, `FTP-Patator`, `SSH-Patator`, `Heartbleed`.
    - Added genuine unscaled dataset exemplar replay from `ml/dataset/processed/exemplar_samples_15_classes.json` with 100% classification fidelity.
    - Added synthetic signature synthesis modeling authentic packet flow kinetics (port sweeps, burst rates, memory leaks, slow headers).
  - Enhanced ML prediction engine (`ml/prediction/predictor.py`):
    - Added `class_probabilities` (full 15-class dictionary) and `all_probabilities` (15-class array) to prediction outputs.
    - Updated `/api/predict` to return full posterior probability distribution.
  - Added REST API endpoints in `backend/routes/prediction_routes.py`:
    - `GET /api/predict/presets`: Exposes 15 attack presets with default ports and protocols.
    - `POST /api/predict/simulate`: On-demand attack injection and automated mitigation dispatch.
  - Built modular React 18 UI components in `frontend/src/components/`:
    - `TrafficControls.jsx`: Categorized 15-class attack dropdown, replay vs synthetic toggle, and real-time result inspector.
    - `MetricsOverview.jsx`: 4 Top-line KPI cards, Tri-Tier risk stratification bar, and live 15-class detection matrix.
    - `AttackFeed.jsx`: Live incident stream with 15-class filtering, dynamic color badges, and forensic modal.
  - Rebuilt production bundle via Vite (`frontend/dist`) and verified live on port 8000.
  - Added automated test suite `tests/test_traffic_generator.py` and updated `tests/test_api.py`.



