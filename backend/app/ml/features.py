import pandas as pd
import numpy as np
from typing import List, Tuple, Dict, Any
from sklearn.preprocessing import StandardScaler

ACTIVE_SENSORS = [
    "sensor_2", "sensor_3", "sensor_4", "sensor_6", "sensor_7",
    "sensor_8", "sensor_9", "sensor_11", "sensor_12", "sensor_13",
    "sensor_14", "sensor_15", "sensor_17", "sensor_20", "sensor_21"
]
ACTIVE_SETTINGS = ["setting_1", "setting_2"]
BASELINE_FEATURES = ACTIVE_SETTINGS + ACTIVE_SENSORS

CONSTANT_OR_NOISY_FEATURES = [
    "setting_3", "sensor_1", "sensor_5", "sensor_10",
    "sensor_16", "sensor_18", "sensor_19"
]

ALL_24_INPUT_COLS = [f"setting_{i}" for i in range(1, 4)] + [f"sensor_{i}" for i in range(1, 22)]

def get_base_features(dataset: str = "FD001") -> List[str]:
    """Returns informative baseline features for the selected dataset."""
    if dataset.upper() == "FD002":
        return list(ALL_24_INPUT_COLS)
    return list(BASELINE_FEATURES)

def extract_features(
    df: pd.DataFrame,
    dataset: str = "FD001",
    mode: str = "engineered",
    window_size: int = 5
) -> Tuple[pd.DataFrame, List[str]]:
    """
    Extracts features for modeling without data leakage.
    - If mode == 'baseline': uses raw informative sensors + settings.
    - If mode == 'engineered': adds per-engine rolling means, rolling standard deviations,
      and lag differences (current - rolling_mean), computed sequentially along cycles per unit_id.
    """
    df_sorted = df.sort_values(by=["unit_id", "cycle"]).copy()
    base_feats = get_base_features(dataset)

    if mode == "baseline":
        feature_cols = [col for col in base_feats if col in df_sorted.columns]
        return df_sorted[feature_cols].copy(), feature_cols

    # Mode == 'engineered'
    feature_dfs = [df_sorted[base_feats].copy()]
    feature_cols = list(base_feats)

    # Compute rolling means and stds grouped by unit_id
    grouped = df_sorted.groupby("unit_id")[base_feats]

    # Rolling Mean
    rolling_mean = grouped.rolling(window=window_size, min_periods=1).mean().reset_index(level=0, drop=True)
    rolling_mean.columns = [f"{col}_mean{window_size}" for col in base_feats]
    feature_dfs.append(rolling_mean)
    feature_cols.extend(rolling_mean.columns.tolist())

    # Rolling Std
    rolling_std = grouped.rolling(window=window_size, min_periods=1).std().reset_index(level=0, drop=True).fillna(0.0)
    rolling_std.columns = [f"{col}_std{window_size}" for col in base_feats]
    feature_dfs.append(rolling_std)
    feature_cols.extend(rolling_std.columns.tolist())

    # Trend / Delta (current - rolling mean)
    delta = df_sorted[base_feats] - rolling_mean.values
    delta.columns = [f"{col}_delta{window_size}" for col in base_feats]
    feature_dfs.append(delta)
    feature_cols.extend(delta.columns.tolist())

    features_df = pd.concat(feature_dfs, axis=1)
    # Ensure index matches df_sorted
    features_df.index = df_sorted.index
    return features_df, feature_cols

def build_single_row_engineered_features(
    row_dict: Dict[str, float],
    dataset: str = "FD001",
    window_history: List[Dict[str, float]] | None = None,
    window_size: int = 5
) -> Tuple[np.ndarray, List[str]]:
    """
    Constructs feature vector for a single prediction request.
    If window_history is provided, calculates exact rolling statistics over the recent window.
    If no history is available, uses the single row with appropriate zero-deviation imputation.
    """
    base_feats = get_base_features(dataset)
    if window_history and len(window_history) > 0:
        history_rows = list(window_history) + [row_dict]
        df_hist = pd.DataFrame(history_rows)
        if "unit_id" not in df_hist.columns:
            df_hist["unit_id"] = 1
        if "cycle" not in df_hist.columns:
            df_hist["cycle"] = range(1, len(df_hist) + 1)
        
        feats_df, feature_cols = extract_features(df_hist, dataset=dataset, mode="engineered", window_size=window_size)
        latest_vec = feats_df.iloc[-1].values
        return latest_vec.reshape(1, -1), feature_cols
    else:
        # Single row snapshot: mean = value, std = 0, delta = 0
        feats = []
        feature_cols = []
        # Raw
        for col in base_feats:
            val = float(row_dict.get(col, 0.0))
            feats.append(val)
            feature_cols.append(col)
        # Mean
        for col in base_feats:
            val = float(row_dict.get(col, 0.0))
            feats.append(val)
            feature_cols.append(f"{col}_mean{window_size}")
        # Std (0.0 for single observation)
        for col in base_feats:
            feats.append(0.0)
            feature_cols.append(f"{col}_std{window_size}")
        # Delta (0.0 for single observation)
        for col in base_feats:
            feats.append(0.0)
            feature_cols.append(f"{col}_delta{window_size}")
        
        return np.array(feats, dtype=float).reshape(1, -1), feature_cols
