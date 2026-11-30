import numpy as np
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from typing import Dict, Any

def compute_phm08_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """
    Computes the official NASA PHM08 data challenge scoring function.
    Error d = y_pred - y_true
    - If d < 0 (early prediction: predicted failure is sooner than actual, conservative):
      score = exp(-d / 13) - 1
    - If d >= 0 (late prediction: predicted failure is later than actual, dangerous):
      score = exp(d / 10) - 1
    Late predictions are penalized more heavily because unanticipated failures are catastrophic in aviation.
    """
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    d = y_pred - y_true

    scores = np.where(d < 0, np.exp(-d / 13.0) - 1.0, np.exp(d / 10.0) - 1.0)
    # Avoid numerical overflow for extreme outliers by clipping if necessary
    scores = np.nan_to_num(scores, nan=1e6, posinf=1e6)
    return float(np.sum(scores))

def evaluate_predictions(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """
    Evaluates regression predictions using MAE, RMSE, R2, and NASA PHM08 score.
    """
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(root_mean_squared_error(y_true, y_pred))
    r2 = float(r2_score(y_true, y_pred))
    phm08 = compute_phm08_score(y_true, y_pred)

    return {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "r2": round(r2, 4),
        "phm08_score": round(phm08, 2),
    }
