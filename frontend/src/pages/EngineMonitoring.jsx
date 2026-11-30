import React, { useEffect, useState } from 'react';
import {
  Activity,
  Gauge,
  Layers,
  Search,
  Filter,
  RefreshCw,
  AlertCircle,
  TrendingDown,
  Info
} from 'lucide-react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts';
import Navbar from '../components/Navbar';
import StatusBadge from '../components/StatusBadge';
import { fetchEngines, fetchEngineDetail } from '../services/api';
import { useDataset } from '../context/DatasetContext';

const SENSOR_OPTIONS = [
  { id: 'sensor_2', label: 'Sensor 2: LPC Outlet Temp (°R)' },
  { id: 'sensor_3', label: 'Sensor 3: HPC Outlet Temp (°R)' },
  { id: 'sensor_4', label: 'Sensor 4: LPT Outlet Temp (°R)' },
  { id: 'sensor_7', label: 'Sensor 7: HPC Outlet Pressure (psia)' },
  { id: 'sensor_8', label: 'Sensor 8: Physical Fan Speed (rpm)' },
  { id: 'sensor_9', label: 'Sensor 9: Physical Core Speed (rpm)' },
  { id: 'sensor_11', label: 'Sensor 11: HPC Static Pressure (psia)' },
  { id: 'sensor_12', label: 'Sensor 12: Fuel Flow to Ps30 Ratio' },
  { id: 'sensor_14', label: 'Sensor 14: Corrected Core Speed (rpm)' },
  { id: 'sensor_15', label: 'Sensor 15: Bypass Ratio' },
  { id: 'sensor_20', label: 'Sensor 20: HPT Coolant Bleed (lbm/s)' },
  { id: 'sensor_21', label: 'Sensor 21: LPT Coolant Bleed (lbm/s)' },
];

export default function EngineMonitoring() {
  const { dataset } = useDataset();
  const [isTest, setIsTest] = useState(true);
  const [selectedUnitId, setSelectedUnitId] = useState(1);
  const [selectedSensor, setSelectedSensor] = useState('sensor_4');
  const [engineList, setEngineList] = useState([]);
  const [engineData, setEngineData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Load engine list when dataset or fleet mode changes
  useEffect(() => {
    const loadEngines = async () => {
      try {
        setLoading(true);
        setError(null);
        const list = await fetchEngines(dataset, isTest);
        setEngineList(list);
        if (list.length > 0 && !list.some(e => e.unit_id === selectedUnitId)) {
          setSelectedUnitId(list[0].unit_id);
        }
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    loadEngines();
  }, [dataset, isTest]);

  // Load selected engine detail
  useEffect(() => {
    const loadDetail = async () => {
      if (!selectedUnitId) return;
      try {
        setLoading(true);
        setError(null);
        const data = await fetchEngineDetail(selectedUnitId, dataset, isTest);
        setEngineData(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    loadDetail();
  }, [selectedUnitId, dataset, isTest]);

  return (
    <div className="flex-1 flex flex-col bg-slate-950 min-h-screen">
      <Navbar
        title="Fleet Engine Telemetry & RUL Monitoring"
        subtitle="Individual turbofan degradation trajectories and sensor time series"
      />

      <main className="p-6 md:p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Controls Bar */}
        <div className="flex flex-wrap items-center justify-between gap-4 p-4 rounded-2xl bg-slate-900/80 border border-slate-800">
          <div className="flex items-center gap-3">
            <span className="text-xs font-semibold text-slate-400 uppercase">Dataset:</span>
            <div className="flex rounded-lg bg-slate-950 p-1 border border-slate-800">
              <button
                onClick={() => setIsTest(true)}
                className={`px-3 py-1 rounded-md text-xs font-medium transition ${
                  isTest ? 'bg-cyan-500 text-white' : 'text-slate-400 hover:text-white'
                }`}
              >
                Test Fleet ({engineList.length > 0 && isTest ? `${engineList.length} Engines` : dataset === 'FD001' ? '100 Engines' : '259 Engines'})
              </button>
              <button
                onClick={() => setIsTest(false)}
                className={`px-3 py-1 rounded-md text-xs font-medium transition ${
                  !isTest ? 'bg-cyan-500 text-white' : 'text-slate-400 hover:text-white'
                }`}
              >
                Train Fleet ({dataset === 'FD001' ? '100 Run-to-Failure' : '260 Run-to-Failure'})
              </button>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <label className="text-xs text-slate-400 font-medium">Select Unit ID:</label>
              <select
                value={selectedUnitId}
                onChange={(e) => setSelectedUnitId(parseInt(e.target.value))}
                className="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white focus:outline-none focus:border-cyan-500 font-mono"
              >
                {engineList.map((e) => (
                  <option key={e.unit_id} value={e.unit_id}>
                    Unit #{e.unit_id} ({e.total_cycles} cycles - {e.status})
                  </option>
                ))}
              </select>
            </div>

            <div className="flex items-center gap-2">
              <label className="text-xs text-slate-400 font-medium">Telemetry Sensor:</label>
              <select
                value={selectedSensor}
                onChange={(e) => setSelectedSensor(e.target.value)}
                className="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white focus:outline-none focus:border-cyan-500"
              >
                {SENSOR_OPTIONS.map((opt) => (
                  <option key={opt.id} value={opt.id}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>

        {error && (
          <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Engine Header Card */}
        {engineData && (
          <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg">
            <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4">
              <div>
                <div className="flex items-center gap-3">
                  <h3 className="text-lg font-bold text-white">Engine Unit #{engineData.unit_id}</h3>
                  <StatusBadge status={engineData.current_maintenance_status} size="md" />
                </div>
                <p className="text-xs text-slate-400 mt-0.5">
                  {engineData.is_test_engine
                    ? `NASA Test Engine (Ground truth RUL supplied from RUL_${dataset}.txt)`
                    : 'NASA Training Engine (Run-to-failure complete trajectory)'}
                </p>
              </div>

              <div className="flex items-center gap-6 text-center">
                <div>
                  <span className="text-[10px] text-slate-500 uppercase tracking-wider block">Observed Cycles</span>
                  <span className="text-xl font-extrabold text-white font-mono">{engineData.total_cycles}</span>
                </div>
                <div>
                  <span className="text-[10px] text-slate-500 uppercase tracking-wider block">Predicted RUL at End</span>
                  <span className="text-xl font-extrabold text-cyan-400 font-mono">{engineData.predicted_rul_at_end}</span>
                </div>
                {engineData.ground_truth_rul_at_end !== null && (
                  <div>
                    <span className="text-[10px] text-slate-500 uppercase tracking-wider block">Actual Ground Truth</span>
                    <span className="text-xl font-extrabold text-emerald-400 font-mono">{engineData.ground_truth_rul_at_end}</span>
                  </div>
                )}
              </div>
            </div>

            {/* Trajectory Chart: Actual vs Predicted RUL */}
            <div className="mt-6 space-y-2">
              <div className="flex items-center justify-between">
                <div>
                  <h4 className="text-sm font-bold text-white">Remaining Useful Life (RUL) Trajectory</h4>
                  <p className="text-xs text-slate-400">Predicted degradation curve versus ground-truth RUL</p>
                </div>
                <div className="flex items-center gap-4 text-xs font-medium">
                  <span className="flex items-center gap-1.5 text-cyan-400">
                    <span className="w-3 h-0.5 bg-cyan-400"></span> Predicted RUL
                  </span>
                  <span className="flex items-center gap-1.5 text-emerald-400">
                    <span className="w-3 h-0.5 bg-emerald-400"></span> Ground Truth RUL
                  </span>
                </div>
              </div>

              <div className="h-72 w-full pt-2">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={engineData.cycle_history}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="cycle" stroke="#64748b" label={{ value: 'Operating Cycle', position: 'insideBottom', offset: -5, fill: '#64748b', fontSize: 11 }} />
                    <YAxis stroke="#64748b" label={{ value: 'RUL (Cycles)', angle: -90, position: 'insideLeft', fill: '#64748b', fontSize: 11 }} />
                    <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', color: '#fff' }} />
                    <Line type="monotone" dataKey="predicted_rul" stroke="#06b6d4" strokeWidth={2.5} dot={false} name="Predicted RUL" />
                    <Line type="monotone" dataKey="rul" stroke="#10b981" strokeWidth={2} strokeDasharray="4 4" dot={false} name="Ground Truth RUL" />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Sensor Telemetry Chart */}
            <div className="mt-8 space-y-2 pt-6 border-t border-slate-800">
              <div className="flex items-center justify-between">
                <div>
                  <h4 className="text-sm font-bold text-white">Physical Sensor Measurement Over Cycles</h4>
                  <p className="text-xs text-slate-400">
                    {SENSOR_OPTIONS.find(s => s.id === selectedSensor)?.label}
                  </p>
                </div>
                <span className="text-xs font-mono text-slate-400 bg-slate-950 px-2.5 py-1 rounded border border-slate-800">
                  {selectedSensor}
                </span>
              </div>

              <div className="h-64 w-full pt-2">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={engineData.cycle_history}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="cycle" stroke="#64748b" label={{ value: 'Operating Cycle', position: 'insideBottom', offset: -5, fill: '#64748b', fontSize: 11 }} />
                    <YAxis stroke="#64748b" domain={['auto', 'auto']} />
                    <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', color: '#fff' }} />
                    <Line type="monotone" dataKey={selectedSensor} stroke="#f59e0b" strokeWidth={2} dot={false} name={selectedSensor} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
