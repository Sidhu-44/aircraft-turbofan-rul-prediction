import React, { useEffect, useState } from 'react';
import {
  History,
  Download,
  Filter,
  Search,
  Eye,
  RefreshCw,
  Clock,
  Sparkles,
  X,
  AlertCircle
} from 'lucide-react';
import Navbar from '../components/Navbar';
import StatusBadge from '../components/StatusBadge';
import { fetchPredictionsHistory, fetchPredictionDetail } from '../services/api';

export default function PredictionHistory() {
  const [history, setHistory] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [selectedRecord, setSelectedRecord] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState(null);

  // Filters
  const [unitFilter, setUnitFilter] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [modeFilter, setModeFilter] = useState('');
  const [sortBy, setSortBy] = useState('timestamp');
  const [order, setOrder] = useState('desc');

  const loadHistory = async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await fetchPredictionsHistory({
        limit: 100,
        unitId: unitFilter || null,
        status: statusFilter || null,
        inputMode: modeFilter || null,
        sortBy,
        order
      });
      setHistory(res.items || []);
      setTotal(res.total || 0);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHistory();
  }, [unitFilter, statusFilter, modeFilter, sortBy, order]);

  const handleOpenDetail = async (id) => {
    try {
      setDetailLoading(true);
      const detail = await fetchPredictionDetail(id);
      setSelectedRecord(detail);
    } catch (err) {
      alert(`Could not load record details: ${err.message}`);
    } finally {
      setDetailLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col bg-slate-950 min-h-screen">
      <Navbar
        title="Fleet Prediction Audit & History Log"
        subtitle="Persistent SQLite historical registry of all executed inference requests"
      />

      <main className="p-6 md:p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Controls & Export Bar */}
        <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 flex flex-wrap items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-3">
            {/* Unit ID Search */}
            <div className="relative">
              <Search className="w-3.5 h-3.5 text-slate-500 absolute left-3 top-2.5" />
              <input
                type="number"
                placeholder="Filter Unit ID..."
                value={unitFilter}
                onChange={(e) => setUnitFilter(e.target.value)}
                className="pl-8 pr-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 font-mono w-36"
              />
            </div>

            {/* Status Filter */}
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-slate-300 focus:outline-none focus:border-cyan-500"
            >
              <option value="">All Statuses</option>
              <option value="Healthy">Healthy (&gt;30)</option>
              <option value="Warning">Warning (11–30)</option>
              <option value="Critical">Critical (≤10)</option>
            </select>

            {/* Input Mode Filter */}
            <select
              value={modeFilter}
              onChange={(e) => setModeFilter(e.target.value)}
              className="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-slate-300 focus:outline-none focus:border-cyan-500"
            >
              <option value="">All Input Modes</option>
              <option value="manual">Manual Entry</option>
              <option value="upload">File Upload</option>
            </select>

            {/* Sort Filter */}
            <select
              value={`${sortBy}-${order}`}
              onChange={(e) => {
                const [sb, ord] = e.target.value.split('-');
                setSortBy(sb);
                setOrder(ord);
              }}
              className="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-slate-300 focus:outline-none focus:border-cyan-500 font-mono"
            >
              <option value="timestamp-desc">Latest First</option>
              <option value="timestamp-asc">Oldest First</option>
              <option value="predicted_rul-asc">Lowest RUL First</option>
              <option value="predicted_rul-desc">Highest RUL First</option>
            </select>
          </div>

          <div className="flex items-center gap-3">
            <span className="text-xs text-slate-500 font-mono">
              Showing {history.length} of {total} records
            </span>
            <a
              href="/api/predictions/export"
              download
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold shadow-md shadow-cyan-600/20 transition"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Export CSV</span>
            </a>
          </div>
        </div>

        {error && (
          <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Table Container */}
        <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg">
          {loading ? (
            <div className="py-16 text-center text-slate-400">
              <RefreshCw className="w-8 h-8 animate-spin mx-auto text-cyan-400 mb-2" />
              <p className="text-xs">Fetching prediction records from SQLite...</p>
            </div>
          ) : history.length === 0 ? (
            <div className="py-16 text-center text-slate-500">
              <Clock className="w-8 h-8 mx-auto text-slate-600 mb-2" />
              <p className="text-xs">No records matched your filters.</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs text-slate-300">
                <thead className="bg-slate-800/80 text-slate-400 uppercase tracking-wider text-[10px] border-b border-slate-800">
                  <tr>
                    <th className="py-2.5 px-3">Record ID</th>
                    <th className="py-2.5 px-3">Timestamp (UTC)</th>
                    <th className="py-2.5 px-3">Engine Unit</th>
                    <th className="py-2.5 px-3">Cycle</th>
                    <th className="py-2.5 px-3">Predicted RUL</th>
                    <th className="py-2.5 px-3">Failure Cycle</th>
                    <th className="py-2.5 px-3">Maintenance Status</th>
                    <th className="py-2.5 px-3">Mode</th>
                    <th className="py-2.5 px-3">Model</th>
                    <th className="py-2.5 px-3 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 font-mono text-[11px]">
                  {history.map((r) => (
                    <tr key={r.id} className="hover:bg-slate-800/40 transition">
                      <td className="py-3 px-3 text-slate-500">#{r.id}</td>
                      <td className="py-3 px-3 text-slate-400 font-sans text-xs">
                        {r.timestamp ? new Date(r.timestamp).toLocaleString() : 'N/A'}
                      </td>
                      <td className="py-3 px-3 font-semibold text-white">Unit #{r.unit_id}</td>
                      <td className="py-3 px-3 text-slate-300">Cycle {r.current_cycle}</td>
                      <td className="py-3 px-3 font-bold text-cyan-400">{r.predicted_rul} cycles</td>
                      <td className="py-3 px-3 text-slate-400">Cycle {r.failure_cycle}</td>
                      <td className="py-3 px-3 font-sans">
                        <StatusBadge status={r.maintenance_status} size="sm" />
                      </td>
                      <td className="py-3 px-3 uppercase text-[10px] text-slate-400 font-sans">{r.input_mode}</td>
                      <td className="py-3 px-3 text-slate-400 font-sans">{r.model_name}</td>
                      <td className="py-3 px-3 text-right font-sans">
                        <button
                          onClick={() => handleOpenDetail(r.id)}
                          className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium inline-flex items-center gap-1 transition"
                        >
                          <Eye className="w-3 h-3 text-cyan-400" />
                          <span>Audit</span>
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>

      {/* Record Audit Modal */}
      {selectedRecord && (
        <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-2xl w-full p-6 shadow-2xl space-y-4 max-h-[85vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div>
                <h3 className="text-base font-bold text-white flex items-center gap-2">
                  <span>Prediction Audit #{selectedRecord.id}</span>
                  <StatusBadge status={selectedRecord.maintenance_status} size="sm" />
                </h3>
                <p className="text-xs text-slate-400">
                  Engine Unit #{selectedRecord.unit_id} at Cycle {selectedRecord.current_cycle}
                </p>
              </div>
              <button
                onClick={() => setSelectedRecord(null)}
                className="p-1 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="grid grid-cols-2 gap-3 p-4 rounded-xl bg-slate-950 border border-slate-800 text-xs">
              <div>
                <span className="text-slate-500 block">Predicted Remaining Useful Life</span>
                <span className="text-2xl font-bold text-cyan-400 font-mono">
                  {selectedRecord.predicted_rul} cycles
                </span>
              </div>
              <div>
                <span className="text-slate-500 block">Estimated Failure Horizon</span>
                <span className="text-2xl font-bold text-amber-400 font-mono">
                  Cycle {selectedRecord.failure_cycle}
                </span>
              </div>
              <div>
                <span className="text-slate-500 block">Inference Algorithm</span>
                <span className="text-white font-medium">{selectedRecord.model_name} {selectedRecord.model_version}</span>
              </div>
              <div>
                <span className="text-slate-500 block">Input Ingestion Mode</span>
                <span className="text-white uppercase font-mono">{selectedRecord.input_mode}</span>
              </div>
            </div>

            {/* SHAP Contributions if available */}
            {selectedRecord.feature_contributions && selectedRecord.feature_contributions.length > 0 && (
              <div className="space-y-2">
                <h4 className="text-xs font-bold text-white flex items-center gap-1.5">
                  <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
                  SHAP Attributions Recorded at Inference
                </h4>
                <div className="space-y-1 font-mono text-[11px]">
                  {selectedRecord.feature_contributions.map((c, idx) => (
                    <div key={idx} className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800/80">
                      <span className="text-slate-300">{c.feature}</span>
                      <span className={c.shap_value >= 0 ? 'text-emerald-400 font-bold' : 'text-rose-400 font-bold'}>
                        {c.shap_value > 0 ? `+${c.shap_value}` : c.shap_value}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Raw Ingested Sensor Inputs */}
            {selectedRecord.inputs && Object.keys(selectedRecord.inputs).length > 0 && (
              <div className="space-y-2">
                <h4 className="text-xs font-bold text-white">Ingested Sensor Readings Snapshot</h4>
                <div className="grid grid-cols-3 sm:grid-cols-4 gap-2 font-mono text-[10px] max-h-40 overflow-y-auto">
                  {Object.entries(selectedRecord.inputs).map(([k, v]) => (
                    <div key={k} className="p-1.5 rounded bg-slate-950 border border-slate-800">
                      <span className="text-slate-500 block truncate">{k}</span>
                      <strong className="text-slate-200">{v}</strong>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
