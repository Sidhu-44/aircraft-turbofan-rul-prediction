import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { DatasetProvider } from './context/DatasetContext';
import { ThemeProvider } from './context/ThemeContext';
import Sidebar from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import RulPrediction from './pages/RulPrediction';
import EngineMonitoring from './pages/EngineMonitoring';
import SensorAnalytics from './pages/SensorAnalytics';
import ModelPerformance from './pages/ModelPerformance';
import PredictionHistory from './pages/PredictionHistory';
import AboutProject from './pages/AboutProject';

export default function App() {
  return (
    <ThemeProvider>
      <DatasetProvider>
        <Router>
          <div className="flex min-h-screen bg-slate-950 text-slate-100 font-sans antialiased selection:bg-cyan-500 selection:text-white transition-colors duration-200">
            {/* Fixed Left Sidebar */}
            <Sidebar />

            {/* Dynamic Route Content */}
            <div className="flex-1 flex flex-col min-w-0 overflow-y-auto">
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/predict" element={<RulPrediction />} />
                <Route path="/monitoring" element={<EngineMonitoring />} />
                <Route path="/analytics" element={<SensorAnalytics />} />
                <Route path="/models" element={<ModelPerformance />} />
                <Route path="/history" element={<PredictionHistory />} />
                <Route path="/about" element={<AboutProject />} />
                {/* Fallback to Dashboard */}
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </div>
          </div>
        </Router>
      </DatasetProvider>
    </ThemeProvider>
  );
}
