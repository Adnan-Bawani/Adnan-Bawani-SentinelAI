"""
SentinelAI - Automated Dataset Preprocessing Pipeline
Processes CICIDS2017 8 raw CSV files:
1. Cleans and standardizes column headers.
2. Normalizes attack labels to 15 canonical ground-truth classes.
3. Removes redundant/duplicate columns (e.g., 'Fwd Header Length.1').
4. Identifies and removes zero-variance (constant) features.
5. Handles infinite values and missing (NaN) values.
6. Eliminates duplicate rows to prevent train/test leakage.
7. Preserves 100% of all attack samples while balancing BENIGN flows.
8. Performs stratified 80/20 Train/Test split.
9. Fits StandardScaler on training data only (avoids data leakage).
10. Persists processed arrays, scaler artifact, and metadata schemas.
"""

import os
import sys
import glob
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# Ensure stdout handles utf-8 safely
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW_DATA_DIR = os.path.join(BASE_DIR, "ml", "dataset", "raw")
PROCESSED_DATA_DIR = os.path.join(BASE_DIR, "ml", "dataset", "processed")
SAVED_MODELS_DIR = os.path.join(BASE_DIR, "ml", "saved_models")

# Canonical 15 Classes
CANONICAL_CLASSES = [
    "BENIGN",
    "Bot",
    "DDoS",
    "DoS GoldenEye",
    "DoS Hulk",
    "DoS SlowHTTPTest",
    "DoS Slowloris",
    "FTP-Patator",
    "Heartbleed",
    "Infiltration",
    "PortScan",
    "SSH-Patator",
    "Web Attack - Brute Force",
    "Web Attack - SQL Injection",
    "Web Attack - XSS"
]

LABEL_TO_ID = {cls: idx for idx, cls in enumerate(CANONICAL_CLASSES)}
ID_TO_LABEL = {idx: cls for idx, cls in enumerate(CANONICAL_CLASSES)}

# Known zero-variance / redundant columns in CICIDS2017
COLUMNS_TO_DROP = [
    "Fwd Header Length.1",    # Duplicate of 'Fwd Header Length'
    "Bwd PSH Flags",          # Constant 0
    "Fwd URG Flags",          # Constant 0
    "Bwd URG Flags",          # Constant 0
    "CWE Flag Count",         # Constant 0
    "Fwd Avg Bytes/Bulk",     # Constant 0
    "Fwd Avg Packets/Bulk",   # Constant 0
    "Fwd Avg Bulk Rate",      # Constant 0
    "Bwd Avg Bytes/Bulk",     # Constant 0
    "Bwd Avg Packets/Bulk",   # Constant 0
    "Bwd Avg Bulk Rate"       # Constant 0
]

def clean_label(raw_val: str) -> str:
    s = str(raw_val).strip()
    s_lower = s.lower()
    if "benign" in s_lower:
        return "BENIGN"
    if "bot" in s_lower:
        return "Bot"
    if "ddos" in s_lower:
        return "DDoS"
    if "goldeneye" in s_lower:
        return "DoS GoldenEye"
    if "hulk" in s_lower:
        return "DoS Hulk"
    if "slowhttptest" in s_lower:
        return "DoS SlowHTTPTest"
    if "slowloris" in s_lower:
        return "DoS Slowloris"
    if "ftp-patator" in s_lower or "ftp" in s_lower:
        return "FTP-Patator"
    if "ssh-patator" in s_lower or "ssh" in s_lower:
        return "SSH-Patator"
    if "heartbleed" in s_lower:
        return "Heartbleed"
    if "infilt" in s_lower:
        return "Infiltration"
    if "portscan" in s_lower or "port scan" in s_lower:
        return "PortScan"
    if "brute" in s_lower:
        return "Web Attack - Brute Force"
    if "xss" in s_lower:
        return "Web Attack - XSS"
    if "sql" in s_lower:
        return "Web Attack - SQL Injection"
    return s

def run_preprocessing(benign_sample_size: int = 250_000, random_seed: int = 42):
    print("=" * 80)
    print("SENTINELAI: DATASET PREPROCESSING PIPELINE")
    print("=" * 80)

    os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)
    os.makedirs(SAVED_MODELS_DIR, exist_ok=True)

    csv_files = sorted(glob.glob(os.path.join(RAW_DATA_DIR, "*.csv")))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {RAW_DATA_DIR}")

    print(f"Loading and processing {len(csv_files)} raw CSV files...")
    cleaned_chunks = []
    total_raw_rows = 0

    for idx, fpath in enumerate(csv_files, start=1):
        fname = os.path.basename(fpath)
        print(f"[{idx}/{len(csv_files)}] Reading {fname}...")
        df = pd.read_csv(fpath, low_memory=False)
        total_raw_rows += len(df)

        # Strip whitespace from column headers
        df.columns = [c.strip() for c in df.columns]

        # Find and normalize label column
        label_col = next((c for c in df.columns if c.lower() == "label"), None)
        if not label_col:
            raise KeyError(f"No label column found in {fname}")

        df["Label"] = df[label_col].apply(clean_label)
        if label_col != "Label":
            df.drop(columns=[label_col], inplace=True)

        # Drop designated redundant columns present in this file
        drop_in_file = [c for c in COLUMNS_TO_DROP if c in df.columns]
        if drop_in_file:
            df.drop(columns=drop_in_file, inplace=True)

        # Separate numeric feature columns
        feature_cols = [c for c in df.columns if c != "Label"]
        
        # Replace inf and -inf with NaN across feature columns
        df[feature_cols] = df[feature_cols].replace([np.inf, -np.inf], np.nan)
        
        # Drop rows with NaN in features
        df.dropna(subset=feature_cols, inplace=True)

        # Downcast float64 to float32 to conserve memory
        for c in feature_cols:
            df[c] = pd.to_numeric(df[c], downcast="float")

        cleaned_chunks.append(df)
        print(f"    Cleaned rows: {len(df):,}")

    print("\nConcatenating all processed chunks into a unified DataFrame...")
    full_df = pd.concat(cleaned_chunks, ignore_index=True)
    del cleaned_chunks

    print(f"Total unified rows before deduplication: {len(full_df):,}")
    full_df.drop_duplicates(inplace=True)
    total_deduped_rows = len(full_df)
    print(f"Total rows after removing exact duplicate rows: {total_deduped_rows:,}")

    # Inspect class counts after deduplication
    print("\nClass distribution after deduplication:")
    class_counts = full_df["Label"].value_counts().to_dict()
    for cls in CANONICAL_CLASSES:
        cnt = class_counts.get(cls, 0)
        print(f"  - {cls:<30}: {cnt:>10,} ({cnt / total_deduped_rows * 100:5.2f}%)")

    # Balanced class strategy:
    # Retain 100% of all attack samples. Sample benign flows to a balanced proportion.
    print(f"\nBalancing dataset: Sampling {benign_sample_size:,} BENIGN records & keeping 100% of attack records...")
    benign_df = full_df[full_df["Label"] == "BENIGN"]
    attack_df = full_df[full_df["Label"] != "BENIGN"]

    if len(benign_df) > benign_sample_size:
        benign_sampled = benign_df.sample(n=benign_sample_size, random_state=random_seed)
    else:
        benign_sampled = benign_df

    balanced_df = pd.concat([benign_sampled, attack_df], ignore_index=True)
    # Shuffle dataset
    balanced_df = balanced_df.sample(frac=1.0, random_state=random_seed).reset_index(drop=True)
    del full_df, benign_df, attack_df, benign_sampled

    print(f"Total balanced dataset rows: {len(balanced_df):,}")
    print("Balanced class distribution:")
    balanced_counts = balanced_df["Label"].value_counts().to_dict()
    for cls in CANONICAL_CLASSES:
        cnt = balanced_counts.get(cls, 0)
        print(f"  - {cls:<30}: {cnt:>10,} ({cnt / len(balanced_df) * 100:5.2f}%)")

    # Map labels to integer IDs
    feature_columns = [c for c in balanced_df.columns if c != "Label"]
    X = balanced_df[feature_columns].to_numpy(dtype=np.float32)
    y = balanced_df["Label"].map(LABEL_TO_ID).to_numpy(dtype=np.int32)

    # Validate that no NaNs or Infs exist in X
    assert not np.isnan(X).any(), "X contains NaN values!"
    assert not np.isinf(X).any(), "X contains Infinite values!"

    print(f"\nFeature count: {len(feature_columns)}")
    print(f"Performing 80/20 Stratified Train/Test split (random_state={random_seed})...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=random_seed
    )

    print(f"Train set: {X_train.shape[0]:,} samples | Test set: {X_test.shape[0]:,} samples")

    # Fit StandardScaler on Train ONLY (preventing data leakage)
    print("\nFitting StandardScaler on training data only...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Save artifacts
    print("\nSaving processed data and preprocessor artifacts...")

    # 1. Scaler
    scaler_path = os.path.join(SAVED_MODELS_DIR, "scaler.joblib")
    joblib.dump(scaler, scaler_path)
    print(f" - Saved scaler: {scaler_path}")

    # 2. Label mappings
    label_map_path = os.path.join(SAVED_MODELS_DIR, "label_mapping.json")
    with open(label_map_path, "w", encoding="utf-8") as f:
        json.dump({
            "canonical_classes": CANONICAL_CLASSES,
            "label_to_id": LABEL_TO_ID,
            "id_to_label": {str(k): v for k, v in ID_TO_LABEL.items()}
        }, f, indent=2)
    print(f" - Saved label mappings: {label_map_path}")

    # 3. Feature columns
    feat_cols_path = os.path.join(SAVED_MODELS_DIR, "feature_columns.json")
    with open(feat_cols_path, "w", encoding="utf-8") as f:
        json.dump({
            "count": len(feature_columns),
            "features": feature_columns
        }, f, indent=2)
    print(f" - Saved feature columns: {feat_cols_path}")

    # 4. Save Train & Test compressed numpy archives
    train_npz = os.path.join(PROCESSED_DATA_DIR, "train_data.npz")
    np.savez_compressed(
        train_npz,
        X_train_scaled=X_train_scaled.astype(np.float32),
        X_train_raw=X_train.astype(np.float32),
        y_train=y_train
    )
    print(f" - Saved train archive: {train_npz} ({os.path.getsize(train_npz) / (1024*1024):.2f} MB)")

    test_npz = os.path.join(PROCESSED_DATA_DIR, "test_data.npz")
    np.savez_compressed(
        test_npz,
        X_test_scaled=X_test_scaled.astype(np.float32),
        X_test_raw=X_test.astype(np.float32),
        y_test=y_test
    )
    print(f" - Saved test archive: {test_npz} ({os.path.getsize(test_npz) / (1024*1024):.2f} MB)")

    # 5. Save test sample CSV (for quick integration tests and API testing)
    sample_indices = np.random.RandomState(random_seed).choice(len(X_test), size=min(1000, len(X_test)), replace=False)
    test_sample_df = pd.DataFrame(X_test[sample_indices], columns=feature_columns)
    test_sample_df["Label"] = [ID_TO_LABEL[i] for i in y_test[sample_indices]]
    test_sample_csv = os.path.join(PROCESSED_DATA_DIR, "test_sample_1000.csv")
    test_sample_df.to_csv(test_sample_csv, index=False)
    print(f" - Saved test sample CSV: {test_sample_csv}")

    # 6. Save metadata summary
    summary_path = os.path.join(PROCESSED_DATA_DIR, "preprocessing_summary.json")
    summary = {
        "total_raw_rows": total_raw_rows,
        "total_deduped_rows": total_deduped_rows,
        "total_balanced_rows": len(balanced_df),
        "feature_count": len(feature_columns),
        "classes_count": len(CANONICAL_CLASSES),
        "train_samples": int(X_train.shape[0]),
        "test_samples": int(X_test.shape[0]),
        "train_class_distribution": {
            ID_TO_LABEL[k]: int(v) for k, v in dict(pd.Series(y_train).value_counts()).items()
        },
        "test_class_distribution": {
            ID_TO_LABEL[k]: int(v) for k, v in dict(pd.Series(y_test).value_counts()).items()
        }
    }
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f" - Saved preprocessing summary: {summary_path}")

    print("\n" + "=" * 80)
    print("PREPROCESSING PIPELINE COMPLETED SUCCESSFULLY!")
    print("Processed dataset is verified and ready for Phase 3 Model Training.")
    print("=" * 80)

if __name__ == "__main__":
    run_preprocessing()
