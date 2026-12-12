# SentinelAI Documentation & Architecture Guide

Welcome to the comprehensive technical documentation for **SentinelAI: Autonomous Predictive Cyber Defense and Threat Mitigation Platform Using Machine Learning**.

---

## 📑 Core Documentation Index

| Document | Purpose & Summary | Link |
| :--- | :--- | :--- |
| **`prd.md`** | **Product Requirements Document:** High-level vision, problem statement, key personas, functional specifications, 15-class threat catalog, and success metrics. | [`prd.md`](file:///d:/major%20project/docs/prd.md) |
| **`architecture.md`** | **System Architecture & Tech Stack:** Complete system flow, Mermaid architecture diagrams, full project folder structure, 67-feature schema, and tech stack choices. | [`architecture.md`](file:///d:/major%20project/docs/architecture.md) |
| **`rules.md`** | **Risk Tiers, Scoring & AI Guardrails:** 3-tier risk logic (Low / Medium / High), mathematical risk formula, live traffic generator specs, libraries, error handling, and AI safety boundaries. | [`rules.md`](file:///d:/major%20project/docs/rules.md) |
| **`phases.md`** | **Implementation Roadmap & Verification:** Completed execution milestones across Authentication, Cyber-SOC UI, Traffic Generator, ML Engine, Defensive Mitigation, and Attack Memory. | [`phases.md`](file:///d:/major%20project/docs/phases.md) |
| **`design.md`** | **UI/UX Design System:** Dark cybersecurity theme (`#0C0D10` / `#121212` background, `#00FF66` Safe, `#FFB800` Warning, `#FF3344` Danger, `#00D4FF` Telemetry), typography tokens, and Tailwind specifications. | [`design.md`](file:///d:/major%20project/docs/design.md) |
| **`memory.md`** | **Attack History & Dynamic Risk Ledger:** Incident data schemas, cumulative IP risk formula with exponential half-life decay, periodic synchronization loops, and REST APIs. | [`memory.md`](file:///d:/major%20project/docs/memory.md) |

---

## 🚀 Key Architectural Concepts

### 1. 15 Ground-Truth Attack Classes (CIC-IDS2017)
The system is trained and evaluated on 2.83M records across all 15 canonical network traffic categories:
1. `BENIGN` — Standard enterprise network traffic
2. `DDoS` — Distributed denial-of-service volumetric floods
3. `PortScan` — Systematic port reconnaissance sweeps
4. `Bot` — Ares botnet C2 beaconing and automated execution
5. `Infiltration` — Post-exploitation lateral penetration & Dropbear backdoor
6. `Web Attack - Brute Force` — Credential stuffing against web authentication
7. `Web Attack - XSS` — Cross-site scripting injection
8. `Web Attack - SQL Injection` — Relational database syntax manipulation
9. `DoS Slowloris` — Web server thread pool starvation via slow headers
10. `DoS SlowHTTPTest` — Slow chunked HTTP POST body exhaustion
11. `DoS Hulk` — Obfuscated, uncacheable HTTP GET requests
12. `DoS GoldenEye` — Multi-threaded keep-alive cache-busting denial of service
13. `FTP-Patator` — Automated dictionary attacks against FTP (Port 21)
14. `SSH-Patator` — Automated dictionary attacks against SSH (Port 22)
15. `Heartbleed` — OpenSSL TLS Heartbeat memory leakage (Port 443)

### 2. Tri-Tier Calibrated Risk Engine
- 🟢 **LOW RISK (0% – 39%):** Standard traffic or minor benign deviation $\rightarrow$ Action: `LOG_AND_MONITOR`.
- 🟠 **MEDIUM RISK (40% – 74%):** Probing, reconnaissance, or low-impact anomalies $\rightarrow$ Action: `QUARANTINE_AND_PROMPT` (soft quarantine with countdown).
- 🔴 **HIGH RISK (75% – 100%):** Volumetric DoS/DDoS, brute force, infiltration, or exploits $\rightarrow$ Action: `AUTONOMOUS_FIREWALL_BLOCK` ($< 5\text{ ms}$ response).

### 3. Dual-Engine Persistence
Supports production **MySQL** persistence with an automatic, zero-configuration transparent fallback to **SQLite** (`backend/data/sentinel_ai.db`).

### 4. Verified Model Benchmarks
- **Random Forest (100 Estimators):** 99.61% Accuracy, 0.9963 Weighted F1.
- **XGBoost (100 Estimators, Champion Model):** 99.82% Accuracy, 0.9981 Weighted F1, 0.450 ms latency, 263,429 samples/sec throughput.

---

## 💻 Quickstart Commands

```powershell
# 1. Start the Unified Platform (Backend API + React SOC Dashboard on Port 8000)
.\venv\Scripts\python.exe run_platform.py

# 2. Access Interfaces:
# - Cyber-SOC Dashboard: http://127.0.0.1:8000
# - Interactive API Docs: http://127.0.0.1:8000/docs
# - Default Credentials:  admin / Admin@1234
```
