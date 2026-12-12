# SentinelAI — Model Evaluation and Benchmark Report

- **Evaluation Timestamp:** 2026-09-30 20:30:23
- **Test Set Size:** 135,149 samples
- **Number of Evaluated Classes:** 15

## 1. Overall Performance Comparison

| Metric | Random Forest | XGBoost |
| :--- | :--- | :--- |
| **Overall Accuracy** | 99.61% | 99.82% |
| **Weighted F1-Score** | 0.9963 | 0.9981 |
| **Macro F1-Score** | 0.8660 | 0.9164 |
| **Weighted Precision** | 0.9968 | 0.9982 |
| **Weighted Recall** | 0.9961 | 0.9982 |
| **Single Inference Latency** | 26.232 ms | 0.450 ms |
| **Batch Throughput** | 165,188 samples/s | 263,429 samples/s |
| **5-Fold CV Accuracy** | 99.22% | 99.72% |

## 2. Per-Class Performance Breakdown

| Class Name | RF Precision | RF Recall | RF F1 | XGB Precision | XGB Recall | XGB F1 | Support |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `BENIGN` | 0.999 | 0.994 | 0.997 | 0.999 | 0.999 | 0.999 | 50,000.0 |
| `Bot` | 0.667 | 0.997 | 0.800 | 0.958 | 0.985 | 0.971 | 390.0 |
| `DDoS` | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 25,603.0 |
| `DoS GoldenEye` | 0.988 | 1.000 | 0.994 | 0.995 | 0.999 | 0.997 | 2,057.0 |
| `DoS Hulk` | 0.999 | 0.999 | 0.999 | 1.000 | 1.000 | 1.000 | 34,570.0 |
| `DoS SlowHTTPTest` | 0.988 | 0.990 | 0.989 | 0.992 | 0.991 | 0.992 | 1,046.0 |
| `DoS Slowloris` | 0.991 | 0.991 | 0.991 | 0.994 | 0.991 | 0.993 | 1,077.0 |
| `FTP-Patator` | 0.999 | 1.000 | 1.000 | 0.999 | 1.000 | 1.000 | 1,186.0 |
| `Heartbleed` | 1.000 | 0.500 | 0.667 | 1.000 | 1.000 | 1.000 | 2.0 |
| `Infiltration` | 0.667 | 0.571 | 0.615 | 1.000 | 0.571 | 0.727 | 7.0 |
| `PortScan` | 0.999 | 1.000 | 0.999 | 0.999 | 1.000 | 0.999 | 18,139.0 |
| `SSH-Patator` | 0.998 | 0.994 | 0.996 | 1.000 | 0.997 | 0.998 | 644.0 |
| `Web Attack - Brute Force` | 0.768 | 0.619 | 0.685 | 0.741 | 0.884 | 0.806 | 294.0 |
| `Web Attack - SQL Injection` | 0.750 | 0.750 | 0.750 | 0.800 | 1.000 | 0.889 | 4.0 |
| `Web Attack - XSS` | 0.410 | 0.669 | 0.509 | 0.528 | 0.292 | 0.376 | 130.0 |
