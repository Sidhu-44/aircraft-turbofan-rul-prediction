import React, { useState } from 'react';
import {
  Upload,
  PlayCircle,
  FileText,
  Download,
  AlertCircle,
  CheckCircle2,
  HelpCircle,
  RefreshCw,
  Sparkles,
  Info,
  Clock,
  Layers
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
  Cell
} from 'recharts';
import Navbar from '../components/Navbar';
import StatusBadge from '../components/StatusBadge';
import { predictManual, predictUpload } from '../services/api';
import { useDataset } from '../context/DatasetContext';

const PRESETS = {
  healthy: {
    label: 'Healthy Engine (Early Cycle 1)',
    unit_id: 1,
    cycle: 1,
    setting_1: -0.0007,
    setting_2: -0.0004,
    setting_3: 100.0,
    sensor_1: 518.67,
    sensor_2: 641.82,
    sensor_3: 1589.70,
    sensor_4: 1400.60,
    sensor_5: 14.62,
    sensor_6: 21.61,
    sensor_7: 554.36,
    sensor_8: 2388.06,
    sensor_9: 9046.19,
    sensor_10: 1.30,
    sensor_11: 47.47,
    sensor_12: 521.66,
    sensor_13: 2388.02,
    sensor_14: 8138.62,
    sensor_15: 8.4195,
    sensor_16: 0.03,
    sensor_17: 392,
    sensor_18: 2388,
    sensor_19: 100.0,
    sensor_20: 39.06,
    sensor_21: 23.4190,
  },
  degrading: {
    label: 'Degrading Engine (Mid Cycle 115)',
    unit_id: 1,
    cycle: 115,
    setting_1: 0.0012,
    setting_2: 0.0003,
    setting_3: 100.0,
    sensor_1: 518.67,
    sensor_2: 642.68,
    sensor_3: 1594.10,
    sensor_4: 1412.45,
    sensor_5: 14.62,
    sensor_6: 21.61,
    sensor_7: 553.12,
    sensor_8: 2388.11,
    sensor_9: 9054.20,
    sensor_10: 1.30,
    sensor_11: 47.65,
    sensor_12: 520.80,
    sensor_13: 2388.14,
    sensor_14: 8129.50,
    sensor_15: 8.4550,
    sensor_16: 0.03,
    sensor_17: 394,
    sensor_18: 2388,
    sensor_19: 100.0,
    sensor_20: 38.75,
    sensor_21: 23.2840,
  },
  critical: {
    label: 'Critical Engine (Near Failure Cycle 188)',
    unit_id: 1,
    cycle: 188,
    setting_1: -0.0021,
    setting_2: 0.0004,
    setting_3: 100.0,
    sensor_1: 518.67,
    sensor_2: 643.85,
    sensor_3: 1604.20,
    sensor_4: 1432.80,
    sensor_5: 14.62,
    sensor_6: 21.61,
    sensor_7: 551.45,
    sensor_8: 2388.24,
    sensor_9: 9068.70,
    sensor_10: 1.30,
    sensor_11: 48.15,
    sensor_12: 519.20,
    sensor_13: 2388.28,
    sensor_14: 8114.10,
    sensor_15: 8.5120,
    sensor_16: 0.03,
    sensor_17: 397,
    sensor_18: 2388,
    sensor_19: 100.0,
    sensor_20: 38.30,
    sensor_21: 23.0820,
  }
};

export default function RulPrediction() {
  const { dataset } = useDataset();
  const [activeTab, setActiveTab] = useState('manual'); // 'manual' | 'upload'
  const [manualForm, setManualForm] = useState(PRESETS.healthy);
  const [file, setFile] = useState(null);
  const [selectedUnitId, setSelectedUnitId] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [singleResult, setSingleResult] = useState(null);
  const [batchResult, setBatchResult] = useState(null);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setManualForm((prev) => ({
      ...prev,
      [name]: name === 'unit_id' || name === 'cycle' ? parseInt(value) || 1 : parseFloat(value) || 0.0
    }));
  };

  const handlePresetSelect = (presetKey) => {
    setManualForm(PRESETS[presetKey]);
    setSingleResult(null);
    setError(null);
  };

  const handleManualSubmit = async (e) => {
    e.preventDefault();
    try {
      setLoading(true);
      setError(null);
      setSingleResult(null);
      const res = await predictManual({ ...manualForm, dataset });
      setSingleResult(res);
    } catch (err) {
      console.error(err);
      setError(err.message || 'Inference failed');
    } finally {
      setLoading(false);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError(null);
    }
  };

  const handleUploadSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      setError('Please select a file to upload (.txt or .csv)');
      return;
    }
    try {
      setLoading(true);
      setError(null);
      setBatchResult(null);
      const res = await predictUpload(file, selectedUnitId || null, dataset);
      setBatchResult(res);
    } catch (err) {
      console.error(err);
      setError(err.message || 'Batch upload failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col bg-slate-950 min-h-screen">
      <Navbar
        title="RUL Inference & Telemetry Prediction"
        subtitle={`Supervised ML regression for remaining useful life in operating cycles (${dataset})`}
      />

      <main className="p-6 md:p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Method Switcher */}
        <div className="flex items-center justify-between border-b border-slate-800 pb-4">
          <div className="flex gap-2 p-1 rounded-xl bg-slate-900 border border-slate-800">
            <button
              onClick={() => { setActiveTab('manual'); setError(null); }}
              className={`px-4 py-2 rounded-lg text-xs font-semibold transition ${
                activeTab === 'manual'
                  ? 'bg-cyan-500 text-white shadow-md shadow-cyan-500/20'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Manual Sensor Entry
            </button>
            <button
              onClick={() => { setActiveTab('upload'); setError(null); }}
              className={`px-4 py-2 rounded-lg text-xs font-semibold transition ${
                activeTab === 'upload'
                  ? 'bg-cyan-500 text-white shadow-md shadow-cyan-500/20'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Batch File Upload (.CSV / NASA .TXT)
            </button>
          </div>

          <a
            href="/api/predict/template"
            download
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-800 text-xs text-slate-300 font-medium transition"
          >
            <Download className="w-3.5 h-3.5 text-cyan-400" />
            <span>Download CSV Template</span>
          </a>
        </div>

        {error && (
          <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Tab 1: Manual Entry */}
        {activeTab === 'manual' && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Input Form */}
            <div className="lg:col-span-7 space-y-5">
              {/* Presets */}
              <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
                <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-2">
                  Quick Benchmark Presets
                </span>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                  {Object.keys(PRESETS).map((key) => (
                    <button
                      key={key}
                      type="button"
                      onClick={() => handlePresetSelect(key)}
                      className="px-3 py-2 text-left rounded-lg bg-slate-800/60 hover:bg-slate-800 border border-slate-700/60 text-xs text-slate-200 transition"
                    >
                      <span className="font-semibold block">{PRESETS[key].label.split('(')[0]}</span>
                      <span className="text-[10px] text-slate-400 block">({PRESETS[key].label.split('(')[1]}</span>
                    </button>
                  ))}
                </div>
              </div>

              <form onSubmit={handleManualSubmit} className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg space-y-4">
                <h3 className="text-sm font-bold text-white flex items-center gap-2">
                  <PlayCircle className="w-4 h-4 text-cyan-400" />
                  Engine Telemetry Input
                </h3>

                {/* Engine ID & Cycle */}
                <div className="grid grid-cols-2 gap-3 pb-3 border-b border-slate-800">
                  <div>
                    <label className="text-[11px] font-medium text-slate-400 block mb-1">Engine Unit ID</label>
                    <input
                      type="number"
                      name="unit_id"
                      value={manualForm.unit_id}
                      onChange={handleInputChange}
                      min="1"
                      className="w-full px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white focus:outline-none focus:border-cyan-500 font-mono"
                      required
                    />
                  </div>
                  <div>
                    <label className="text-[11px] font-medium text-slate-400 block mb-1">Current Operating Cycle</label>
                    <input
                      type="number"
                      name="cycle"
                      value={manualForm.cycle}
                      onChange={handleInputChange}
                      min="1"
                      className="w-full px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white focus:outline-none focus:border-cyan-500 font-mono"
                      required
                    />
                  </div>
                </div>

                {/* Operating Settings */}
                <div>
                  <span className="text-[11px] font-semibold text-cyan-400 uppercase tracking-wider block mb-2">
                    Operating Settings (TRA & Conditions)
                  </span>
                  <div className="grid grid-cols-3 gap-3">
                    {[1, 2, 3].map((num) => (
                      <div key={`setting_${num}`}>
                        <label className="text-[10px] text-slate-400 block mb-0.5">setting_{num}</label>
                        <input
                          type="number"
                          step="any"
                          name={`setting_${num}`}
                          value={manualForm[`setting_${num}`]}
                          onChange={handleInputChange}
                          className="w-full px-2.5 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white focus:outline-none focus:border-cyan-500 font-mono"
                          required
                        />
                      </div>
                    ))}
                  </div>
                </div>

                {/* Sensor Readings */}
                <div>
                  <span className="text-[11px] font-semibold text-cyan-400 uppercase tracking-wider block mb-2">
                    21 Sensor Readings
                  </span>
                  <div className="grid grid-cols-3 sm:grid-cols-4 gap-2.5 max-h-72 overflow-y-auto pr-1">
                    {Array.from({ length: 21 }, (_, i) => i + 1).map((sNum) => (
                      <div key={`sensor_${sNum}`} className="p-2 rounded-lg bg-slate-950/60 border border-slate-800/80">
                        <label className="text-[10px] text-slate-400 block truncate font-mono">sensor_{sNum}</label>
                        <input
                          type="number"
                          step="any"
                          name={`sensor_${sNum}`}
                          value={manualForm[`sensor_${sNum}`]}
                          onChange={handleInputChange}
                          className="w-full mt-1 px-2 py-1 rounded bg-slate-900 border border-slate-700/60 text-xs text-white focus:outline-none focus:border-cyan-500 font-mono"
                          required
                        />
                      </div>
                    ))}
                  </div>
                </div>

                <div className="pt-2 flex items-center justify-between">
                  <p className="text-[11px] text-slate-500 flex items-center gap-1">
                    <Info className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                    <span>Single-row prediction imputes zero rolling deviation.</span>
                  </p>
                  <button
                    type="submit"
                    disabled={loading}
                    className="flex items-center gap-2 px-6 py-2.5 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white text-xs font-bold shadow-lg shadow-cyan-500/25 transition disabled:opacity-50"
                  >
                    {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <PlayCircle className="w-4 h-4" />}
                    <span>{loading ? 'Evaluating...' : 'Predict Remaining Useful Life'}</span>
                  </button>
                </div>
              </form>
            </div>

            {/* Results Panel */}
            <div className="lg:col-span-5 space-y-5">
              {singleResult ? (
                <div className="p-6 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-5">
                  <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                    <div>
                      <h3 className="text-sm font-bold text-white">Prediction Results</h3>
                      <p className="text-xs text-slate-400">Unit #{singleResult.unit_id} at Cycle {singleResult.current_cycle}</p>
                    </div>
                    <StatusBadge status={singleResult.maintenance_status} size="lg" />
                  </div>

                  {/* Primary RUL Metric */}
                  <div className="p-5 rounded-2xl bg-gradient-to-br from-slate-950 to-slate-900 border border-slate-800 text-center relative overflow-hidden">
                    <span className="text-xs font-semibold text-slate-400 uppercase tracking-widest block mb-1">
                      Predicted Remaining Useful Life
                    </span>
                    <div className="flex items-baseline justify-center gap-2 my-2">
                      <span className="text-5xl font-black text-cyan-400 tracking-tight">
                        {singleResult.predicted_rul}
                      </span>
                      <span className="text-sm font-semibold text-slate-400">Cycles</span>
                    </div>
                    <div className="grid grid-cols-2 gap-2 pt-3 mt-3 border-t border-slate-800/80 text-xs">
                      <div>
                        <span className="text-slate-500 block text-[11px]">Current Cycle</span>
                        <strong className="text-white font-mono">{singleResult.current_cycle}</strong>
                      </div>
                      <div>
                        <span className="text-slate-500 block text-[11px]">Est. Failure Cycle</span>
                        <strong className="text-amber-400 font-mono">{singleResult.estimated_failure_cycle}</strong>
                      </div>
                    </div>
                  </div>

                  {/* SHAP Feature Attribution */}
                  {singleResult.feature_contributions && singleResult.feature_contributions.length > 0 && (
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-white flex items-center gap-1.5">
                          <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
                          Feature Attribution & Drivers
                        </span>
                        <span className="text-[10px] text-slate-500 font-mono">
                          {singleResult.model_name?.includes('Linear') ? 'Linear Attribution' : 'SHAP TreeExplainer'}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-400 leading-tight">
                        Positive values push predicted RUL higher (healthy indicators), negative values lower predicted RUL (degradation indicators).
                      </p>
                      <div className="h-44 w-full">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart
                            layout="vertical"
                            data={singleResult.feature_contributions}
                            margin={{ top: 5, right: 20, left: 60, bottom: 5 }}
                          >
                            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                            <XAxis type="number" stroke="#64748b" tick={{ fontSize: 10 }} />
                            <YAxis dataKey="feature" type="category" stroke="#64748b" tick={{ fontSize: 9 }} />
                            <Tooltip
                              contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', color: '#fff', fontSize: '11px' }}
                            />
                            <ReferenceLine x={0} stroke="#475569" />
                            <Bar dataKey="shap_value" name="Contribution">
                              {singleResult.feature_contributions.map((entry, index) => (
                                <Cell
                                  key={`cell-${index}`}
                                  fill={entry.shap_value >= 0 ? '#10b981' : '#f43f5e'}
                                />
                              ))}
                            </Bar>
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    </div>
                  )}

                  {/* Model & Disclaimer Footer */}
                  <div className="pt-3 border-t border-slate-800 space-y-1.5 text-[11px] text-slate-500">
                    <div className="flex justify-between">
                      <span>Model: <strong className="text-slate-300">{singleResult.model_name}</strong> (<span className="text-cyan-400 font-mono">{singleResult.dataset || dataset}</span>)</span>
                      <span>Raw Output: <strong className="text-slate-300 font-mono">{singleResult.raw_predicted_rul}</strong></span>
                    </div>
                    <p className="leading-tight text-[10px] text-slate-600 italic">
                      {singleResult.disclaimer}
                    </p>
                  </div>
                </div>
              ) : (
                <div className="p-8 rounded-2xl bg-slate-900/60 border border-slate-800/80 text-center text-slate-400 space-y-3">
                  <PlayCircle className="w-10 h-10 text-slate-600 mx-auto" />
                  <h4 className="text-sm font-semibold text-slate-300">Ready for Prediction</h4>
                  <p className="text-xs text-slate-500 max-w-xs mx-auto">
                    Fill in sensor telemetry or select a benchmark preset and click "Predict Remaining Useful Life".
                  </p>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Tab 2: Batch Upload */}
        {activeTab === 'upload' && (
          <div className="space-y-6">
            <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg">
              <form onSubmit={handleUploadSubmit} className="space-y-4 max-w-xl mx-auto">
                <div className="border-2 border-dashed border-slate-700 hover:border-cyan-500/60 rounded-2xl p-8 text-center transition cursor-pointer bg-slate-950/40 relative">
                  <input
                    type="file"
                    accept=".csv,.txt"
                    onChange={handleFileChange}
                    className="absolute inset-0 opacity-0 cursor-pointer w-full h-full"
                  />
                  <Upload className="w-10 h-10 text-cyan-400 mx-auto mb-3" />
                  <p className="text-sm font-bold text-white">
                    {file ? file.name : 'Click or drag a NASA test file here'}
                  </p>
                  <p className="text-xs text-slate-400 mt-1">
                    Accepts NASA 26-column whitespace-separated TXT (e.g. test_FD001.txt) or CSV with headers
                  </p>
                  {file && (
                    <span className="mt-3 inline-block px-3 py-1 rounded bg-cyan-950 text-cyan-400 border border-cyan-800 text-xs font-mono">
                      {(file.size / 1024).toFixed(1)} KB selected
                    </span>
                  )}
                </div>

                <div className="grid grid-cols-2 gap-3 items-end">
                  <div>
                    <label className="text-xs text-slate-400 block mb-1">Filter Specific Unit ID (Optional)</label>
                    <input
                      type="number"
                      placeholder="e.g. 1 (Leave empty for all)"
                      value={selectedUnitId}
                      onChange={(e) => setSelectedUnitId(e.target.value)}
                      className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white focus:outline-none focus:border-cyan-500 font-mono"
                    />
                  </div>
                  <button
                    type="submit"
                    disabled={loading || !file}
                    className="w-full py-2.5 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white text-xs font-bold shadow-md shadow-cyan-500/20 transition disabled:opacity-50 flex items-center justify-center gap-2"
                  >
                    {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Upload className="w-4 h-4" />}
                    <span>{loading ? 'Processing File...' : 'Upload & Compute Fleet RUL'}</span>
                  </button>
                </div>
              </form>
            </div>

            {/* Batch Result Table */}
            {batchResult && (
              <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg space-y-4">
                <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                  <div>
                    <h3 className="text-sm font-bold text-white">Batch Telemetry Evaluation Complete</h3>
                    <p className="text-xs text-slate-400">
                      Processed {batchResult.total_records} rows across {batchResult.unique_engines} engine units
                    </p>
                  </div>
                  <span className="px-3 py-1 rounded-full bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 text-xs font-semibold">
                    Model: {batchResult.model_name}
                  </span>
                </div>

                <div className="overflow-x-auto max-h-96 overflow-y-auto">
                  <table className="w-full text-left text-xs text-slate-300">
                    <thead className="bg-slate-800/80 text-slate-400 uppercase tracking-wider text-[10px] sticky top-0">
                      <tr>
                        <th className="py-2.5 px-3">Engine Unit</th>
                        <th className="py-2.5 px-3">Cycles Analyzed</th>
                        <th className="py-2.5 px-3">Last Recorded Cycle</th>
                        <th className="py-2.5 px-3">Predicted RUL</th>
                        <th className="py-2.5 px-3">Est. Failure Cycle</th>
                        <th className="py-2.5 px-3">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/60 font-mono text-[11px]">
                      {batchResult.engine_predictions.map((p) => (
                        <tr key={p.unit_id} className="hover:bg-slate-800/40">
                          <td className="py-3 px-3 font-semibold text-white">Unit #{p.unit_id}</td>
                          <td className="py-3 px-3 text-slate-400">{p.total_cycles_analyzed} cycles</td>
                          <td className="py-3 px-3 text-slate-300">Cycle {p.max_cycle}</td>
                          <td className="py-3 px-3 font-bold text-cyan-400">{p.predicted_rul} cycles</td>
                          <td className="py-3 px-3 text-slate-400">Cycle {p.estimated_failure_cycle}</td>
                          <td className="py-3 px-3 font-sans">
                            <StatusBadge status={p.maintenance_status} size="sm" />
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}
