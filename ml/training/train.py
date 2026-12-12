"""
SentinelAI - Model Training Pipeline
Trains:
1. Random Forest Classifier (Baseline robust ensemble)
2. XGBoost Classifier (Gradient-boosted decision trees for comparison)

Features:
- Multi-core parallelization (AMD Ryzen multi-threading)
- Memory-conscious histogram tree construction for XGBoost
- Balanced class weighting for minority attack classes
- Real-time training metrics logging
- Model serialization to ml/saved_models/
"""

import os
import sys
import time
import json
import argparse
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PROCESSED_DATA_DIR = os.path.join(BASE_DIR, "ml", "dataset", "processed")
SAVED_MODELS_DIR = os.path.join(BASE_DIR, "ml", "saved_models")

def load_data():
    train_path = os.path.join(PROCESSED_DATA_DIR, "train_data.npz")
    test_path = os.path.join(PROCESSED_DATA_DIR, "test_data.npz")
    
    if not os.path.exists(train_path) or not os.path.exists(test_path):
        raise FileNotFoundError(
            f"Processed data not found. Run 'python ml/preprocessing/preprocess.py' first."
        )

    print(f"Loading training and test data from {PROCESSED_DATA_DIR}...")
    train_data = np.load(train_path)
    test_data = np.load(test_path)

    X_train = train_data["X_train_scaled"]
    y_train = train_data["y_train"]
    X_test = test_data["X_test_scaled"]
    y_test = test_data["y_test"]

    print(f"Loaded X_train: {X_train.shape}, y_train: {y_train.shape}")
    print(f"Loaded X_test:  {X_test.shape}, y_test:  {y_test.shape}")
    return X_train, y_train, X_test, y_test

def train_random_forest(X_train, y_train, n_estimators=100, max_depth=25, n_jobs=8):
    print("\n" + "=" * 80)
    print("TRAINING MODEL 1: RANDOM FOREST CLASSIFIER")
    print("=" * 80)
    print(f"Hyperparameters: n_estimators={n_estimators}, max_depth={max_depth}, n_jobs={n_jobs}, class_weight='balanced'")
    
    rf = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        min_samples_split=5,
        min_samples_leaf=2,
        class_weight="balanced",
        n_jobs=n_jobs,
        random_state=42,
        verbose=1
    )

    t0 = time.time()
    rf.fit(X_train, y_train)
    train_duration = time.time() - t0
    print(f"Random Forest Training Completed in: {train_duration:.2f} seconds ({train_duration / 60:.2f} minutes)")

    save_path = os.path.join(SAVED_MODELS_DIR, "random_forest.joblib")
    joblib.dump(rf, save_path, compress=3)
    file_size_mb = os.path.getsize(save_path) / (1024 * 1024)
    print(f"Saved Random Forest model to: {save_path} ({file_size_mb:.2f} MB)")

    return rf, train_duration

def train_xgboost(X_train, y_train, n_estimators=100, max_depth=8, learning_rate=0.1, n_jobs=8):
    print("\n" + "=" * 80)
    print("TRAINING MODEL 2: XGBOOST CLASSIFIER")
    print("=" * 80)
    print(f"Hyperparameters: n_estimators={n_estimators}, max_depth={max_depth}, lr={learning_rate}, tree_method='hist', n_jobs={n_jobs}")

    num_classes = len(np.unique(y_train))
    xgb = XGBClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        learning_rate=learning_rate,
        tree_method="hist",
        objective="multi:softprob",
        num_class=num_classes,
        subsample=0.8,
        colsample_bytree=0.8,
        n_jobs=n_jobs,
        random_state=42,
        verbosity=1
    )

    t0 = time.time()
    xgb.fit(X_train, y_train)
    train_duration = time.time() - t0
    print(f"XGBoost Training Completed in: {train_duration:.2f} seconds ({train_duration / 60:.2f} minutes)")

    save_path = os.path.join(SAVED_MODELS_DIR, "xgboost.joblib")
    joblib.dump(xgb, save_path, compress=3)
    file_size_mb = os.path.getsize(save_path) / (1024 * 1024)
    print(f"Saved XGBoost model to: {save_path} ({file_size_mb:.2f} MB)")

    return xgb, train_duration

def main():
    parser = argparse.ArgumentParser(description="Train SentinelAI ML models.")
    parser.add_argument("--model", type=str, choices=["all", "rf", "xgb"], default="all",
                        help="Which model to train: 'all', 'rf', or 'xgb'")
    parser.add_argument("--n-estimators", type=int, default=100, help="Number of trees")
    parser.add_argument("--n-jobs", type=int, default=8, help="Number of parallel worker threads")
    args = parser.parse_args()

    os.makedirs(SAVED_MODELS_DIR, exist_ok=True)
    X_train, y_train, X_test, y_test = load_data()

    training_metadata = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "train_samples": int(X_train.shape[0]),
        "features_count": int(X_train.shape[1]),
        "classes_count": int(len(np.unique(y_train))),
        "models": {}
    }

    if args.model in ["all", "rf"]:
        _, rf_time = train_random_forest(X_train, y_train, n_estimators=args.n_estimators, n_jobs=args.n_jobs)
        training_metadata["models"]["random_forest"] = {
            "training_time_seconds": round(rf_time, 2),
            "n_estimators": args.n_estimators,
            "saved_file": "random_forest.joblib"
        }

    if args.model in ["all", "xgb"]:
        _, xgb_time = train_xgboost(X_train, y_train, n_estimators=args.n_estimators, n_jobs=args.n_jobs)
        training_metadata["models"]["xgboost"] = {
            "training_time_seconds": round(xgb_time, 2),
            "n_estimators": args.n_estimators,
            "saved_file": "xgboost.joblib"
        }

    meta_path = os.path.join(SAVED_MODELS_DIR, "training_metadata.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(training_metadata, f, indent=2)
    print(f"\nTraining metadata recorded in: {meta_path}")
    print("\nPhase 3 Model Training successfully finished!")

if __name__ == "__main__":
    main()
