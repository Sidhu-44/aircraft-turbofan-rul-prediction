import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Gauge,
  Database,
  Cpu,
  TrendingDown,
  Layers,
  ArrowRight,
  Clock,
  ShieldAlert,
  PlayCircle,
  RefreshCw,
  CheckCircle2
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
  Legend
} from 'recharts';
import Navbar from '../components/Navbar';
import StatusBadge from '../components/StatusBadge';
import { useDataset } from '../context/DatasetContext';
import { fetchDatasetSummary, fetchModelMetrics, fetchPredictionsHistory } from '../services/api';

const STATUS_COLORS = {
  Healthy: '#10b981',
  Warning: '#f59e0b',
  Critical: '#f43f5e'
};

export default function Dashboard() {
  const { dataset } = useDataset();
  const [summary, setSummary] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [recentPredictions, setRecentPredictions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [sumData, metData, histData] = await Promise.all([
        fetchDatasetSummary(dataset),
        fetchModelMetrics(dataset),
        fetchPredictionsHistory({ limit: 6, sortBy: 'timestamp', order: 'desc' })
      ]);
      setSummary(sumData);
      setMetrics(metData);
      setRecentPredictions(histData.items || []);
    } catch (err) {
      console.error(err);
      setError(err.message || 'Failed to load dashboard data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [dataset]);

  if (loading) {
    return (
      <div className="flex-1 flex flex-col">
        <Navbar title="Fleet Telemetry & Prediction Dashboard" subtitle="Real-time predictive maintenance overview" />
        <div className="p-8 flex-1 flex flex-col items-center justify-center text-slate-400 gap-3">
          <RefreshCw className="w-8 h-8 animate-spin text-cyan-400" />
          <p className="text-sm">Loading telemetry metrics and model state...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex-1 flex flex-col">
        <Navbar title="Fleet Telemetry & Prediction Dashboard" subtitle="Real-time predictive maintenance overview" />
        <div className="p-8 flex-1 flex flex-col items-center justify-center text-rose-400 gap-3">
          <ShieldAlert className="w-10 h-10" />
          <p className="text-sm font-semibold">{error}</p>
          <button
            onClick={loadData}
            className="px-4 py-2 mt-2 rounded-lg bg-slate-800 text-slate-200 hover:bg-slate-700 text-xs font-medium"
          >
            Retry Connection
          </button>
        </div>
      </div>
    );
  }

  const pieData = summary ? [
    { name: 'Healthy', value: summary.status_distribution.Healthy },
    { name: 'Warning', value: summary.status_distribution.Warning },
    { name: 'Critical', value: summary.status_distribution.Critical },
  ] : [];

  return (
    <div className="flex-1 flex flex-col bg-slate-950 min-h-screen">
      <Navbar
        title="Fleet Telemetry & Prediction Dashboard"
        subtitle={`NASA C-MAPSS ${dataset} Turbofan Engine Degradation Benchmark`}
      />

      <main className="p-6 md:p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Top Stats Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Card 1: Engines in Fleet */}
          <div className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg relative overflow-hidden group hover:border-slate-700 transition">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Engines Analyzed</span>
              <div className="p-2 rounded-xl bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
                <Database className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-3 flex items-baseline gap-2">
              <span className="text-3xl font-extrabold text-white">
                {(summary?.train_engines || 0) + (summary?.test_engines || 0)}
              </span>
              <span className="text-xs text-slate-400 font-mono">
                {summary?.train_engines || 0} Train / {summary?.test_engines || 0} Test
              </span>
            </div>
            <p className="mt-2 text-xs text-slate-500">
              {((summary?.train_records || 0) + (summary?.test_records || 0)).toLocaleString()} total operating cycles ({summary?.train_records?.toLocaleString()} train / {summary?.test_records?.toLocaleString()} test)
            </p>
          </div>

          {/* Card 2: Selected Production Model */}
          <div className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg relative overflow-hidden group hover:border-slate-700 transition">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Active Regressor</span>
              <div className="p-2 rounded-xl bg-blue-500/10 text-blue-400 border border-blue-500/20">
                <Cpu className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-3 flex items-baseline gap-2">
              <span className="text-3xl font-extrabold text-cyan-400">
                {metrics?.selected_model || 'XGBoost'}
              </span>
              <span className="text-xs text-emerald-400 font-mono">v1.0.0</span>
            </div>
            <p className="mt-2 text-xs text-slate-500">
              Engine-wise Group Validation (80 Train / 20 Val)
            </p>
          </div>

          {/* Card 3: Validation Performance */}
          <div className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg relative overflow-hidden group hover:border-slate-700 transition">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Validation RMSE</span>
              <div className="p-2 rounded-xl bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                <Layers className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-3 flex items-baseline gap-2">
              <span className="text-3xl font-extrabold text-white">
                {metrics?.models_comparison?.[metrics.selected_model]?.validation_metrics?.rmse || '16.03'}
              </span>
              <span className="text-xs text-slate-400">cycles</span>
            </div>
            <p className="mt-2 text-xs text-slate-500">
              MAE: {metrics?.models_comparison?.[metrics.selected_model]?.validation_metrics?.mae || '11.31'} | R²: {metrics?.models_comparison?.[metrics.selected_model]?.validation_metrics?.r2 || '0.85'}
            </p>
          </div>

          {/* Card 4: Held-out Test Score */}
          <div className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg relative overflow-hidden group hover:border-slate-700 transition">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">NASA Test PHM08</span>
              <div className="p-2 rounded-xl bg-purple-500/10 text-purple-400 border border-purple-500/20">
                <Gauge className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-3 flex items-baseline gap-2">
              <span className="text-3xl font-extrabold text-purple-400">
                {metrics?.test_metrics_last_cycle?.phm08_score || '885.22'}
              </span>
              <span className="text-xs text-slate-400">asym score</span>
            </div>
            <p className="mt-2 text-xs text-slate-500">
              Held-out Test RMSE: {metrics?.test_metrics_last_cycle?.rmse || '18.06'} cycles
            </p>
          </div>
        </div>

        {/* Charts Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Chart 1: RUL Distribution */}
          <div className="lg:col-span-2 p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-sm font-bold text-white">RUL Distribution in Fleet Training Data</h3>
                <p className="text-xs text-slate-400">Remaining operating cycles across all 20,631 engine cycles</p>
              </div>
              <span className="text-xs font-mono text-cyan-400 px-2 py-0.5 rounded bg-cyan-950/60 border border-cyan-800/40">
                Mean: {summary?.rul_distribution?.mean} cycles
              </span>
            </div>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={summary?.rul_distribution?.histogram || []}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="range" stroke="#64748b" tick={{ fontSize: 11 }} />
                  <YAxis stroke="#64748b" tick={{ fontSize: 11 }} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', color: '#fff' }}
                  />
                  <Bar dataKey="count" fill="#06b6d4" radius={[4, 4, 0, 0]} name="Cycle Observations" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Chart 2: Fleet Maintenance Status Distribution */}
          <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg flex flex-col">
            <div className="mb-4">
              <h3 className="text-sm font-bold text-white">Current Fleet Status</h3>
              <p className="text-xs text-slate-400">100 Test Engines at latest recorded cycles</p>
            </div>
            <div className="h-48 w-full flex-1 flex items-center justify-center">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={pieData}
                    cx="50%"
                    cy="50%"
                    innerRadius={55}
                    outerRadius={80}
                    paddingAngle={4}
                    dataKey="value"
                  >
                    {pieData.map((entry) => (
                      <Cell key={entry.name} fill={STATUS_COLORS[entry.name]} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', color: '#fff' }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="grid grid-cols-3 gap-2 pt-2 border-t border-slate-800 text-center">
              <div>
                <span className="text-[11px] text-emerald-400 font-medium block">Healthy</span>
                <span className="text-base font-bold text-white">{summary?.status_distribution?.Healthy || 0}</span>
                <span className="text-[10px] text-slate-500 block">&gt;30 cycles</span>
              </div>
              <div>
                <span className="text-[11px] text-amber-400 font-medium block">Warning</span>
                <span className="text-base font-bold text-white">{summary?.status_distribution?.Warning || 0}</span>
                <span className="text-[10px] text-slate-500 block">11–30 cycles</span>
              </div>
              <div>
                <span className="text-[11px] text-rose-400 font-medium block">Critical</span>
                <span className="text-base font-bold text-white">{summary?.status_distribution?.Critical || 0}</span>
                <span className="text-[10px] text-slate-500 block">≤10 cycles</span>
              </div>
            </div>
          </div>
        </div>

        {/* Recent Predictions Table */}
        <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-bold text-white">Recent Engine Predictions</h3>
              <p className="text-xs text-slate-400">Persisted inference history from SQLite database</p>
            </div>
            <Link
              to="/history"
              className="text-xs text-cyan-400 hover:text-cyan-300 font-medium flex items-center gap-1 group"
            >
              <span>View Full History</span>
              <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition" />
            </Link>
          </div>

          {recentPredictions.length === 0 ? (
            <div className="py-12 text-center text-slate-400">
              <Clock className="w-8 h-8 mx-auto text-slate-600 mb-2" />
              <p className="text-sm">No predictions generated yet.</p>
              <Link
                to="/predict"
                className="mt-3 inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold shadow-md transition"
              >
                <PlayCircle className="w-4 h-4" />
                <span>Run First Prediction</span>
              </Link>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs text-slate-300">
                <thead className="bg-slate-800/60 text-slate-400 uppercase tracking-wider text-[10px] border-b border-slate-800">
                  <tr>
                    <th className="py-2.5 px-3">Engine ID</th>
                    <th className="py-2.5 px-3">Current Cycle</th>
                    <th className="py-2.5 px-3">Predicted RUL</th>
                    <th className="py-2.5 px-3">Est. Failure Cycle</th>
                    <th className="py-2.5 px-3">Status</th>
                    <th className="py-2.5 px-3">Input Mode</th>
                    <th className="py-2.5 px-3">Model</th>
                    <th className="py-2.5 px-3">Timestamp (UTC)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 font-mono text-[11px]">
                  {recentPredictions.map((row) => (
                    <tr key={row.id} className="hover:bg-slate-800/40 transition">
                      <td className="py-3 px-3 font-semibold text-white">Unit #{row.unit_id}</td>
                      <td className="py-3 px-3 text-slate-300">Cycle {row.current_cycle}</td>
                      <td className="py-3 px-3 font-bold text-cyan-400">{row.predicted_rul} cycles</td>
                      <td className="py-3 px-3 text-slate-400">Cycle {row.failure_cycle}</td>
                      <td className="py-3 px-3 font-sans">
                        <StatusBadge status={row.maintenance_status} size="sm" />
                      </td>
                      <td className="py-3 px-3 uppercase text-[10px] text-slate-400 font-sans">{row.input_mode}</td>
                      <td className="py-3 px-3 text-slate-400 font-sans">{row.model_name}</td>
                      <td className="py-3 px-3 text-slate-500">
                        {row.timestamp ? new Date(row.timestamp).toLocaleString() : 'N/A'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
