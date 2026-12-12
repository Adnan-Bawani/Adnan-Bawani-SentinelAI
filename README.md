# SentinelAI

**Autonomous Predictive Cyber Defense and Threat Mitigation Platform Using Machine Learning**

SentinelAI is a defensive, software-based Machine Learning and Cybersecurity platform designed to analyze network traffic telemetry, detect and classify known and zero-day cyber threats, estimate threat/risk levels, provide explainable telemetry, and support controlled defensive mitigation.

---

## 1. Project Overview & Characteristics

- **Focus:** Defensive cybersecurity, network traffic anomaly and attack classification, predictive threat mitigation.
- **Scope:** Software-based ML + Cybersecurity (NOT an IoT project, NOT a generic antivirus, NOT an offensive exploit framework).
- **Core Dataset:** CICIDS2017 network intrusion benchmark (8 CSV files spanning multi-vector attacks).
- **ML Classifiers:** Random Forest (baseline robust tree classifier) and XGBoost (optimized gradient boosting classifier).
- **Mitigation Approach:** Controlled defensive actions (quarantine, drop rules, alert feeds, firewall synchronization).

---

## 2. Target Project Architecture

```text
project-root/
│
├── frontend/             # React 18 SPA (Cyber-SOC dashboard: TrafficControls, MetricsOverview, AttackFeed)
│   ├── src/
│   ├── dist/             # Compiled production bundle
│   └── package.json
│
├── backend/              # FastAPI Python backend (Port 8000)
│   ├── app/
│   ├── routes/
│   ├── services/
│   ├── models/
│   ├── data/             # SQLite zero-setup database
│   └── main.py
│
├── engine/               # Multi-Vector Traffic & Attack Simulation Engine
│   └── traffic_generator.py # 15-class dataset replay and synthetic packet synthesis
│
├── ml/                   # Machine Learning pipelines
│   ├── dataset/
│   │   ├── raw/          # Original 8 CICIDS2017 CSV files (2.83M rows)
│   │   └── processed/    # 15-class exemplar samples and train/test splits
│   ├── preprocessing/    # Cleaning, scaling, feature engineering
│   ├── training/         # Model training scripts (RF, XGBoost)
│   ├── evaluation/       # Performance evaluation and metrics (99.82% Accuracy)
│   ├── prediction/       # Real-time inference engine with 15-class probabilities
│   └── saved_models/     # Serialized model (XGBoost, RF), scaler, and schema
│
├── database/             # Persistent data storage & schemas
├── mitigation/           # Controlled defensive mitigation subsystem (Firewall manager)
├── logs/                 # Security logs and application logs
├── tests/                # Automated unit and integration test suites
├── docs/                 # Single source of truth specifications
├── run_platform.py       # Single-entrypoint launcher for backend + frontend
├── requirements.txt      # Python dependencies
└── README.md             # Project documentation
```

---

## 3. Development Phases

1. **Phase 1: Project Setup** *(Active)*: Environment setup, dependencies, structure, docs synchronization.
2. **Phase 2: Dataset Preprocessing**: 8 CSV inspection, cleaning, infinite/NaN handling, feature preparation.
3. **Phase 3: Model Training**: Train Random Forest and XGBoost with hyperparameter tuning.
4. **Phase 4: Model Evaluation**: Accuracy, Precision, Recall, F1, Macro F1, Confusion Matrix, 5-Fold CV.
5. **Phase 5: Prediction Engine**: Inference module applying identical preprocessing to incoming traffic.
6. **Phase 6: Backend REST API**: FastAPI backend connecting prediction engine and event logging.
7. **Phase 7: Database**: MySQL persistence for users, detection events, and IP reputation.
8. **Phase 8: Authentication & Cyber-SOC Dashboard**: React.js SOC dashboard with dark theme.
9. **Phase 9: Defensive Mitigation**: Controlled firewall orchestration and alert routing.
10. **Phase 10: Testing & Verification**: End-to-end integration and security testing.
11. **Phase 11: Final Integration**: Complete frontend-backend-ML-database pipeline verification.
12. **Phase 12: Documentation & Academic Reporting**: Architectural reports, UML diagrams, IEEE references.

---

## 4. Setup Instructions

### Python Virtual Environment

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Dataset

The raw dataset files must be placed in `ml/dataset/raw/`:
- `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv`
- `Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv`
- `Friday-WorkingHours-Morning.pcap_ISCX.csv`
- `Monday-WorkingHours.pcap_ISCX.csv`
- `Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv`
- `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv`
- `Tuesday-WorkingHours.pcap_ISCX.csv`
- `Wednesday-workingHours.pcap_ISCX.csv`
