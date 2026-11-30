import pandas as pd
import numpy as np
from typing import Dict, Any, List
from app.ml.data_loader import load_cmapss_data, compute_rul_labels, CONSTANT_SENSORS
from app.ml.features import ACTIVE_SENSORS, ACTIVE_SETTINGS
from app.ml.predict import predictor

SENSOR_METADATA = {
    "sensor_1": {"description": "Total temperature at fan inlet", "unit": "°R", "subsystem": "Fan / Inlet"},
    "sensor_2": {"description": "LPC outlet temperature", "unit": "°R", "subsystem": "Low Pressure Compressor"},
    "sensor_3": {"description": "HPC outlet temperature", "unit": "°R", "subsystem": "High Pressure Compressor"},
    "sensor_4": {"description": "LPT outlet temperature", "unit": "°R", "subsystem": "Low Pressure Turbine"},
    "sensor_5": {"description": "Fan inlet pressure", "unit": "psia", "subsystem": "Fan / Inlet"},
    "sensor_6": {"description": "Bypass-duct pressure", "unit": "psia", "subsystem": "Bypass Duct"},
    "sensor_7": {"description": "HPC outlet pressure", "unit": "psia", "subsystem": "High Pressure Compressor"},
    "sensor_8": {"description": "Physical fan speed", "unit": "rpm", "subsystem": "Rotary / Fan"},
    "sensor_9": {"description": "Physical core speed", "unit": "rpm", "subsystem": "Rotary / Core"},
    "sensor_10": {"description": "Engine pressure ratio (P50/P2)", "unit": "ratio", "subsystem": "Combustor / Turbine"},
    "sensor_11": {"description": "HPC static pressure", "unit": "psia", "subsystem": "High Pressure Compressor"},
    "sensor_12": {"description": "Ratio of fuel flow to Ps30", "unit": "pps/psia", "subsystem": "Fuel System"},
    "sensor_13": {"description": "Corrected fan speed", "unit": "rpm", "subsystem": "Rotary / Fan"},
    "sensor_14": {"description": "Corrected core speed", "unit": "rpm", "subsystem": "Rotary / Core"},
    "sensor_15": {"description": "Bypass ratio", "unit": "ratio", "subsystem": "Bypass Duct"},
    "sensor_16": {"description": "Burner fuel-air ratio", "unit": "ratio", "subsystem": "Combustor"},
    "sensor_17": {"description": "Bleed enthalpy", "unit": "BTU/lbm", "subsystem": "Bleed System"},
    "sensor_18": {"description": "Demanded fan speed", "unit": "rpm", "subsystem": "Control System"},
    "sensor_19": {"description": "Demanded corrected fan speed", "unit": "rpm", "subsystem": "Control System"},
    "sensor_20": {"description": "HPT coolant bleed", "unit": "lbm/s", "subsystem": "Cooling System"},
    "sensor_21": {"description": "LPT coolant bleed", "unit": "lbm/s", "subsystem": "Cooling System"},
}

class AnalyticsService:
    def __init__(self):
        self._datasets = {}
        self._cached_summaries = {}
        self._cached_sensor_analytics = {}

    def _ensure_data(self, dataset: str = "FD001"):
        ds = dataset.upper()
        if ds not in self._datasets:
            raw_train, raw_test, rul_df = load_cmapss_data(dataset=ds)
            train_df, test_df = compute_rul_labels(raw_train, raw_test, rul_df)
            self._datasets[ds] = {
                "train": train_df,
                "test": test_df,
                "rul": rul_df
            }

    def get_dataset_summary(self, dataset: str = "FD001") -> Dict[str, Any]:
        ds = dataset.upper()
        self._ensure_data(ds)
        if ds in self._cached_summaries:
            return self._cached_summaries[ds]

        train_df = self._datasets[ds]["train"]
        test_df = self._datasets[ds]["test"]
        train_ruls = train_df["RUL"].values

        test_latest = test_df.groupby("unit_id").last()
        test_ruls = test_latest["RUL"].values

        crit = int(np.sum(test_ruls <= 10))
        warn = int(np.sum((test_ruls > 10) & (test_ruls <= 30)))
        healthy = int(np.sum(test_ruls > 30))

        counts, bin_edges = np.histogram(train_ruls, bins=12)
        bins_data = [
            {"range": f"{int(bin_edges[i])}-{int(bin_edges[i+1])}", "count": int(counts[i])}
            for i in range(len(counts))
        ]

        constant_feats = (CONSTANT_SENSORS + ["setting_3"]) if ds == "FD001" else []
        informative_feats = (ACTIVE_SETTINGS + ACTIVE_SENSORS) if ds == "FD001" else [f"setting_{i}" for i in range(1, 4)] + [f"sensor_{i}" for i in range(1, 22)]

        summary = {
            "dataset": ds,
            "train_engines": int(train_df["unit_id"].nunique()),
            "test_engines": int(test_df["unit_id"].nunique()),
            "train_records": int(len(train_df)),
            "test_records": int(len(test_df)),
            "columns_count": 26,
            "columns": list(train_df.columns[:26]),
            "constant_features": constant_feats,
            "informative_features": informative_feats,
            "rul_distribution": {
                "min": float(train_ruls.min()),
                "max": float(train_ruls.max()),
                "mean": round(float(train_ruls.mean()), 2),
                "std": round(float(train_ruls.std()), 2),
                "histogram": bins_data
            },
            "status_distribution": {
                "Critical": crit,
                "Warning": warn,
                "Healthy": healthy
            }
        }
        self._cached_summaries[ds] = summary
        return summary

    def get_sensor_analytics(self, dataset: str = "FD001") -> Dict[str, Any]:
        ds = dataset.upper()
        self._ensure_data(ds)
        if ds in self._cached_sensor_analytics:
            return self._cached_sensor_analytics[ds]

        train_df = self._datasets[ds]["train"]
        sensors = []
        is_fd1 = (ds == "FD001")

        for i in range(1, 22):
            s_name = f"sensor_{i}"
            meta = SENSOR_METADATA.get(s_name, {"description": "Sensor", "unit": "", "subsystem": "Engine"})
            series = train_df[s_name]
            is_const = is_fd1 and (s_name in CONSTANT_SENSORS)

            corr = 0.0
            if not is_const:
                corr = float(train_df[[s_name, "RUL"]].corr().iloc[0, 1])

            sensors.append({
                "name": s_name,
                "description": meta["description"],
                "unit": meta["unit"],
                "subsystem": meta["subsystem"],
                "mean": round(float(series.mean()), 3),
                "std": round(float(series.std()), 4),
                "min": round(float(series.min()), 3),
                "max": round(float(series.max()), 3),
                "is_constant": bool(is_const),
                "correlation_with_rul": round(corr, 3)
            })

        cols_for_corr = ["RUL"] + (ACTIVE_SENSORS if is_fd1 else [f"sensor_{i}" for i in range(1, 22)])
        corr_matrix_df = train_df[cols_for_corr].corr().round(3)
        corr_matrix = corr_matrix_df.to_dict()

        result = {
            "dataset": ds,
            "sensors": sensors,
            "correlation_matrix": corr_matrix
        }
        self._cached_sensor_analytics[ds] = result
        return result

    def get_engine_history(self, unit_id: int, dataset: str = "FD001", is_test: bool = True) -> Dict[str, Any]:
        ds = dataset.upper()
        self._ensure_data(ds)
        source_df = self._datasets[ds]["test"] if is_test else self._datasets[ds]["train"]
        engine_df = source_df[source_df["unit_id"] == unit_id].sort_values("cycle")

        if len(engine_df) == 0:
            raise ValueError(f"Engine unit {unit_id} not found in {ds} {'test' if is_test else 'train'} dataset.")

        cycles_data = []
        history_window = []
        n_rows = len(engine_df)

        for idx, (_, row) in enumerate(engine_df.iterrows()):
            c = int(row["cycle"])
            r_dict = row.to_dict()
            is_last = (idx == n_rows - 1)

            pred = predictor.predict_single(
                unit_id=unit_id,
                cycle=c,
                sensor_data=r_dict,
                dataset=ds,
                window_history=history_window[-4:] if len(history_window) >= 1 else None,
                include_shap=is_last  # Fast: only compute SHAP on final cycle
            )
            history_window.append(r_dict)

            cycles_data.append({
                "cycle": c,
                "rul": round(float(row["RUL"]), 1) if "RUL" in row else None,
                "predicted_rul": pred["predicted_rul"],
                "setting_1": round(float(row["setting_1"]), 4),
                "setting_2": round(float(row["setting_2"]), 4),
                "sensor_2": round(float(row["sensor_2"]), 2),
                "sensor_3": round(float(row["sensor_3"]), 2),
                "sensor_4": round(float(row["sensor_4"]), 2),
                "sensor_7": round(float(row["sensor_7"]), 2),
                "sensor_8": round(float(row["sensor_8"]), 2),
                "sensor_9": round(float(row["sensor_9"]), 2),
                "sensor_11": round(float(row["sensor_11"]), 2),
                "sensor_12": round(float(row["sensor_12"]), 2),
                "sensor_13": round(float(row["sensor_13"]), 2),
                "sensor_14": round(float(row["sensor_14"]), 2),
                "sensor_15": round(float(row["sensor_15"]), 4),
                "sensor_17": round(float(row["sensor_17"]), 2),
                "sensor_20": round(float(row["sensor_20"]), 2),
                "sensor_21": round(float(row["sensor_21"]), 4),
            })

        latest_pred = cycles_data[-1]["predicted_rul"]
        status = predictor.get_maintenance_status(latest_pred)
        ground_truth_end = cycles_data[-1]["rul"]

        return {
            "unit_id": unit_id,
            "dataset": ds,
            "is_test_engine": is_test,
            "total_cycles": len(cycles_data),
            "final_cycle": cycles_data[-1]["cycle"],
            "current_maintenance_status": status,
            "predicted_rul_at_end": latest_pred,
            "ground_truth_rul_at_end": ground_truth_end,
            "cycle_history": cycles_data
        }

analytics_service = AnalyticsService()
