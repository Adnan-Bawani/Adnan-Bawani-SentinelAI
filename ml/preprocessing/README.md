# SentinelAI Preprocessing Pipeline Documentation

## 1. Objectives & Ground-Truth Verification

The preprocessing pipeline cleans, standardizes, and prepares the CICIDS2017 intrusion detection benchmark for multi-class classification and threat risk scoring across **15 distinct ground-truth classes**.

### Supported Classes
1. `BENIGN`
2. `Bot`
3. `DDoS`
4. `DoS GoldenEye`
5. `DoS Hulk`
6. `DoS SlowHTTPTest`
7. `DoS Slowloris`
8. `FTP-Patator`
9. `Heartbleed`
10. `Infiltration`
11. `PortScan`
12. `SSH-Patator`
13. `Web Attack - Brute Force`
14. `Web Attack - SQL Injection`
15. `Web Attack - XSS`

---

## 2. Data Cleaning & Sanitization Procedures

1. **Header Standardization:**
   - Strips leading and trailing whitespace from column names.
2. **Elimination of Redundant & Zero-Variance Features:**
   - Drops `Fwd Header Length.1` (exact duplicated duplicate of `Fwd Header Length`).
   - Drops 10 zero-variance features that provide zero information:
     - `Bwd PSH Flags`, `Fwd URG Flags`, `Bwd URG Flags`, `CWE Flag Count`
     - `Fwd Avg Bytes/Bulk`, `Fwd Avg Packets/Bulk`, `Fwd Avg Bulk Rate`
     - `Bwd Avg Bytes/Bulk`, `Bwd Avg Packets/Bulk`, `Bwd Avg Bulk Rate`
3. **Infinite & Null Handling:**
   - Infinite values (`np.inf`, `-np.inf`) occur when `Flow Duration == 0` causing division by zero in `Flow Bytes/s` and `Flow Packets/s`.
   - All infinite values are mapped to `np.nan` and dropped (~0.18% of total rows).
4. **Deduplication:**
   - Removes repeated identical network packets across duplicate capture windows.
5. **Class Imbalance & Sampling Strategy:**
   - Retains 100% of all attack samples across all 14 attack classes.
   - Retains a representative stratified sample of `BENIGN` traffic to prevent severe majority class dominance while maintaining strong statistical representation.
6. **Data Leakage Safeguards:**
   - The 80/20 train/test split is stratified (`stratify=y`) with fixed random seed (`42`).
   - `StandardScaler` is fitted **strictly on the training partition only**. The test partition is transformed using the fitted training statistics.
7. **Artifact Persistence:**
   - Serializes `scaler.joblib`, `label_mapping.json`, and `feature_columns.json` into `ml/saved_models/` for 100% identical inference transformation.
