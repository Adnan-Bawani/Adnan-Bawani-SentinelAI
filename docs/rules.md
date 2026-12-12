# SentinelAI — Security Rules, Risk Engine & AI Guardrails

---

## 1. Tri-Tier Threat & Risk Classification Matrix

The system dynamically classifies all incoming network traffic and security events into three deterministic tiers. Actions are governed by the calculated **Risk Score ($0\% - 100\%$)** and the **Malicious Probability ($P \in [0.0, 1.0]$)**.

| Tier | Risk Score Range | Malicious Probability ($P$) | Recommended Mitigation | System Behavior & Mitigation Authority | Operator / Analyst Authority | Notification Urgency |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier 1: Low Risk** | **$0\% \le \text{Score} < 40\%$** | $0.00 \le P < 0.40$ | `LOG_AND_MONITOR` | **No Autonomous Action.** System logs the flow and marks the stream as Normal or Low-Suspicion. | **Full Manual Discretion.** Analyst can inspect flow parameters and click `Block Endpoint` if needed. | **Low** (Green indicator, passive feed log). |
| **Tier 2: Medium Risk** | **$40\% \le \text{Score} < 75\%$** | $0.40 \le P < 0.75$ | `QUARANTINE_AND_PROMPT` | **Soft Temporary Quarantine.** System places IP on temporary hold (e.g. 10 to 60 minutes) with auto-expiry. | **Dual Control:** Analyst can confirm permanent block, clear immediately, or add to whitelist. | **Medium / Warning** (Amber alert, badge highlight). |
| **Tier 3: High Risk** | **$75\% \le \text{Score} \le 100\%$** | $0.75 \le P \le 1.00$ | `AUTONOMOUS_FIREWALL_BLOCK` | **Fully Autonomous Immediate Block.** System automatically injects a firewall DROP rule within $< 5\text{ ms}$, terminating connections. | **Post-Incident Review Only.** Analyst can review telemetry and click `Unblock` with mandatory audit reason. | **Critical / Emergency** (Red pulsing badge, incident ledger entry). |

---

## 2. Risk Score & Threat Probability Calculation Engine

The system does not rely solely on raw model probability. It computes a calibrated, multi-factor composite risk score:

### 2.1. Mathematical Formula

$$\text{Composite Risk} = \min\left(100.0, \; \Big( 0.50 \cdot P_{\text{ML}} + 0.35 \cdot \text{Base Severity} + 0.15 \cdot \text{Asset Criticality} \Big) \times 100\right)$$

Where:
- **$P_{\text{ML}} \in [0.0, 1.0]$:** Statistical confidence probability emitted by the active classifier (XGBoost or Random Forest).
- **$\text{Base Severity} \in [0.0, 1.0]$:** Calibrated severity index based on the predicted attack class:
  - **High-Severity ($0.85$):** `DDoS`, `DoS Hulk`, `Heartbleed`, `Infiltration`, `Web Attack - SQL Injection`.
  - **Medium-Severity ($0.65$):** `DoS GoldenEye`, `PortScan`, `FTP-Patator`, `SSH-Patator`, `DoS Slowloris`, `DoS SlowHTTPTest`, `Bot`, `Web Attack - Brute Force`, `Web Attack - XSS`.
  - **Benign Baseline ($0.00$):** `BENIGN` (scales score strictly $\le 20\%$).
- **$\text{Asset Criticality} \in [0.0, 1.0]$:** Operator-configurable target asset importance (e.g., Public Facing Web = 0.5, Internal Auth Gateway = 0.8, Core Database = 1.0).

---

## 3. 15-Class Threat Catalog & Attack Kinetics

SentinelAI explicitly supports and differentiates all 15 canonical attack classes from the CIC-IDS2017 benchmark:

| Class Name | Target Port | Protocol | Forensic Signature Characteristics |
| :--- | :---: | :---: | :--- |
| **`BENIGN`** | 80 / 443 | TCP | Standard Poisson packet arrival, balanced bidirectional byte exchange. |
| **`DDoS`** | 80 | TCP | High packet velocity ($> 2000\text{ pps}$), low IAT, massive forward packet bursts. |
| **`PortScan`** | Various | TCP | Short flow duration ($< 10\text{ ms}$), 1-2 packets, SYN set, zero ACK completion. |
| **`Bot`** | 8080 | TCP | Ares botnet C2 beaconing, rigid IAT standard deviation, periodic heartbeats. |
| **`Infiltration`** | 443 | TCP | Asymmetric internal payload transfers following Dropbear backdoor installation. |
| **`Web Attack - Brute Force`** | 80 | TCP | Repetitive HTTP POST requests with identical payload lengths and rapid handshakes. |
| **`Web Attack - XSS`** | 80 | TCP | Non-standard forward segment lengths with encoded `<script>` injection tags. |
| **`Web Attack - SQL Injection`** | 80 | TCP | Distinctive SQL token lengths (`UNION`, `SELECT`, `' OR 1=1`), elevated forward length. |
| **`DoS Slowloris`** | 80 | TCP | Enormous flow durations ($> 100\text{ s}$), tiny packet rate ($< 0.1\text{ pps}$), massive idle times. |
| **`DoS SlowHTTPTest`** | 80 | TCP | Chunked POST body starvation keeping server thread worker pools occupied. |
| **`DoS Hulk`** | 80 | TCP | Obfuscated dynamic HTTP GET requests with randomized query strings. |
| **`DoS GoldenEye`** | 80 | TCP | Multi-threaded keep-alive cache-busting denial of service exhausting sockets. |
| **`FTP-Patator`** | 21 | TCP | Automated dictionary attacks against FTP daemon generating 530 error spikes. |
| **`SSH-Patator`** | 22 | TCP | Automated password dictionary against SSH daemon cycling through cipher exchanges. |
| **`Heartbleed`** | 443 | TCP | Asymmetric response leaking up to 64KB unencrypted memory fragments (CVE-2014-0160). |

---

## 4. AI Operational Boundaries & Safety Guardrails

To prevent the autonomous AI defense platform from causing self-inflicted outages, the following guardrails are strictly hardcoded:

### 4.1. Inviolable Whitelist (The "Never Block" List)
Under **no circumstances** may the autonomous engine or manual UI block the following IP addresses:
```python
INVIOLABLE_WHITELIST = {
    "127.0.0.1",        # Localhost Loopback IPv4
    "::1",              # Localhost Loopback IPv6
    "localhost",        # Localhost hostname
    "192.168.1.1",      # Default Local Gateway
    "10.0.0.1",         # Core Subnet Gateway
    "8.8.8.8",          # Google Public DNS Primary
    "8.8.4.4",          # Google Public DNS Secondary
    "1.1.1.1",          # Cloudflare DNS Primary
    "1.0.0.1"           # Cloudflare DNS Secondary
}
```
Any block attempt against these addresses is rejected immediately with a warning logged in `logs/mitigation.log`.

### 4.2. Auto-Block Velocity Limiter
- **Limit:** Maximum **50 blocks within any rolling 60-second window**.
- **Rationale:** Protects against firewall table exhaustion or spoofed denial-of-service where an attacker floods fake source IPs.
- **Fail-Safe:** When the rate limit is exceeded, autonomous execution shifts to alert-only mode, and a critical alert is sounded on the dashboard.

### 4.3. Soft Quarantine Auto-Expiry
- Medium-risk threats can be quarantined for configurable durations (e.g., 10 to 60 minutes).
- When the timer elapses, the `DefensiveFirewallManager` automatically releases the IP back to monitored status without requiring manual operator intervention.

### 4.4. Explainable AI & Full Auditability
- Every prediction generates plain-English forensic explanations breaking down the statistical flow factors that led to the classification.
- All actions (block, unblock, quarantine, whitelist) are recorded in the `mitigation_actions` database ledger with operator identity and reason annotations.
