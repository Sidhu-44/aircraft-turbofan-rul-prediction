import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
import joblib
import numpy as np
import pandas as pd
import shap

from app.ml.features import build_single_row_engineered_features, ALL_24_INPUT_COLS
from app.ml.trainer import get_models_dir

logger = logging.getLogger(__name__)

class Predictor:
    def __init__(self):
        self._models = {}
        self._scalers = {}
        self._metadata = {}
        self._explainers = {}
        self._feature_names = {}
        self.load_artifacts("FD001")
        # Try loading FD002 if exists
        try:
            self.load_artifacts("FD002")
        except Exception:
            pass

    @property
    def model(self):
        return self._models.get("FD001")

    @property
    def scaler(self):
        return self._scalers.get("FD001")

    @property
    def metadata(self):
        return self._metadata.get("FD001")

    @property
    def explainer(self):
        return self._explainers.get("FD001")

    @property
    def feature_names(self):
        return self._feature_names.get("FD001", [])

    def get_metadata(self, dataset: str = "FD001"):
        ds = dataset.upper()
        if ds not in self._metadata:
            self.load_artifacts(ds)
        return self._metadata.get(ds, self._metadata.get("FD001"))

    def load_artifacts(self, dataset: str = "FD001"):
        ds = dataset.upper()
        models_dir = get_models_dir()
        
        # Check dataset specific files first
        model_file = models_dir / f"best_model_{ds}.joblib"
        scaler_file = models_dir / f"scaler_{ds}.joblib"
        meta_file = models_dir / f"model_metadata_{ds}.json"

        if not model_file.exists():
            model_file = models_dir / "best_model.joblib"
            scaler_file = models_dir / "scaler.joblib"
            meta_file = models_dir / "model_metadata.json"

        if not (model_file.exists() and scaler_file.exists() and meta_file.exists()):
            logger.warning(f"Model artifacts for {ds} not found. Please train models first.")
            return

        loaded_model = joblib.load(model_file)
        loaded_scaler = joblib.load(scaler_file)
        with open(meta_file, "r") as f:
            loaded_meta = json.load(f)

        self._models[ds] = loaded_model
        self._scalers[ds] = loaded_scaler
        self._metadata[ds] = loaded_meta
        self._feature_names[ds] = loaded_meta.get("feature_names", [])

        try:
            model_class = loaded_model.__class__.__name__.lower()
            if "xgb" in model_class or "forest" in model_class or "gradient" in model_class or "tree" in model_class:
                self._explainers[ds] = shap.TreeExplainer(loaded_model)
            else:
                self._explainers[ds] = None
        except Exception as e:
            logger.warning(f"Could not initialize SHAP explainer for {ds}: {e}")
            self._explainers[ds] = None

    def get_maintenance_status(self, rul: float) -> str:
        """
        Thresholds:
        - Critical: RUL <= 10 cycles
        - Warning: 10 < RUL <= 30 cycles
        - Healthy: RUL > 30 cycles
        """
        if rul <= 10.0:
            return "Critical"
        elif rul <= 30.0:
            return "Warning"
        return "Healthy"

    def predict_single(
        self,
        unit_id: int,
        cycle: int,
        sensor_data: Dict[str, float],
        dataset: str = "FD001",
        window_history: Optional[List[Dict[str, float]]] = None,
        include_shap: bool = True
    ) -> Dict[str, Any]:
        ds = dataset.upper()
        if ds not in self._models or ds not in self._scalers:
            self.load_artifacts(ds)
            if ds not in self._models:
                # Fallback to default
                ds = "FD001"

        model = self._models.get(ds, self.model)
        scaler = self._scalers.get(ds, self.scaler)
        meta = self._metadata.get(ds, self.metadata) or {}
        feature_names = self._feature_names.get(ds, self.feature_names)
        explainer = self._explainers.get(ds, self.explainer)

        if model is None or scaler is None:
            raise RuntimeError(f"ML Model for {ds} is not trained or loaded.")

        row_dict = {
            "unit_id": unit_id,
            "cycle": cycle,
            **sensor_data
        }

        X_raw, feat_cols = build_single_row_engineered_features(
            row_dict=row_dict,
            dataset=ds,
            window_history=window_history,
            window_size=5
        )

        X_df = pd.DataFrame(X_raw, columns=feature_names)
        X_scaled = scaler.transform(X_df)
        raw_pred = float(model.predict(X_scaled)[0])
        clamped_rul = float(np.clip(raw_pred, 0.0, None))
        failure_cycle = float(cycle + clamped_rul)
        status = self.get_maintenance_status(clamped_rul)

        # Compute SHAP or linear explanation if requested
        contributions = []
        if include_shap:
            if explainer is not None:
                try:
                    shap_vals = explainer.shap_values(X_scaled)
                    if isinstance(shap_vals, list):
                        shap_vals = shap_vals[0]
                    vals = shap_vals[0]

                    paired = []
                    for name, sv, raw_v in zip(feature_names, vals, X_raw[0]):
                        paired.append({
                            "feature": name,
                            "shap_value": round(float(sv), 4),
                            "input_value": round(float(raw_v), 4)
                        })
                    paired.sort(key=lambda x: abs(x["shap_value"]), reverse=True)
                    contributions = paired[:8]
                except Exception as e:
                    logger.warning(f"Could not compute SHAP values: {e}")
            elif hasattr(model, "coef_"):
                try:
                    coefs = model.coef_
                    vals = coefs * X_scaled[0]
                    paired = []
                    for name, sv, raw_v in zip(feature_names, vals, X_raw[0]):
                        paired.append({
                            "feature": name,
                            "shap_value": round(float(sv), 4),
                            "input_value": round(float(raw_v), 4)
                        })
                    paired.sort(key=lambda x: abs(x["shap_value"]), reverse=True)
                    contributions = paired[:8]
                except Exception as e:
                    logger.warning(f"Could not compute linear feature contributions: {e}")

        history_length = len(window_history) + 1 if window_history else 1

        return {
            "unit_id": unit_id,
            "current_cycle": cycle,
            "dataset": ds,
            "predicted_rul": round(clamped_rul, 2),
            "raw_predicted_rul": round(raw_pred, 2),
            "estimated_failure_cycle": round(failure_cycle, 2),
            "maintenance_status": status,
            "model_name": meta.get("selected_model", "XGBoost"),
            "model_version": "1.0.0",
            "history_window_used": history_length,
            "feature_contributions": contributions,
            "disclaimer": "Research prototype trained on simulated NASA C-MAPSS data. Not certified for flight operations or aircraft maintenance decision-making."
        }

# Singleton instance
predictor = Predictor()
