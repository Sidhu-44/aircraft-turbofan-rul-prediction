import React, { useEffect, useState } from 'react';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceLine,
  Cell
} from 'recharts';
import {
  Trophy,
  Cpu,
  Layers,
  CheckCircle2,
  AlertCircle,
  RefreshCw,
  Zap,
  ShieldCheck,
  TrendingUp,
  Info
} from 'lucide-react';
import Navbar from '../components/Navbar';
import { fetchModelMetrics, triggerModelTraining } from '../services/api';
import { useDataset } from '../context/DatasetContext';

export default function ModelPerformance() {
  const { dataset } = useDataset();
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [training, setTraining] = useState(false);
  const [trainMsg, setTrainMsg] = useState(null);
  const [error, setError] = useState(null);

  const loadMetrics = async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await fetchModelMetrics(dataset);
      setMetrics(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadMetrics();
  }, [dataset]);

  const handleRetrain = async () => {
    try {
      setTraining(true);
      setTrainMsg(null);
      const res = await triggerModelTraining(dataset);
      setTrainMsg(res.message);
      // Poll after 12s
      setTimeout(() => {
        loadMetrics();
        setTraining(false);
      }, 12000);
    } catch (err) {
      setError(err.message);
      setTraining(false);
    }
  };

  if (loading) {
    return (
      <div className="flex-1 flex flex-col bg-slate-950 min-h-screen">
        <Navbar title="Model Comparison & Evaluation" subtitle={`Supervised regression benchmarks on NASA C-MAPSS ${dataset}`} />
        <div className="p-8 flex-1 flex flex-col items-center justify-center text-slate-400 gap-3">
          <RefreshCw className="w-8 h-8 animate-spin text-cyan-400" />
          <p className="text-sm">Loading model validation metrics and evaluation plots for {dataset}...</p>
        </div>
      </div>
    );
  }

  const modelsTable = metrics?.models_comparison
    ? Object.entries(metrics.models_comparison).map(([name, data]) => ({
        name,
        rmse: data.validation_metrics.rmse,
        mae: data.validation_metrics.mae,
        r2: data.validation_metrics.r2,
        phm08: data.validation_metrics.phm08_score,
        isSelected: name === metrics.selected_model
      }))
    : [];

  const topFeatures = metrics?.feature_importance
    ? Object.entries(metrics.feature_importance)
        .slice(0, 10)
        .map(([feature, importance]) => ({ feature, importance }))
    : [];

  return (
    <div className="flex-1 flex flex-col bg-slate-950 min-h-screen">
      <Navbar
        title="Model Benchmark & Performance Comparison"
        subtitle={`Evaluation across 4 supervised regression algorithms with engine-wise validation (${dataset})`}
      />

      <main className="p-6 md:p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Retrain Bar */}
        <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
              <Trophy className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                Selected Production Model: <span className="text-cyan-400">{metrics?.selected_model}</span>
                <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                  Best Validation Score
                </span>
              </h3>
              <p className="text-xs text-slate-400">
                Dataset <strong className="text-white font-mono">{dataset}</strong>: Optimized with engine-wise group validation and rolling feature engineering (Window = {metrics?.window_size})
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {trainMsg && <span className="text-xs text-emerald-400 font-medium">{trainMsg}</span>}
            <button
              onClick={handleRetrain}
              disabled={training}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-white text-xs font-semibold border border-slate-700 transition disabled:opacity-50"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${training ? 'animate-spin' : ''}`} />
              <span>{training ? `Retraining ${dataset}...` : `Retrain ${dataset} Pipeline`}</span>
            </button>
          </div>
        </div>

        {/* Models Comparison Table */}
        <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <div>
              <h3 className="text-sm font-bold text-white">Algorithm Benchmark Comparison</h3>
              <p className="text-xs text-slate-400">
                Evaluated on held-out validation engines ({metrics?.validation_strategy?.val_engines_count || (dataset === 'FD001' ? 20 : 52)} distinct engines, 20% of fleet)
              </p>
            </div>
            <span className="text-xs text-slate-500 font-mono">Metric: RMSE (Lower is Better)</span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-800/80 text-slate-400 uppercase tracking-wider text-[10px] border-b border-slate-800">
                <tr>
                  <th className="py-2.5 px-3">Algorithm</th>
                  <th className="py-2.5 px-3">Val RMSE (Cycles)</th>
                  <th className="py-2.5 px-3">Val MAE (Cycles)</th>
                  <th className="py-2.5 px-3">Val R² Score</th>
                  <th className="py-2.5 px-3">NASA PHM08 Asym Score</th>
                  <th className="py-2.5 px-3">Selection Decision</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono text-[11px]">
                {modelsTable.map((m) => (
                  <tr
                    key={m.name}
                    className={`transition ${m.isSelected ? 'bg-cyan-950/20 font-semibold' : 'hover:bg-slate-800/40'}`}
                  >
                    <td className="py-3 px-3 font-sans text-sm text-white flex items-center gap-2">
                      {m.isSelected && <CheckCircle2 className="w-4 h-4 text-cyan-400 shrink-0" />}
                      <span>{m.name}</span>
                    </td>
                    <td className="py-3 px-3 text-cyan-400 font-bold">{m.rmse}</td>
                    <td className="py-3 px-3 text-slate-200">{m.mae}</td>
                    <td className="py-3 px-3 text-emerald-400">{m.r2}</td>
                    <td className="py-3 px-3 text-purple-400">{m.phm08}</td>
                    <td className="py-3 px-3 font-sans">
                      {m.isSelected ? (
                        <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-cyan-500/20 text-cyan-300 border border-cyan-500/40">
                          Selected Model
                        </span>
                      ) : (
                        <span className="text-slate-500 text-xs">Evaluated</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* NASA Held-out Test Set Benchmark Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg space-y-4">
            <div className="border-b border-slate-800 pb-3">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                NASA Held-Out Test Set ({dataset} Final Cycle Benchmark)
              </h3>
              <p className="text-xs text-slate-400">
                Official competition protocol: evaluated on the final recorded cycle of {metrics?.test_final_comparison?.length || (dataset === 'FD001' ? 100 : 259)} test engines
              </p>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
              <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                <span className="text-[10px] text-slate-500 uppercase block">Test RMSE</span>
                <span className="text-xl font-black text-cyan-400 font-mono">
                  {metrics?.test_metrics_last_cycle?.rmse}
                </span>
                <span className="text-[10px] text-slate-500 block">cycles</span>
              </div>
              <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                <span className="text-[10px] text-slate-500 uppercase block">Test MAE</span>
                <span className="text-xl font-black text-white font-mono">
                  {metrics?.test_metrics_last_cycle?.mae}
                </span>
                <span className="text-[10px] text-slate-500 block">cycles</span>
              </div>
              <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                <span className="text-[10px] text-slate-500 uppercase block">Test R²</span>
                <span className="text-xl font-black text-emerald-400 font-mono">
                  {metrics?.test_metrics_last_cycle?.r2}
                </span>
                <span className="text-[10px] text-slate-500 block">coeff of det</span>
              </div>
              <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                <span className="text-[10px] text-slate-500 uppercase block">PHM08 Score</span>
                <span className="text-xl font-black text-purple-400 font-mono">
                  {metrics?.test_metrics_last_cycle?.phm08_score}
                </span>
                <span className="text-[10px] text-slate-500 block">asym metric</span>
              </div>
            </div>
            <p className="text-[11px] text-slate-400 leading-relaxed">
              Ground truth derived directly from NASA's official <code className="text-cyan-400">RUL_{dataset}.txt</code>.
              Models were never trained or tuned on these test records.
            </p>
          </div>

          {/* Validation Split Strategy Card */}
          <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg space-y-3">
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <Layers className="w-4 h-4 text-blue-400" />
              Engine-Wise Validation Strategy (No Leakage)
            </h3>
            <p className="text-xs text-slate-400 leading-relaxed">
              Standard random train/test splitting randomly scatters cycles from the same engine across both train and validation sets, causing severe temporal data leakage and artificially inflated scores.
            </p>
            <div className="p-3.5 rounded-xl bg-slate-950 border border-slate-800 space-y-2 text-xs">
              <div className="flex justify-between">
                <span className="text-slate-400">Splitting Strategy:</span>
                <strong className="text-white">Group K-Fold / Engine-Wise Split</strong>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Training Engines:</span>
                <strong className="text-cyan-400 font-mono">{metrics?.validation_strategy?.train_engines_count} Engines</strong>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Validation Engines:</span>
                <strong className="text-purple-400 font-mono">{metrics?.validation_strategy?.val_engines_count} Engines</strong>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Random State:</span>
                <strong className="text-slate-300 font-mono">{metrics?.validation_strategy?.random_state}</strong>
              </div>
            </div>
          </div>
        </div>

        {/* Feature Importance & Residuals Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Chart 1: Feature Importances */}
          <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg space-y-4">
            <div>
              <h3 className="text-sm font-bold text-white">Top 10 Feature Importances ({metrics?.selected_model})</h3>
              <p className="text-xs text-slate-400">
                Engineered rolling means, standard deviations, and raw physical sensors
              </p>
            </div>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart layout="vertical" data={topFeatures} margin={{ top: 5, right: 30, left: 70, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis type="number" stroke="#64748b" tick={{ fontSize: 10 }} />
                  <YAxis dataKey="feature" type="category" stroke="#64748b" tick={{ fontSize: 10 }} />
                  <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', color: '#fff' }} />
                  <Bar dataKey="importance" fill="#06b6d4" radius={[0, 4, 4, 0]} name="Gini Importance" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Chart 2: Test Engines Actual vs Predicted RUL */}
          <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg space-y-4">
            <div>
              <h3 className="text-sm font-bold text-white">Test Engines Final Cycle: Actual vs Predicted ({dataset})</h3>
              <p className="text-xs text-slate-400">Comparing {metrics?.test_final_comparison?.length || (dataset === 'FD001' ? 100 : 259)} test engine end points against ground truth</p>
            </div>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <ScatterChart margin={{ top: 10, right: 20, bottom: 10, left: 10 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="actual_rul" name="Actual RUL" stroke="#64748b" label={{ value: 'Actual RUL (Cycles)', position: 'insideBottom', offset: -5, fill: '#64748b', fontSize: 10 }} />
                  <YAxis dataKey="predicted_rul" name="Predicted RUL" stroke="#64748b" label={{ value: 'Predicted RUL (Cycles)', angle: -90, position: 'insideLeft', fill: '#64748b', fontSize: 10 }} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', color: '#fff', fontSize: '11px' }}
                    cursor={{ strokeDasharray: '3 3' }}
                  />
                  <Scatter name="Engines" data={metrics?.test_final_comparison || []} fill="#06b6d4" />
                </ScatterChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
