import json
import logging
from pathlib import Path
from typing import Dict, Any, Tuple, List
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

from app.ml.data_loader import load_cmapss_data, compute_rul_labels
from app.ml.features import extract_features, BASELINE_FEATURES
from app.ml.metrics import evaluate_predictions

logger = logging.getLogger(__name__)

def get_models_dir() -> Path:
    base_dir = Path(__file__).resolve().parent.parent.parent.parent
    models_dir = base_dir / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    return models_dir

def train_and_compare_models(
    dataset: str = "FD001",
    val_ratio: float = 0.2,
    random_state: int = 42,
    rul_cap: float = 125.0,
    feature_mode: str = "engineered"
) -> Dict[str, Any]:
    """
    Trains and compares 4 supervised regression models:
    1. Linear Regression
    2. Random Forest Regressor
    3. Gradient Boosting Regressor
    4. XGBoost Regressor

    Uses engine-wise splitting (Group splitting by unit_id) to avoid temporal leakage.
    Evaluates models on validation fold, chooses the best model, evaluates on held-out NASA test set,
    and persists model artifacts.
    """
    ds = dataset.upper()
    logger.info(f"Loading C-MAPSS {ds} dataset...")
    train_df, test_df, rul_df = load_cmapss_data(dataset=ds)
    train_df, test_df = compute_rul_labels(train_df, test_df, rul_df, rul_cap=rul_cap)

    target_col = "RUL_capped" if rul_cap is not None and rul_cap > 0 else "RUL"

    # Extract features
    X_train_full, feature_names = extract_features(train_df, dataset=ds, mode=feature_mode)
    y_train_full = train_df[target_col].values
    train_units = train_df["unit_id"].values

    # Engine-wise train/validation split
    unique_units = np.sort(train_df["unit_id"].unique())
    np.random.seed(random_state)
    val_units = np.random.choice(unique_units, size=int(len(unique_units) * val_ratio), replace=False)
    train_units_split = np.setdiff1d(unique_units, val_units)

    train_mask = np.isin(train_units, train_units_split)
    val_mask = np.isin(train_units, val_units)

    X_train, y_train = X_train_full[train_mask], y_train_full[train_mask]
    X_val, y_val = X_train_full[val_mask], y_train_full[val_mask]

    # Preprocessing: StandardScaler fitted strictly on training engines
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_val_scaled = scaler.transform(X_val)

    # Models definition
    candidate_models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(
            n_estimators=100, max_depth=12, random_state=random_state, n_jobs=-1
        ),
        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=100, max_depth=5, learning_rate=0.08, random_state=random_state
        ),
        "XGBoost": XGBRegressor(
            n_estimators=100, max_depth=5, learning_rate=0.08, random_state=random_state, n_jobs=-1
        )
    }

    comparison_results = {}
    fitted_models = {}
    val_predictions = {}

    for name, model in candidate_models.items():
        logger.info(f"Training {name}...")
        model.fit(X_train_scaled, y_train)
        fitted_models[name] = model

        # Predict on validation engines
        y_val_pred = model.predict(X_val_scaled)
        y_val_pred_clamped = np.clip(y_val_pred, 0, None)
        val_predictions[name] = y_val_pred_clamped

        metrics = evaluate_predictions(y_val, y_val_pred_clamped)
        comparison_results[name] = {
            "validation_metrics": metrics,
            "params": {k: str(v) for k, v in model.get_params().items() if k in ["n_estimators", "max_depth", "learning_rate", "random_state"]}
        }
        logger.info(f"{name} validation metrics: {metrics}")

    # Best model selection by lowest RMSE on engine-wise validation set
    best_model_name = min(comparison_results.keys(), key=lambda k: comparison_results[k]["validation_metrics"]["rmse"])
    best_model = fitted_models[best_model_name]
    logger.info(f"Selected best model: {best_model_name}")

    # Refit best model on full training set (all 100 training engines) for production deployment
    full_scaler = StandardScaler()
    X_train_full_scaled = full_scaler.fit_transform(X_train_full)
    best_model.fit(X_train_full_scaled, y_train_full)

    # Evaluate on held-out NASA Test Set
    X_test_full, _ = extract_features(test_df, dataset=ds, mode=feature_mode)
    X_test_full_scaled = full_scaler.transform(X_test_full)
    y_test_full_pred = np.clip(best_model.predict(X_test_full_scaled), 0, None)

    # 1. Full trajectory test metrics
    test_metrics_all = evaluate_predictions(test_df["RUL"].values, y_test_full_pred)

    # 2. Benchmark evaluation on the final recorded cycle of each test engine (NASA standard)
    test_last_indices = test_df.groupby("unit_id")["cycle"].idxmax()
    y_test_last_true = test_df.loc[test_last_indices, "RUL"].values
    y_test_last_pred = y_test_full_pred[test_last_indices.values]
    test_metrics_last = evaluate_predictions(y_test_last_true, y_test_last_pred)

    logger.info(f"Held-out test set final-cycle metrics: {test_metrics_last}")
    logger.info(f"Held-out test set full-cycle metrics: {test_metrics_all}")

    # Feature Importance for best model
    feature_importance = {}
    if hasattr(best_model, "feature_importances_"):
        importances = best_model.feature_importances_
        feature_importance = dict(sorted(
            zip(feature_names, [round(float(x), 5) for x in importances]),
            key=lambda x: x[1], reverse=True
        ))
    elif hasattr(best_model, "coef_"):
        coefs = np.abs(best_model.coef_)
        feature_importance = dict(sorted(
            zip(feature_names, [round(float(x), 5) for x in coefs]),
            key=lambda x: x[1], reverse=True
        ))

    # Compile residual sample for plots (first 100 validation points)
    sample_size = min(150, len(y_val))
    val_sample_data = []
    for i in range(sample_size):
        val_sample_data.append({
            "actual": round(float(y_val[i]), 1),
            "predicted": round(float(val_predictions[best_model_name][i]), 1),
            "residual": round(float(val_predictions[best_model_name][i] - y_val[i]), 1)
        })

    # Test final cycle predictions comparison
    test_final_comparison = []
    for u_id, actual, pred in zip(test_df.loc[test_last_indices, "unit_id"], y_test_last_true, y_test_last_pred):
        test_final_comparison.append({
            "unit_id": int(u_id),
            "actual_rul": round(float(actual), 1),
            "predicted_rul": round(float(pred), 1),
            "error": round(float(pred - actual), 1)
        })

    # Save artifacts
    models_dir = get_models_dir()
    joblib.dump(best_model, models_dir / f"best_model_{ds}.joblib")
    joblib.dump(full_scaler, models_dir / f"scaler_{ds}.joblib")

    if ds == "FD001":
        joblib.dump(best_model, models_dir / "best_model.joblib")
        joblib.dump(full_scaler, models_dir / "scaler.joblib")

    metadata = {
        "dataset": ds,
        "selected_model": best_model_name,
        "feature_mode": feature_mode,
        "window_size": 5,
        "rul_cap": rul_cap,
        "feature_names": feature_names,
        "models_comparison": comparison_results,
        "test_metrics_last_cycle": test_metrics_last,
        "test_metrics_all_cycles": test_metrics_all,
        "feature_importance": feature_importance,
        "validation_strategy": {
            "type": "Engine-Wise Group Split",
            "train_engines_count": len(train_units_split),
            "val_engines_count": len(val_units),
            "random_state": random_state,
            "train_engines": [int(u) for u in train_units_split],
            "val_engines": [int(u) for u in val_units]
        },
        "sample_residuals": val_sample_data,
        "test_final_comparison": test_final_comparison
    }

    with open(models_dir / f"model_metadata_{ds}.json", "w") as f:
        json.dump(metadata, f, indent=2)

    if ds == "FD001":
        with open(models_dir / "model_metadata.json", "w") as f:
            json.dump(metadata, f, indent=2)

    logger.info(f"Artifacts for {ds} saved to {models_dir}")
    return metadata

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    # Train both FD001 and FD002
    train_and_compare_models(dataset="FD001")
    train_and_compare_models(dataset="FD002")
