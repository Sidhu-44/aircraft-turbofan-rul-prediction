import React from 'react';
import { CheckCircle2, AlertTriangle, AlertOctagon } from 'lucide-react';

export default function StatusBadge({ status, size = 'md' }) {
  const s = status || 'Healthy';
  
  const sizeClasses = size === 'sm' 
    ? 'px-2 py-0.5 text-xs' 
    : size === 'lg' 
    ? 'px-3 py-1.5 text-sm font-semibold' 
    : 'px-2.5 py-1 text-xs font-medium';

  if (s === 'Critical') {
    return (
      <span className={`inline-flex items-center gap-1.5 rounded-full border border-rose-500/30 bg-rose-500/10 text-rose-400 ${sizeClasses}`}>
        <AlertOctagon className={size === 'sm' ? 'w-3 h-3' : 'w-4 h-4'} />
        Critical (≤ 10)
      </span>
    );
  }

  if (s === 'Warning') {
    return (
      <span className={`inline-flex items-center gap-1.5 rounded-full border border-amber-500/30 bg-amber-500/10 text-amber-400 ${sizeClasses}`}>
        <AlertTriangle className={size === 'sm' ? 'w-3 h-3' : 'w-4 h-4'} />
        Warning (11–30)
      </span>
    );
  }

  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border border-emerald-500/30 bg-emerald-500/10 text-emerald-400 ${sizeClasses}`}>
      <CheckCircle2 className={size === 'sm' ? 'w-3 h-3' : 'w-4 h-4'} />
      Healthy (&gt; 30)
    </span>
  );
}
