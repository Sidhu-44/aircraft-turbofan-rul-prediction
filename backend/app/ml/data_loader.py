import os
from pathlib import Path
from typing import Tuple, Dict, Any
import pandas as pd
import numpy as np

# Column definition for NASA C-MAPSS dataset
COLUMN_NAMES = ["unit_id", "cycle"]
for i in range(1, 4):
    COLUMN_NAMES.append(f"setting_{i}")
for i in range(1, 22):
    COLUMN_NAMES.append(f"sensor_{i}")

assert len(COLUMN_NAMES) == 26

# Constant / invariant sensors in FD001 (standard domain knowledge verified via variance analysis)
CONSTANT_SENSORS = ["sensor_1", "sensor_5", "sensor_10", "sensor_16", "sensor_18", "sensor_19"]
SETTINGS = ["setting_1", "setting_2", "setting_3"]
INFORMATIVE_SENSORS = [s for s in [f"sensor_{i}" for i in range(1, 22)] if s not in CONSTANT_SENSORS]

def get_default_data_dir() -> Path:
    """Returns the default dataset directory relative to project root."""
    base_dir = Path(__file__).resolve().parent.parent.parent.parent
    data_dir = base_dir / "data" / "CMAPSSData"
    return data_dir

def load_cmapss_data(data_dir: Path | str | None = None, dataset: str = "FD001") -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    r"""
    Loads train_{dataset}.txt, test_{dataset}.txt, and RUL_{dataset}.txt strictly following NASA C-MAPSS specification:
    - header=None
    - sep=r"\s+"
    - exactly 26 columns
    - dataset FD001: 20,631 train rows, 13,096 test rows, 100 RUL labels
    - dataset FD002: 53,759 train rows, 33,991 test rows, 259 RUL labels
    """
    if data_dir is None:
        data_dir = get_default_data_dir()
    else:
        data_dir = Path(data_dir)

    ds = dataset.upper()
    train_path = data_dir / f"train_{ds}.txt"
    test_path = data_dir / f"test_{ds}.txt"
    rul_path = data_dir / f"RUL_{ds}.txt"

    if not train_path.exists():
        raise FileNotFoundError(f"Training file not found at {train_path}")
    if not test_path.exists():
        raise FileNotFoundError(f"Testing file not found at {test_path}")
    if not rul_path.exists():
        raise FileNotFoundError(f"RUL file not found at {rul_path}")

    # Load with whitespace delimiter and no header
    train_df = pd.read_csv(train_path, sep=r"\s+", header=None)
    test_df = pd.read_csv(test_path, sep=r"\s+", header=None)
    rul_df = pd.read_csv(rul_path, sep=r"\s+", header=None, names=["RUL"])

    # If extra columns exist due to trailing spaces, slice first 26 columns
    if train_df.shape[1] > 26:
        train_df = train_df.iloc[:, :26]
    if test_df.shape[1] > 26:
        test_df = test_df.iloc[:, :26]

    # Assign column names
    train_df.columns = COLUMN_NAMES
    test_df.columns = COLUMN_NAMES

    # Validation assertions depending on dataset
    assert train_df.shape[1] == 26, f"Expected 26 columns in train_df, got {train_df.shape[1]}"
    assert test_df.shape[1] == 26, f"Expected 26 columns in test_df, got {test_df.shape[1]}"

    if ds == "FD001":
        assert train_df["unit_id"].nunique() == 100, f"Expected 100 units in train_df, got {train_df['unit_id'].nunique()}"
        assert test_df["unit_id"].nunique() == 100, f"Expected 100 units in test_df, got {test_df['unit_id'].nunique()}"
        assert len(rul_df) == test_df["unit_id"].nunique(), f"Expected {test_df['unit_id'].nunique()} RUL labels, got {len(rul_df)}"
        assert len(train_df) == 20631, f"Expected 20631 rows in train_df, got {len(train_df)}"
        assert len(test_df) == 13096, f"Expected 13096 rows in test_df, got {len(test_df)}"
        assert len(rul_df) == 100, f"Expected 100 rows in rul_df, got {len(rul_df)}"
    elif ds == "FD002":
        assert train_df["unit_id"].nunique() == 260, f"Expected 260 units in train_df, got {train_df['unit_id'].nunique()}"
        assert test_df["unit_id"].nunique() == 259, f"Expected 259 units in test_df, got {test_df['unit_id'].nunique()}"
        assert len(rul_df) == test_df["unit_id"].nunique(), f"Expected {test_df['unit_id'].nunique()} RUL labels, got {len(rul_df)}"
        assert len(train_df) == 53759, f"Expected 53759 rows in train_df, got {len(train_df)}"
        assert len(test_df) == 33991, f"Expected 33991 rows in test_df, got {len(test_df)}"
        assert len(rul_df) == 259, f"Expected 259 rows in rul_df, got {len(rul_df)}"

    # Ensure integer types for unit_id and cycle
    train_df["unit_id"] = train_df["unit_id"].astype(int)
    train_df["cycle"] = train_df["cycle"].astype(int)
    test_df["unit_id"] = test_df["unit_id"].astype(int)
    test_df["cycle"] = test_df["cycle"].astype(int)

    return train_df, test_df, rul_df

def compute_rul_labels(train_df: pd.DataFrame, test_df: pd.DataFrame, rul_df: pd.DataFrame, rul_cap: float | None = None) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Computes ground-truth RUL labels for both training and test datasets.
    - Training: calculated per-engine as max_cycle(unit_id) - cycle
    - Test: constructed using test_max_cycle + final_rul - cycle
    - Optional piecewise-linear cap (e.g. 125 cycles) for RUL degradation model experimentation.
    """
    train = train_df.copy()
    test = test_df.copy()

    # Per-engine training RUL
    max_cycle = train.groupby("unit_id")["cycle"].transform("max")
    train["RUL"] = max_cycle - train["cycle"]

    # Test RUL
    test_max_cycle = test.groupby("unit_id")["cycle"].max().sort_index()
    assert len(test_max_cycle) == len(rul_df)
    final_rul = dict(zip(test_max_cycle.index, rul_df["RUL"]))

    test["RUL"] = (
        test["unit_id"].map(test_max_cycle)
        - test["cycle"]
        + test["unit_id"].map(final_rul)
    )

    if rul_cap is not None and rul_cap > 0:
        train["RUL_capped"] = train["RUL"].clip(upper=rul_cap)
        test["RUL_capped"] = test["RUL"].clip(upper=rul_cap)

    return train, test
