import React, { useEffect, useState } from 'react';
import {
  Sliders,
  BarChart3,
  Layers,
  Info,
  CheckCircle2,
  AlertCircle,
  RefreshCw,
  TrendingDown,
  TrendingUp,
  Cpu
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
  ReferenceLine
} from 'recharts';
import Navbar from '../components/Navbar';
import { fetchSensorAnalytics } from '../services/api';
import { useDataset } from '../context/DatasetContext';

export default function SensorAnalytics() {
  const { dataset } = useDataset();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedSensor, setSelectedSensor] = useState(null);

  useEffect(() => {
    const load = async () => {
      try {
        setLoading(true);
        setError(null);
        const res = await fetchSensorAnalytics(dataset);
        setData(res);
        if (res.sensors && res.sensors.length > 0) {
          setSelectedSensor(res.sensors[1]); // Default to sensor_2
        }
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [dataset]);

  if (loading) {
    return (
      <div className="flex-1 flex flex-col bg-slate-950 min-h-screen">
        <Navbar title="Sensor Analytics & Correlation Matrix" subtitle="Exploratory data analysis of 21 physical engine sensors" />
        <div className="p-8 flex-1 flex flex-col items-center justify-center text-slate-400 gap-3">
          <RefreshCw className="w-8 h-8 animate-spin text-cyan-400" />
          <p className="text-sm">Computing sensor distributions and correlation matrix...</p>
        </div>
      </div>
    );
  }

  const sortedByCorr = data?.sensors
    ? [...data.sensors]
        .filter((s) => !s.is_constant)
        .sort((a, b) => Math.abs(b.correlation_with_rul) - Math.abs(a.correlation_with_rul))
    : [];

  return (
    <div className="flex-1 flex flex-col bg-slate-950 min-h-screen">
      <Navbar
        title="Sensor Analytics & Correlation Matrix"
        subtitle={`NASA C-MAPSS ${dataset} physical sensor diagnostics and degradation correlations`}
      />

      <main className="p-6 md:p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Callout: Variance Analysis Notice */}
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 flex items-start gap-3">
          <Info className="w-5 h-5 text-cyan-400 shrink-0 mt-0.5" />
          <div className="text-xs space-y-1">
            <span className="font-bold text-white block">NASA {dataset} Sensor Variance & Regime Analysis:</span>
            {dataset === 'FD001' ? (
              <p className="text-slate-400 leading-relaxed">
                In operational condition FD001 (sea-level, single flight condition), sensors{' '}
                <strong className="text-amber-400 font-mono">1, 5, 10, 16, 18, 19</strong> and{' '}
                <strong className="text-amber-400 font-mono">setting_3</strong> exhibit near-zero variance
                (constant readings). These are flagged below and automatically filtered during feature selection to
                prevent rank deficiency in regression.
              </p>
            ) : (
              <p className="text-slate-400 leading-relaxed">
                In operational condition FD002 (six complex flight conditions: altitude 0–42,000 ft, Mach 0.0–0.84, throttle resolver angle 20–100°), all{' '}
                <strong className="text-cyan-400 font-mono">21 sensors</strong> and{' '}
                <strong className="text-cyan-400 font-mono">3 operational settings</strong> undergo significant multi-regime variation.
                Zero sensors are invariant, requiring the model to capture degradation amidst changing atmospheric and flight regimes.
              </p>
            )}
          </div>
        </div>

        {/* Correlation with RUL Chart */}
        <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <BarChart3 className="w-4 h-4 text-cyan-400" />
                Sensor Correlation with Remaining Useful Life (RUL)
              </h3>
              <p className="text-xs text-slate-400">
                Pearson correlation coefficients against ground-truth RUL across training cycles
              </p>
            </div>
            <span className="text-xs font-mono text-cyan-400 bg-cyan-950/60 px-2.5 py-1 rounded border border-cyan-800/40">
              Active Informative Sensors: {sortedByCorr.length}
            </span>
          </div>

          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={sortedByCorr} margin={{ top: 10, right: 10, left: 0, bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="name" stroke="#64748b" tick={{ fontSize: 11 }} angle={-30} textAnchor="end" />
                <YAxis stroke="#64748b" domain={[-1, 1]} tick={{ fontSize: 11 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', color: '#fff', fontSize: '11px' }}
                  formatter={(val) => [val, 'Pearson Corr with RUL']}
                />
                <ReferenceLine y={0} stroke="#475569" />
                <Bar dataKey="correlation_with_rul" name="Correlation">
                  {sortedByCorr.map((entry, index) => (
                    <Cell
                      key={`corr-cell-${index}`}
                      fill={entry.correlation_with_rul >= 0 ? '#10b981' : '#f43f5e'}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="text-[11px] text-slate-500 italic">
            * Negative correlation means sensor reading increases as engine degrades (RUL decreases), e.g. Sensor 4 (LPT outlet temp) and Sensor 11 (HPC static pressure).
          </p>
        </div>

        {/* Full 21 Sensors Diagnostics Table */}
        <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <div>
              <h3 className="text-sm font-bold text-white">Sensor Specifications & Summary Statistics</h3>
              <p className="text-xs text-slate-400">All 21 telemetry channels recorded in NASA C-MAPSS</p>
            </div>
            <span className="text-xs text-slate-400 font-mono">
              {dataset === 'FD001' ? '20,631' : '53,759'} Training Readings ({dataset})
            </span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-800/80 text-slate-400 uppercase tracking-wider text-[10px] border-b border-slate-800">
                <tr>
                  <th className="py-2.5 px-3">Sensor</th>
                  <th className="py-2.5 px-3">Description</th>
                  <th className="py-2.5 px-3">Subsystem</th>
                  <th className="py-2.5 px-3">Units</th>
                  <th className="py-2.5 px-3">Mean</th>
                  <th className="py-2.5 px-3">Std Dev</th>
                  <th className="py-2.5 px-3">Range [Min - Max]</th>
                  <th className="py-2.5 px-3">Corr (RUL)</th>
                  <th className="py-2.5 px-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono text-[11px]">
                {data?.sensors.map((s) => (
                  <tr key={s.name} className="hover:bg-slate-800/40 transition">
                    <td className="py-2.5 px-3 font-bold text-cyan-400">{s.name}</td>
                    <td className="py-2.5 px-3 font-sans text-white text-xs">{s.description}</td>
                    <td className="py-2.5 px-3 font-sans text-slate-400">{s.subsystem}</td>
                    <td className="py-2.5 px-3 text-slate-400">{s.unit}</td>
                    <td className="py-2.5 px-3 text-slate-200">{s.mean}</td>
                    <td className="py-2.5 px-3 text-slate-200">{s.std}</td>
                    <td className="py-2.5 px-3 text-slate-400">[{s.min} – {s.max}]</td>
                    <td className={`py-2.5 px-3 font-bold ${s.correlation_with_rul > 0 ? 'text-emerald-400' : s.correlation_with_rul < 0 ? 'text-rose-400' : 'text-slate-500'}`}>
                      {s.is_constant ? '0.000' : s.correlation_with_rul}
                    </td>
                    <td className="py-2.5 px-3 font-sans">
                      {s.is_constant ? (
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/30">
                          Invariant (Std ≈ 0)
                        </span>
                      ) : (
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-cyan-500/10 text-cyan-400 border border-cyan-500/30">
                          Informative
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </main>
    </div>
  );
}
