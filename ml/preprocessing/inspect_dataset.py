"""
Dataset Inspection Script for SentinelAI
Inspects all 8 raw CSV files from CICIDS2017:
- Checks column names and whitespace issues
- Aggregates class labels and sample counts
- Detects NaN, null, and infinite values
- Generates a verified statistical report without modifying raw data.
"""

import os
import sys
import glob
import json
import numpy as np
import pandas as pd
from collections import Counter

# Set standard output encoding to utf-8 with replace
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

RAW_DATASET_DIR = os.path.join(os.path.dirname(__file__), "..", "dataset", "raw")
REPORT_OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "dataset")

def normalize_label_name(label_str: str) -> str:
    """Normalize label string, handling unicode dashes and non-ASCII chars."""
    if not isinstance(label_str, str):
        label_str = str(label_str)
    # Replace common corrupt or special characters found in CICIDS2017
    s = label_str.strip()
    s = s.replace('\ufffd', '-').replace('', '-').replace('–', '-').replace('—', '-')
    # Normalize multiple spaces and standardize specific labels
    parts = [p.strip() for p in s.split('-') if p.strip()]
    cleaned = ' - '.join(parts)
    if not cleaned:
        return s
    # Standardize specific known class names
    if "brute force" in cleaned.lower() and "web attack" in cleaned.lower():
        return "Web Attack - Brute Force"
    if "xss" in cleaned.lower() and "web attack" in cleaned.lower():
        return "Web Attack - XSS"
    if "sql injection" in cleaned.lower() and "web attack" in cleaned.lower():
        return "Web Attack - SQL Injection"
    if "infilteration" in cleaned.lower() or "infiltration" in cleaned.lower():
        return "Infiltration"
    if cleaned.upper() == "BENIGN":
        return "BENIGN"
    return cleaned


def inspect_raw_dataset():
    print("=" * 80)
    print("SENTINELAI: CICIDS2017 RAW DATASET INSPECTION")
    print(f"Dataset directory: {os.path.abspath(RAW_DATASET_DIR)}")
    print("=" * 80)

    csv_files = sorted(glob.glob(os.path.join(RAW_DATASET_DIR, "*.csv")))
    if not csv_files:
        print(f"ERROR: No CSV files found in {RAW_DATASET_DIR}")
        return

    print(f"Found {len(csv_files)} CSV files:")
    for f in csv_files:
        size_mb = os.path.getsize(f) / (1024 * 1024)
        print(f" - {os.path.basename(f)} ({size_mb:.2f} MB)")

    total_rows = 0
    all_labels_counter = Counter()
    per_file_report = {}
    reference_columns = None
    column_consistency = True

    for fpath in csv_files:
        fname = os.path.basename(fpath)
        print(f"\nProcessing {fname}...")

        # Read first chunk to inspect columns
        preview_df = pd.read_csv(fpath, nrows=5)
        raw_cols = list(preview_df.columns)
        cleaned_cols = [c.strip() for c in raw_cols]

        if reference_columns is None:
            reference_columns = cleaned_cols
        else:
            if cleaned_cols != reference_columns:
                column_consistency = False
                print(f" [WARNING] Column mismatch in {fname}!")

        # Label column finding
        label_col = None
        for col in preview_df.columns:
            if col.strip().lower() == "label":
                label_col = col
                break

        if label_col is None:
            print(f" [ERROR] No 'Label' column detected in {fname}")
            continue

        file_rows = 0
        file_nans = 0
        file_infs = 0
        file_label_counts = Counter()

        # Chunked reading to conserve memory and handle large files efficiently
        chunk_size = 100_000
        for chunk in pd.read_csv(fpath, chunksize=chunk_size, low_memory=False):
            file_rows += len(chunk)

            # Strip column names
            chunk.columns = [c.strip() for c in chunk.columns]

            # Label counts
            raw_labels = chunk["Label"].astype(str).tolist()
            normalized_labels = [normalize_label_name(l) for l in raw_labels]
            file_label_counts.update(normalized_labels)
            all_labels_counter.update(normalized_labels)

            # Check numeric nulls/infs
            numeric_cols = chunk.select_dtypes(include=[np.number]).columns
            file_nans += chunk[numeric_cols].isna().sum().sum()
            file_infs += np.isinf(chunk[numeric_cols].to_numpy(dtype=float, na_value=0.0)).sum()

        total_rows += file_rows
        per_file_report[fname] = {
            "total_rows": file_rows,
            "nan_count": int(file_nans),
            "inf_count": int(file_infs),
            "label_distribution": dict(file_label_counts)
        }

        print(f"   Rows: {file_rows:,} | NaNs: {file_nans:,} | Infs: {file_infs:,}")
        for lbl, count in file_label_counts.items():
            safe_lbl = lbl.encode('ascii', errors='replace').decode('ascii')
            print(f"     * {safe_lbl}: {count:,}")

    print("\n" + "=" * 80)
    print("GLOBAL DATASET SUMMARY")
    print(f"Total Combined Rows: {total_rows:,}")
    print(f"Total Number of Columns: {len(reference_columns)}")
    print(f"Column Consistency Across All 8 Files: {'MATCH (Consistent)' if column_consistency else 'MISMATCH'}")
    print(f"Total Unique Labels Found: {len(all_labels_counter)}")
    print("-" * 80)
    print("Overall Class Distribution:")
    for lbl, count in all_labels_counter.most_common():
        pct = (count / total_rows) * 100
        safe_lbl = lbl.encode('ascii', errors='replace').decode('ascii')
        print(f"  - {safe_lbl:<35}: {count:>10,} ({pct:6.2f}%)")
    print("=" * 80)

    # Save detailed JSON report
    report_data = {
        "total_files": len(csv_files),
        "total_rows": total_rows,
        "total_columns": len(reference_columns),
        "columns": reference_columns,
        "column_consistency": column_consistency,
        "unique_labels": list(all_labels_counter.keys()),
        "label_counts": dict(all_labels_counter),
        "per_file": per_file_report
    }

    report_path = os.path.join(REPORT_OUTPUT_DIR, "dataset_inspection_report.json")
    with open(report_path, "w", encoding="utf-8") as rf:
        json.dump(report_data, rf, indent=2)
    print(f"Saved complete inspection report to: {report_path}")

if __name__ == "__main__":
    inspect_raw_dataset()
