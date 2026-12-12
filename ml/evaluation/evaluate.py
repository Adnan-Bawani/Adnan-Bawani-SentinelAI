"""
SentinelAI - Comprehensive Model Evaluation Engine
Evaluates Random Forest and XGBoost classifiers:
- Overall Accuracy
- Precision (Weighted & Macro)
- Recall (Weighted & Macro)
- F1-Score (Weighted & Macro)
- Per-Class Metrics across all 15 ground-truth classes
- Confusion Matrix
- Single-sample inference latency and batch throughput
- 5-Fold Cross-Validation where appropriate
- Comparative Analysis between Random Forest and XGBoost
- Persists verified results to ml/evaluation/
"""

import os
import sys
import time
import json
import joblib
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)
from sklearn.model_selection import StratifiedKFold, cross_val_score

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PROCESSED_DATA_DIR = os.path.join(BASE_DIR, "ml", "dataset", "processed")
SAVED_MODELS_DIR = os.path.join(BASE_DIR, "ml", "saved_models")
EVALUATION_DIR = os.path.join(BASE_DIR, "ml", "evaluation")

def load_evaluation_data():
    test_path = os.path.join(PROCESSED_DATA_DIR, "test_data.npz")
    train_path = os.path.join(PROCESSED_DATA_DIR, "train_data.npz")
    label_map_path = os.path.join(SAVED_MODELS_DIR, "label_mapping.json")

    if not os.path.exists(test_path):
        raise FileNotFoundError(f"Test data not found at {test_path}")

    test_data = np.load(test_path)
    X_test = test_data["X_test_scaled"]
    y_test = test_data["y_test"]

    with open(label_map_path, "r", encoding="utf-8") as f:
        mapping = json.load(f)

    canonical_classes = mapping["canonical_classes"]
    id_to_label = {int(k): v for k, v in mapping["id_to_label"].items()}

    train_data = None
    if os.path.exists(train_path):
        train_data = np.load(train_path)

    return X_test, y_test, canonical_classes, id_to_label, train_data

def evaluate_single_model(name, model, X_test, y_test, canonical_classes):
    print("\n" + "=" * 80)
    print(f"EVALUATING MODEL: {name.upper()}")
    print("=" * 80)

    # Inference Latency Benchmark
    # 1. Single sample latency
    single_sample = X_test[0:1]
    times = []
    for _ in range(200):
        t0 = time.perf_counter()
        _ = model.predict(single_sample)
        times.append((time.perf_counter() - t0) * 1000)
    single_sample_latency_ms = float(np.median(times))

    # 2. Full test set prediction
    t0 = time.time()
    y_pred = model.predict(X_test)
    total_test_time = time.time() - t0
    throughput_samples_per_sec = float(len(X_test) / total_test_time)

    # Core Metrics
    acc = float(accuracy_score(y_test, y_pred))
    prec_weighted = float(precision_score(y_test, y_pred, average="weighted", zero_division=0))
    rec_weighted = float(recall_score(y_test, y_pred, average="weighted", zero_division=0))
    f1_weighted = float(f1_score(y_test, y_pred, average="weighted", zero_division=0))

    prec_macro = float(precision_score(y_test, y_pred, average="macro", zero_division=0))
    rec_macro = float(recall_score(y_test, y_pred, average="macro", zero_division=0))
    f1_macro = float(f1_score(y_test, y_pred, average="macro", zero_division=0))

    print(f"Overall Accuracy:  {acc * 100:.2f}%")
    print(f"Weighted F1-Score: {f1_weighted:.4f}")
    print(f"Macro F1-Score:    {f1_macro:.4f}")
    print(f"Weighted Recall:   {rec_weighted:.4f}")
    print(f"Weighted Precision:{prec_weighted:.4f}")
    print(f"Single-Sample Inference Latency: {single_sample_latency_ms:.3f} ms")
    print(f"Batch Throughput: {throughput_samples_per_sec:,.0f} samples/sec")

    # Per-Class Metrics
    target_names = [canonical_classes[i] for i in range(len(canonical_classes))]
    clf_report_dict = classification_report(
        y_test, y_pred, target_names=target_names, output_dict=True, zero_division=0
    )

    cm = confusion_matrix(y_test, y_pred).tolist()

    return {
        "accuracy": acc,
        "precision_weighted": prec_weighted,
        "recall_weighted": rec_weighted,
        "f1_weighted": f1_weighted,
        "precision_macro": prec_macro,
        "recall_macro": rec_macro,
        "f1_macro": f1_macro,
        "single_sample_latency_ms": single_sample_latency_ms,
        "throughput_samples_per_sec": throughput_samples_per_sec,
        "per_class": clf_report_dict,
        "confusion_matrix": cm
    }

def run_cross_validation(model, X_train, y_train, cv_folds=5, sample_size=50_000):
    print(f"\nRunning {cv_folds}-Fold Cross-Validation on stratified validation slice...")
    
    # Ensure all classes are represented by taking all instances of minority classes (< 500 samples)
    unique_classes, counts = np.unique(y_train, return_counts=True)
    rare_classes = unique_classes[counts < 500]
    
    rare_indices = np.where(np.isin(y_train, rare_classes))[0]
    common_indices = np.where(~np.isin(y_train, rare_classes))[0]
    
    needed_common = max(1000, sample_size - len(rare_indices))
    sampled_common = np.random.RandomState(42).choice(common_indices, size=min(needed_common, len(common_indices)), replace=False)
    
    chosen_indices = np.concatenate([rare_indices, sampled_common])
    np.random.RandomState(42).shuffle(chosen_indices)
    
    X_sub = X_train[chosen_indices]
    y_sub = y_train[chosen_indices]
    
    # Filter classes that have fewer samples than cv_folds to avoid StratifiedKFold failure
    sub_classes, sub_counts = np.unique(y_sub, return_counts=True)
    valid_classes = sub_classes[sub_counts >= cv_folds]
    mask = np.isin(y_sub, valid_classes)
    X_sub = X_sub[mask]
    y_sub = y_sub[mask]
    
    # Remap y_sub to contiguous 0..K-1 for XGBoost requirement
    unique_y = np.sort(np.unique(y_sub))
    remapping = {old: new for new, old in enumerate(unique_y)}
    y_sub_mapped = np.array([remapping[val] for val in y_sub], dtype=np.int32)
    
    if hasattr(model, "get_params") and "num_class" in model.get_params():
        model.set_params(num_class=len(unique_y))
        
    skf = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=42)
    scores = cross_val_score(model, X_sub, y_sub_mapped, cv=skf, scoring="accuracy", n_jobs=4)
    cv_mean = float(np.mean(scores))
    cv_std = float(np.std(scores))
    print(f"  {cv_folds}-Fold CV Accuracy: {cv_mean * 100:.2f}% (+/- {cv_std * 100:.2f}%)")
    return {"mean": cv_mean, "std": cv_std, "scores": [float(s) for s in scores]}


def main():
    os.makedirs(EVALUATION_DIR, exist_ok=True)
    X_test, y_test, canonical_classes, id_to_label, train_data = load_evaluation_data()

    results = {
        "test_samples_count": int(len(X_test)),
        "classes_count": len(canonical_classes),
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "models": {}
    }

    # Evaluate Random Forest
    rf_path = os.path.join(SAVED_MODELS_DIR, "random_forest.joblib")
    if os.path.exists(rf_path):
        print(f"Loading Random Forest model from {rf_path}...")
        rf_model = joblib.load(rf_path)
        rf_metrics = evaluate_single_model("Random Forest", rf_model, X_test, y_test, canonical_classes)
        
        if train_data is not None:
            rf_cv = run_cross_validation(
                joblib.load(rf_path),
                train_data["X_train_scaled"],
                train_data["y_train"],
                cv_folds=5
            )
            rf_metrics["5_fold_cv"] = rf_cv

        results["models"]["random_forest"] = rf_metrics

    # Evaluate XGBoost
    xgb_path = os.path.join(SAVED_MODELS_DIR, "xgboost.joblib")
    if os.path.exists(xgb_path):
        print(f"\nLoading XGBoost model from {xgb_path}...")
        xgb_model = joblib.load(xgb_path)
        xgb_metrics = evaluate_single_model("XGBoost", xgb_model, X_test, y_test, canonical_classes)

        if train_data is not None:
            xgb_cv = run_cross_validation(
                joblib.load(xgb_path),
                train_data["X_train_scaled"],
                train_data["y_train"],
                cv_folds=5
            )
            xgb_metrics["5_fold_cv"] = xgb_cv

        results["models"]["xgboost"] = xgb_metrics

    # Save JSON results
    json_path = os.path.join(EVALUATION_DIR, "evaluation_results.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved evaluation metrics to: {json_path}")

    # Generate Markdown comparison report
    md_path = os.path.join(EVALUATION_DIR, "evaluation_report.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# SentinelAI — Model Evaluation and Benchmark Report\n\n")
        f.write(f"- **Evaluation Timestamp:** {results['timestamp']}\n")
        f.write(f"- **Test Set Size:** {len(X_test):,} samples\n")
        f.write(f"- **Number of Evaluated Classes:** {len(canonical_classes)}\n\n")
        f.write("## 1. Overall Performance Comparison\n\n")
        f.write("| Metric | Random Forest | XGBoost |\n")
        f.write("| :--- | :--- | :--- |\n")

        rf = results["models"].get("random_forest", {})
        xgb = results["models"].get("xgboost", {})

        def get_val(d, k, pct=False):
            if k not in d: return "N/A"
            v = d[k]
            return f"{v*100:.2f}%" if pct else f"{v:.4f}"

        f.write(f"| **Overall Accuracy** | {get_val(rf, 'accuracy', True)} | {get_val(xgb, 'accuracy', True)} |\n")
        f.write(f"| **Weighted F1-Score** | {get_val(rf, 'f1_weighted')} | {get_val(xgb, 'f1_weighted')} |\n")
        f.write(f"| **Macro F1-Score** | {get_val(rf, 'f1_macro')} | {get_val(xgb, 'f1_macro')} |\n")
        f.write(f"| **Weighted Precision** | {get_val(rf, 'precision_weighted')} | {get_val(xgb, 'precision_weighted')} |\n")
        f.write(f"| **Weighted Recall** | {get_val(rf, 'recall_weighted')} | {get_val(xgb, 'recall_weighted')} |\n")
        
        rf_lat = f"{rf.get('single_sample_latency_ms', 0):.3f} ms" if "single_sample_latency_ms" in rf else "N/A"
        xgb_lat = f"{xgb.get('single_sample_latency_ms', 0):.3f} ms" if "single_sample_latency_ms" in xgb else "N/A"
        f.write(f"| **Single Inference Latency** | {rf_lat} | {xgb_lat} |\n")

        rf_tp = f"{rf.get('throughput_samples_per_sec', 0):,.0f} samples/s" if "throughput_samples_per_sec" in rf else "N/A"
        xgb_tp = f"{xgb.get('throughput_samples_per_sec', 0):,.0f} samples/s" if "throughput_samples_per_sec" in xgb else "N/A"
        f.write(f"| **Batch Throughput** | {rf_tp} | {xgb_tp} |\n")

        rf_cv = f"{rf.get('5_fold_cv', {}).get('mean', 0)*100:.2f}%" if "5_fold_cv" in rf else "N/A"
        xgb_cv = f"{xgb.get('5_fold_cv', {}).get('mean', 0)*100:.2f}%" if "5_fold_cv" in xgb else "N/A"
        f.write(f"| **5-Fold CV Accuracy** | {rf_cv} | {xgb_cv} |\n\n")

        f.write("## 2. Per-Class Performance Breakdown\n\n")
        f.write("| Class Name | RF Precision | RF Recall | RF F1 | XGB Precision | XGB Recall | XGB F1 | Support |\n")
        f.write("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n")

        rf_pc = rf.get("per_class", {})
        xgb_pc = xgb.get("per_class", {})

        for cls in canonical_classes:
            r = rf_pc.get(cls, {})
            x = xgb_pc.get(cls, {})
            sup = r.get("support", x.get("support", 0))
            f.write(
                f"| `{cls}` | {r.get('precision', 0):.3f} | {r.get('recall', 0):.3f} | {r.get('f1-score', 0):.3f} | "
                f"{x.get('precision', 0):.3f} | {x.get('recall', 0):.3f} | {x.get('f1-score', 0):.3f} | {sup:,} |\n"
            )

    print(f"Saved evaluation markdown report to: {md_path}")
    print("\nPhase 4 Model Evaluation successfully completed!")

if __name__ == "__main__":
    main()
