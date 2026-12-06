import React from 'react';
import { priorityBadgeClass, slaBadgeClass, statusBadgeClass } from '../../utils/formatters';

export const GlassCard: React.FC<{
  children: React.ReactNode;
  className?: string;
  onClick?: () => void;
}> = ({ children, className = '', onClick }) => (
  <div
    onClick={onClick}
    className={`glass-panel p-5 ${onClick ? 'cursor-pointer glass-card-hover' : ''} ${className}`}
  >
    {children}
  </div>
);

export const MetricCard: React.FC<{
  label: string;
  value: string | number;
  subtitle?: string;
  accentColor?: string;
  icon?: React.ReactNode;
}> = ({ label, value, subtitle, accentColor = 'text-blue-400', icon }) => (
  <div className="glass-panel p-5 flex items-start justify-between">
    <div>
      <p className="text-xs font-medium uppercase tracking-wider text-slate-500 dark:text-slate-400">{label}</p>
      <p className={`text-2xl sm:text-3xl font-bold mt-1.5 font-mono ${accentColor}`}>{value}</p>
      {subtitle && <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">{subtitle}</p>}
    </div>
    {icon && (
      <div className="p-2.5 rounded-xl bg-blue-500/10 border border-blue-500/20 text-blue-400">
        {icon}
      </div>
    )}
  </div>
);

export const PriorityBadge: React.FC<{ priority: string }> = ({ priority }) => (
  <span className={`px-2.5 py-0.5 rounded-full text-xs font-mono font-semibold ${priorityBadgeClass(priority)}`}>
    {priority}
  </span>
);

export const StatusBadge: React.FC<{ status: string }> = ({ status }) => (
  <span className={`px-2.5 py-0.5 rounded-full text-xs font-medium ${statusBadgeClass(status)}`}>
    {status.replace('_', ' ')}
  </span>
);

export const SLABadge: React.FC<{ slaStatus: string; remainingText?: string }> = ({ slaStatus, remainingText }) => (
  <span className={`px-2.5 py-0.5 rounded-full text-xs font-mono ${slaBadgeClass(slaStatus)}`}>
    {remainingText || slaStatus}
  </span>
);
