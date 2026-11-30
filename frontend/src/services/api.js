const API_BASE = '/api';

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error('Failed to fetch system health');
  return res.json();
}

export async function fetchDatasetSummary(dataset = 'FD001') {
  const res = await fetch(`${API_BASE}/dataset/summary?dataset=${dataset}`);
  if (!res.ok) throw new Error('Failed to fetch dataset summary');
  return res.json();
}

export async function fetchSensorAnalytics(dataset = 'FD001') {
  const res = await fetch(`${API_BASE}/sensors/analytics?dataset=${dataset}`);
  if (!res.ok) throw new Error('Failed to fetch sensor analytics');
  return res.json();
}

export async function fetchModelsInfo(dataset = 'FD001') {
  const res = await fetch(`${API_BASE}/models?dataset=${dataset}`);
  if (!res.ok) throw new Error('Failed to fetch models info');
  return res.json();
}

export async function fetchModelMetrics(dataset = 'FD001') {
  const res = await fetch(`${API_BASE}/models/metrics?dataset=${dataset}`);
  if (!res.ok) throw new Error('Failed to fetch model metrics');
  return res.json();
}

export async function triggerModelTraining(dataset = 'FD001') {
  const res = await fetch(`${API_BASE}/models/train?dataset=${dataset}`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to trigger model training');
  return res.json();
}

export async function predictManual(payload) {
  const res = await fetch(`${API_BASE}/predict`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Prediction failed');
  }
  return res.json();
}

export async function predictUpload(file, selectedUnitId = null, dataset = 'FD001') {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('dataset', dataset);
  if (selectedUnitId !== null && selectedUnitId !== undefined && selectedUnitId !== '') {
    formData.append('selected_unit_id', selectedUnitId);
  }

  const res = await fetch(`${API_BASE}/predict/upload`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Upload prediction failed');
  }
  return res.json();
}

export async function fetchEngines(dataset = 'FD001', isTest = true) {
  const res = await fetch(`${API_BASE}/engines?dataset=${dataset}&is_test=${isTest}`);
  if (!res.ok) throw new Error('Failed to fetch engines');
  return res.json();
}

export async function fetchEngineDetail(engineId, dataset = 'FD001', isTest = true) {
  const res = await fetch(`${API_BASE}/engines/${engineId}?dataset=${dataset}&is_test=${isTest}`);
  if (!res.ok) throw new Error(`Failed to fetch telemetry for engine ${engineId}`);
  return res.json();
}

export async function fetchPredictionsHistory({ limit = 50, offset = 0, unitId = null, status = null, inputMode = null, sortBy = 'timestamp', order = 'desc' } = {}) {
  const params = new URLSearchParams({ limit, offset, sort_by: sortBy, order });
  if (unitId) params.append('unit_id', unitId);
  if (status) params.append('status', status);
  if (inputMode) params.append('input_mode', inputMode);

  const res = await fetch(`${API_BASE}/predictions?${params.toString()}`);
  if (!res.ok) throw new Error('Failed to fetch prediction history');
  return res.json();
}

export async function fetchPredictionDetail(id) {
  const res = await fetch(`${API_BASE}/predictions/${id}`);
  if (!res.ok) throw new Error(`Failed to fetch prediction #${id}`);
  return res.json();
}
