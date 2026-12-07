import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  PlayCircle,
  Activity,
  Sliders,
  LineChart,
  History,
  Info,
  Plane,
  ShieldCheck
} from 'lucide-react';
import { useDataset } from '../context/DatasetContext';

const NAV_ITEMS = [
  { path: '/', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/predict', label: 'RUL Prediction', icon: PlayCircle },
  { path: '/monitoring', label: 'Engine Monitoring', icon: Activity },
  { path: '/analytics', label: 'Sensor Analytics', icon: Sliders },
  { path: '/models', label: 'Model Performance', icon: LineChart },
  { path: '/history', label: 'Prediction History', icon: History },
  { path: '/about', label: 'About Project', icon: Info },
];

export default function Sidebar() {
  const { dataset } = useDataset();

  return (
    <aside className="w-64 bg-slate-900/90 border-r border-slate-800 flex flex-col shrink-0 min-h-screen select-none backdrop-blur-md transition-colors duration-200">
      {/* Brand Header */}
      <div className="p-5 border-b border-slate-800/80 flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center text-white shadow-lg shadow-cyan-500/20">
          <Plane className="w-5 h-5 -rotate-45" />
        </div>
        <div>
          <h1 className="text-base font-bold text-white tracking-wide flex items-center gap-1.5">
            AeroRUL <span className="text-[10px] uppercase font-semibold px-1.5 py-0.5 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">NASA</span>
          </h1>
          <p className="text-xs text-slate-400 font-mono">C-MAPSS {dataset}</p>
        </div>
      </div>

      {/* Nav List */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        <div className="px-3 pb-2 text-[10px] font-semibold tracking-wider text-slate-500 uppercase">
          Navigation
        </div>
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-150 ${
                  isActive
                    ? 'bg-cyan-500/15 text-cyan-400 border border-cyan-500/30 shadow-sm shadow-cyan-500/10'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
                }`
              }
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* System Status Card */}
      <div className="p-4 border-t border-slate-800 bg-slate-950/40 m-3 rounded-xl border border-slate-800/60">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-semibold text-slate-400 flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
            System Online
          </span>
          <span className="text-[10px] font-mono text-cyan-400 px-1.5 py-0.5 rounded bg-cyan-950/60 border border-cyan-800/40">
            {dataset}
          </span>
        </div>
        <p className="text-[11px] text-slate-500 leading-tight">
          Supervised regression platform for turbofan fleet predictive maintenance.
        </p>
      </div>
    </aside>
  );
}
