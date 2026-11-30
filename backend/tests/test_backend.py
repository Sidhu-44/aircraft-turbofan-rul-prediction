import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

import pytest
import numpy as np
import pandas as pd
from app.ml.data_loader import load_cmapss_data, compute_rul_labels, COLUMN_NAMES
from app.ml.features import extract_features, build_single_row_engineered_features, BASELINE_FEATURES
from app.ml.metrics import compute_phm08_score, evaluate_predictions
from app.db.database import init_db

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session", autouse=True)
def setup_test_env():
    """Initialize the SQLite database once per test session."""
    init_db()


@pytest.fixture(scope="session")
def api_client():
    """
    Return a TestClient whose lifespan (DB init + model load) is run
    correctly via the context-manager form.  This avoids the Windows/asyncio
    hang that occurs when the client is created at module level.
    """
    import warnings
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    from starlette.testclient import TestClient
    from app.main import app
    with TestClient(app, raise_server_exceptions=True) as client:
        yield client


# ---------------------------------------------------------------------------
# Unit tests (no HTTP client needed)
# ---------------------------------------------------------------------------

def test_dataset_loading_and_columns():
    train_df, test_df, rul_df = load_cmapss_data()

    # Exact 26 column requirement
    assert len(train_df.columns) == 26
    assert len(test_df.columns) == 26
    assert list(train_df.columns) == COLUMN_NAMES
    assert list(test_df.columns) == COLUMN_NAMES

    # Row counts requirement
    assert len(train_df) == 20631
    assert len(test_df) == 13096
    assert len(rul_df) == 100

    # Unique engines
    assert train_df["unit_id"].nunique() == 100
    assert test_df["unit_id"].nunique() == 100


def test_rul_construction_and_alignment():
    train_df, test_df, rul_df = load_cmapss_data()
    train_df, test_df = compute_rul_labels(train_df, test_df, rul_df)

    assert "RUL" in train_df.columns
    assert "RUL" in test_df.columns

    # For training data, min RUL per unit must reach 0 at its max cycle
    min_train_rul = train_df.groupby("unit_id")["RUL"].min()
    assert (min_train_rul == 0).all()

    # For test data, max cycle RUL must equal rul_df for each unit_id
    test_max_indices = test_df.groupby("unit_id")["cycle"].idxmax()
    test_last_ruls = test_df.loc[test_max_indices, "RUL"].values
    assert np.allclose(test_last_ruls, rul_df["RUL"].values)


def test_feature_engineering_no_leakage():
    train_df, _, _ = load_cmapss_data()
    feats, cols = extract_features(train_df.iloc[:200], mode="engineered")
    assert len(feats) == 200
    assert "sensor_2_mean5" in cols
    assert "sensor_2_std5" in cols
    assert "sensor_2_delta5" in cols


def test_phm08_score_asymmetry():
    # Asymmetry property: late prediction (d > 0) must be penalized more than early prediction (d < 0)
    y_true = np.array([100.0, 100.0])
    y_pred_early = np.array([90.0, 90.0])   # error = -10 (early)
    y_pred_late = np.array([110.0, 110.0])  # error = +10 (late)

    score_early = compute_phm08_score(y_true, y_pred_early)
    score_late = compute_phm08_score(y_true, y_pred_late)

    # Verify late penalty is greater
    assert score_late > score_early
    assert score_early > 0
    assert score_late > 0


# ---------------------------------------------------------------------------
# Integration tests (require a running lifespan / loaded model)
# ---------------------------------------------------------------------------

def test_health_endpoint(api_client):
    response = api_client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["model_loaded"] is True
    assert data["dataset_available"] is True


def test_dataset_summary_endpoint(api_client):
    response = api_client.get("/api/dataset/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["train_engines"] == 100
    assert data["test_engines"] == 100
    assert data["train_records"] == 20631
    assert data["test_records"] == 13096


def test_models_metrics_endpoint(api_client):
    response = api_client.get("/api/models/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "selected_model" in data
    assert "models_comparison" in data
    assert "test_metrics_last_cycle" in data
    assert data["test_metrics_last_cycle"]["rmse"] > 0


def test_manual_prediction_and_persistence(api_client):
    payload = {
        "unit_id": 1,
        "cycle": 100,
        "setting_1": -0.0005,
        "setting_2": 0.0002,
        "setting_3": 100.0,
        "sensor_1": 518.67,
        "sensor_2": 642.50,
        "sensor_3": 1590.20,
        "sensor_4": 1405.30,
        "sensor_5": 14.62,
        "sensor_6": 21.61,
        "sensor_7": 553.80,
        "sensor_8": 2388.08,
        "sensor_9": 9050.40,
        "sensor_10": 1.30,
        "sensor_11": 47.50,
        "sensor_12": 521.40,
        "sensor_13": 2388.05,
        "sensor_14": 8135.20,
        "sensor_15": 8.43,
        "sensor_16": 0.03,
        "sensor_17": 393.0,
        "sensor_18": 2388.0,
        "sensor_19": 100.0,
        "sensor_20": 38.90,
        "sensor_21": 23.35
    }

    response = api_client.post("/api/predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "predicted_rul" in data
    assert data["predicted_rul"] >= 0
    assert "maintenance_status" in data
    assert data["maintenance_status"] in ["Critical", "Warning", "Healthy"]
    assert "id" in data

    # Verify persistence via predictions history
    hist_resp = api_client.get("/api/predictions?limit=5")
    assert hist_resp.status_code == 200
    hist_data = hist_resp.json()
    assert hist_data["total"] >= 1


def test_file_upload_validation_and_prediction(api_client):
    # Valid CSV content
    csv_content = (
        "unit_id,cycle,setting_1,setting_2,setting_3,"
        + ",".join([f"sensor_{i}" for i in range(1, 22)])
        + "\n"
        + "1,1,-0.0007,-0.0004,100.0,518.67,641.82,1589.70,1400.60,14.62,21.61,554.36,2388.06,9046.19,1.30,47.47,521.66,2388.02,8138.62,8.4195,0.03,392,2388,100,39.06,23.4190\n"
        + "1,2,0.0019,-0.0003,100.0,518.67,642.15,1591.82,1403.14,14.62,21.61,553.75,2388.04,9044.07,1.30,47.49,522.28,2388.07,8131.49,8.4318,0.03,392,2388,100,39.00,23.4236\n"
    )

    response = api_client.post(
        "/api/predict/upload",
        files={"file": ("test_upload.csv", csv_content.encode("utf-8"), "text/csv")}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_records"] == 2
    assert data["unique_engines"] == 1
    assert len(data["engine_predictions"]) == 1
    assert data["engine_predictions"][0]["max_cycle"] == 2


def test_invalid_file_upload(api_client):
    # Invalid extension
    response = api_client.post(
        "/api/predict/upload",
        files={"file": ("malicious.exe", b"invalid data", "application/octet-stream")}
    )
    assert response.status_code == 400
