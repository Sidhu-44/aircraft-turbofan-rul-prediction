# Aircraft Turbofan Engine Remaining Useful Life (RUL) Prediction Platform

A full-stack predictive maintenance platform for commercial aircraft turbofan engines built with **FastAPI**, **React**, **Vite**, **Tailwind CSS**, and **Scikit-Learn/XGBoost/SHAP**, trained on the official **NASA C-MAPSS FD001** dataset.

---

## 1. Project Overview

Predicting Remaining Useful Life (RUL) enables commercial airlines and defense fleet operators to transition from reactive or rigid schedule-based maintenance to proactive **predictive maintenance**. This minimizes unscheduled engine removals, mitigates in-flight shutdowns, and optimizes depot overhaul cycles.

This application is built with:
- **Actual NASA C-MAPSS data** (no mock or hardcoded statistics).
- **Engine-wise cross-validation** to eliminate temporal data leakage between cycles of the same engine.
- **Multiple supervised regression models** benchmarked using MAE, RMSE, R², and the official NASA PHM08 asymmetric prognostics scoring function.
- **Explainable AI (XAI)** powered by SHAP TreeExplainer for local feature attributions on every inference.
- **Direct dashboard access** without login or registration barriers.

---

## 2. Benchmark Model Performance Results

Models were evaluated using an **engine-wise split** (80 engines for training, 20 distinct engines for validation). The selected model was then evaluated on the official **held-out NASA test set** (100 engines with ground-truth labels from `RUL_FD001.txt`):

### Engine-Wise Validation Set (20 Engines, 4,142 Cycles)
| Algorithm | Val RMSE (Cycles) | Val MAE (Cycles) | Val R² Score | NASA PHM08 Score | Status |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Linear Regression** | 19.63 | 15.60 | 0.7786 | 26,257.08 | Baseline |
| **Random Forest Regressor** | 16.25 | 11.41 | 0.8482 | 33,641.71 | Evaluated |
| **Gradient Boosting Regressor** | 16.05 | 11.34 | 0.8519 | 31,110.56 | Evaluated |
| **XGBoost Regressor (Selected)** | **16.03** | **11.31** | **0.8523** | **31,288.44** | **Production Selected** |

### Held-Out NASA Test Benchmark (100 Engines, Final Cycle Protocol)
- **Test RMSE:** `18.06 cycles`
- **Test MAE:** `13.19 cycles`
- **Test R²:** `0.8111`
- **Test NASA PHM08 Asymmetric Score:** `885.22`

---

## 3. NASA PHM08 Asymmetric Metric

Prognostics errors are asymmetric: late predictions are far more dangerous than early predictions.
For error $d_i = \hat{y}_i - y_i$ (predicted RUL - actual RUL):

$$S_i = \begin{cases} \exp(-d_i / 13) - 1 & \text{if } d_i < 0 \text{ (Early Prediction, Conservative)} \\ \exp(d_i / 10) - 1 & \text{if } d_i \ge 0 \text{ (Late Prediction, Heavily Penalized)} \end{cases}$$

$$\text{Total Score } S = \sum_{i=1}^{N} S_i$$

Because $10 < 13$, positive errors (predicting an engine will survive longer than it actually does) are penalized exponentially faster, enforcing conservative maintenance scheduling.

---

## 4. Maintenance Status Demonstration Thresholds

- **Critical:** $\text{RUL} \le 10 \text{ cycles}$ (Immediate depot inspection / teardown required)
- **Warning:** $10 < \text{RUL} \le 30 \text{ cycles}$ (Schedule overhaul window)
- **Healthy:** $\text{RUL} > 30 \text{ cycles}$ (Normal flight dispatch)

*(Note: Demonstration thresholds for visualization; not official airworthiness standards).*

---

## 5. Repository Structure

```text
aircraft-turbofan-rul/
├── backend/
│   ├── app/
│   │   ├── api/             # Health, Dataset, Models, Predict, Engines, Predictions
│   │   ├── core/            # Configuration and settings
│   │   ├── db/              # SQLAlchemy SQLite models and session
│   │   ├── ml/              # Data loader, feature engineering, metrics, trainer, predictor
│   │   ├── schemas/         # Pydantic schemas for request/response validation
│   │   ├── services/        # Analytics and engine time-series service
│   │   └── main.py          # FastAPI application entrypoint
│   ├── tests/               # Pytest automated test suite (10 tests)
│   ├── pytest.ini
│   ├── requirements.txt
│   └── venv/
├── frontend/
│   ├── src/
│   │   ├── components/      # Sidebar, Navbar, StatusBadge
│   │   ├── pages/           # Dashboard, RulPrediction, EngineMonitoring,
│   │   │                    # SensorAnalytics, ModelPerformance, History, About
│   │   ├── services/        # Frontend API client
│   │   ├── App.jsx          # React router
│   │   ├── index.css        # Tailwind CSS dark theme
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── data/
│   └── CMAPSSData/
│       ├── train_FD001.txt   # 20,631 rows, 26 columns
│       ├── test_FD001.txt    # 13,096 rows, 26 columns
│       └── RUL_FD001.txt     # 100 ground truth labels
├── models/
│   ├── best_model.joblib     # Serialized XGBoost model
│   ├── scaler.joblib         # Fitted StandardScaler
│   └── model_metadata.json   # Benchmark metrics, SHAP importances, residuals
├── Dockerfile
├── docker-compose.yml
├── start_backend.bat
├── start_frontend.bat
├── run_tests.bat
├── .env.example
├── .gitignore
└── README.md
```

---

## 6. Setup and Execution (Windows & VS Code)

### Prerequisites
- Python 3.13 (or 3.11+)
- Node.js 18+ and npm

### Quick Start (Using Batch Scripts)

1. **Launch the Backend API Server:**
   Double-click `start_backend.bat` or run in terminal:
   ```powershell
   .\start_backend.bat
   ```
   The backend API will start at `http://127.0.0.1:8000`. Interactive docs are available at `http://127.0.0.1:8000/docs`.

2. **Launch the React Frontend:**
   Double-click `start_frontend.bat` or run in terminal:
   ```powershell
   .\start_frontend.bat
   ```
   Open `http://localhost:5173` in your browser. The app opens directly to the Dashboard.

3. **Run Automated Test Suite:**
   Double-click `run_tests.bat` or run:
   ```powershell
   cd backend
   .\venv\Scripts\python -m pytest -v
   ```

---

## 7. Manual Installation from Scratch

If you wish to re-install dependencies:

### Backend Setup:
```powershell
cd backend
py -3.13 -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python -m app.ml.trainer
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### Frontend Setup:
```powershell
cd frontend
npm install
npm run dev
```

---

## 8. Docker Deployment

To launch the entire platform via Docker Compose:

```bash
docker-compose up --build
```
- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000`

---

## 9. API Endpoints Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | System health, model status, and dataset availability |
| `GET` | `/api/dataset/summary` | Fleet statistics, RUL distribution histogram, constant features |
| `GET` | `/api/sensors/analytics` | 21 sensor statistics, standard deviations, and RUL correlations |
| `GET` | `/api/models` | List of models and current training state |
| `GET` | `/api/models/metrics` | Comparison table, validation strategy, residuals, feature importance |
| `POST` | `/api/models/train` | Asynchronous re-training and model cross-comparison |
| `POST` | `/api/predict` | Single manual sensor prediction with SHAP local explanations |
| `POST` | `/api/predict/upload` | Batch CSV or NASA-style TXT file upload and inference |
| `GET` | `/api/predict/template` | Downloadable 26-column CSV sample template |
| `GET` | `/api/engines` | List all engines in train or test fleet with cycles and status |
| `GET` | `/api/engines/{id}` | Telemetry time series, ground-truth RUL, and predicted RUL trajectory |
| `GET` | `/api/predictions` | SQLite prediction history with filtering, searching, and sorting |
| `GET` | `/api/predictions/{id}` | Detailed record audit with raw inputs and SHAP contributions |
| `GET` | `/api/predictions/export` | Download CSV of entire prediction history |

---

## 10. Research Disclaimer

This software is an engineering research prototype developed using NASA's synthetic C-MAPSS simulation data. It is not certified by the FAA, EASA, or engine manufacturers for flight clearance or operational maintenance sign-off.
