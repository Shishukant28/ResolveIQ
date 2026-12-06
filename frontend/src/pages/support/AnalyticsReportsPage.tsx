import React, { useEffect, useMemo, useState } from 'react';
import { BarChart3, Download, FileSpreadsheet, FileText, Loader2, RefreshCw } from 'lucide-react';
import {
  Bar, BarChart, CartesianGrid, Cell, Legend, Pie, PieChart, ResponsiveContainer,
  Tooltip, XAxis, YAxis, LineChart, Line,
} from 'recharts';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard } from '../../components/ui/GlassComponents';
import { apiFetch, downloadAuthenticatedReport } from '../../services/api';
import { useTheme } from '../../context/ThemeContext';

const COLORS = ['#38bdf8', '#34d399', '#fbbf24', '#f87171', '#a78bfa', '#fb923c', '#2dd4bf'];

export const AnalyticsReportsPage: React.FC = () => {
  const { theme } = useTheme();
  const chartText = theme === 'dark' ? '#cbd5e1' : '#475569';
  const chartGrid = theme === 'dark' ? 'rgba(148,163,184,.24)' : 'rgba(100,116,139,.22)';
  const tooltipStyle = { background: theme === 'dark' ? 'rgba(15,23,42,.96)' : 'rgba(255,255,255,.96)', border: `1px solid ${theme === 'dark' ? 'rgba(148,163,184,.25)' : 'rgba(100,116,139,.2)'}`, borderRadius: 12, color: theme === 'dark' ? '#f8fafc' : '#0f172a', boxShadow: '0 12px 32px rgba(15,23,42,.16)' };
  const [dashboard, setDashboard] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [downloading, setDownloading] = useState<string | null>(null);
  const [categoryFilter, setCategoryFilter] = useState('All');
  const [departmentFilter, setDepartmentFilter] = useState('All');

  const loadDashboard = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await apiFetch('/api/v1/analytics/dashboard');
      setDashboard(data);
    } catch (err: any) {
      setError(err?.message || 'Unable to load analytics. Please refresh.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { void loadDashboard(); }, []);

  const handleExport = async (reportType: string, format: 'pdf' | 'xlsx') => {
    const key = `${reportType}_${format}`;
    setDownloading(key);
    setError('');
    try {
      await downloadAuthenticatedReport(reportType, format, categoryFilter, departmentFilter);
    } catch (err: any) {
      setError(err?.message || `Unable to export ${format.toUpperCase()} report.`);
    } finally {
      setDownloading(null);
    }
  };

  const reportCards = [
    { type: 'ticket_management', title: 'Ticket Management Report', desc: 'Complete complaint register with descriptions, requester details, assignment, priority, SLA, AI analysis and resolution notes.' },
    { type: 'sla_performance', title: 'SLA Performance Report', desc: 'Response and resolution targets, due dates, SLA status and breach analysis.' },
    { type: 'department_performance', title: 'Department Volume Report', desc: 'Department-wise complaint counts, active/resolved ratios, critical and escalated cases.' },
    { type: 'nlp_analytics', title: 'NLP Analytics Report', desc: 'AI classification confidence, predicted subcategories, sentiment and generated summaries.' },
    { type: 'duplicate_issues', title: 'Duplicate Incident Report', desc: 'Similarity matches, source and matched complaints, review status and detection dates.' },
    { type: 'ai_model_evaluation', title: 'AI Model Registry Report', desc: 'Accuracy, precision, recall and F1 benchmarks across registered models.' },
  ];

  const kpis = dashboard?.kpis || {};
  const charts = dashboard?.charts && typeof dashboard.charts === 'object' ? dashboard.charts : {};
  const asChartRows = (value: unknown) => Array.isArray(value) ? value.filter((row: any) => row && typeof row.name === 'string' && Number.isFinite(Number(row.count))).map((row: any) => ({ ...row, count: Number(row.count) })) : [];
  const statusData = useMemo(() => asChartRows(charts.by_status), [charts.by_status]);
  const categoryData = useMemo(() => asChartRows(charts.by_category), [charts.by_category]);
  const priorityData = useMemo(() => asChartRows(charts.by_priority), [charts.by_priority]);
  const departmentData = useMemo(() => asChartRows(charts.by_department), [charts.by_department]);
  const slaData = useMemo(() => asChartRows(charts.sla_breakdown), [charts.sla_breakdown]);

  const metricCards = [
    { label: 'Total Complaints', value: kpis.total_tickets ?? 0, tone: 'text-white' },
    { label: 'Resolved / Closed', value: kpis.resolved_tickets ?? 0, tone: 'text-emerald-300' },
    { label: 'Open Complaints', value: kpis.open_tickets ?? 0, tone: 'text-sky-300' },
    { label: 'In Progress', value: kpis.in_progress_tickets ?? 0, tone: 'text-amber-300' },
    { label: 'Critical (P1)', value: kpis.critical_tickets ?? 0, tone: 'text-rose-300' },
    { label: 'SLA Compliance', value: `${kpis.sla_compliance_rate ?? 0}%`, tone: 'text-emerald-300' },
  ];

  return (
    <AppShellLayout portalScope="support">
      <div className="space-y-6">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">Analytics & Operational Reports</h1>
            <p className="text-xs sm:text-sm text-slate-400 mt-1">Live complaint analytics with visual PDF and Excel exports.</p>
          </div>
          <button type="button" onClick={() => void loadDashboard()} className="btn-secondary py-2 px-3 text-xs">
            <RefreshCw className="w-3.5 h-3.5" /> Refresh analytics
          </button>
        </div>

        {error && <div role="alert" className="rounded-xl border border-rose-400/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">{error}</div>}

        {!loading && !error && !dashboard && <div role="status" className="rounded-xl border border-amber-400/30 bg-amber-500/10 px-4 py-3 text-sm text-amber-700 dark:text-amber-200">Analytics data is not available yet. Use Refresh analytics to try again.</div>}

        <section className="space-y-3">
          <div className="flex items-center gap-2"><BarChart3 className="w-4 h-4 text-sky-300" /><h2 className="font-semibold">Complaint Overview</h2></div>
          {loading ? <GlassCard className="p-8 flex items-center justify-center gap-2 text-slate-400"><Loader2 className="w-4 h-4 animate-spin" /> Loading analytics...</GlassCard> : (
            <>
              <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3">
                {metricCards.map((metric) => <GlassCard key={metric.label} className="p-4"><p className="text-[11px] text-slate-400">{metric.label}</p><p className={`text-2xl font-bold mt-1 ${metric.tone}`}>{metric.value}</p></GlassCard>)}
              </div>
              <div className="grid lg:grid-cols-2 gap-5">
                <GlassCard className="p-4">
                  <h3 className="text-sm font-semibold mb-3">Complaints by Category</h3>
                  <div className="h-64">{categoryData.length ? <ResponsiveContainer width="100%" height="100%"><BarChart data={categoryData} margin={{ top: 8, right: 12, left: -18, bottom: 25 }}><CartesianGrid strokeDasharray="3 3" stroke={chartGrid} /><XAxis dataKey="name" tick={{ fill: chartText, fontSize: 10 }} angle={-18} textAnchor="end" interval={0} /><YAxis allowDecimals={false} tick={{ fill: chartText, fontSize: 10 }} /><Tooltip contentStyle={tooltipStyle} /><Bar dataKey="count" name="Complaints" fill="#38bdf8" radius={[5, 5, 0, 0]} /></BarChart></ResponsiveContainer> : <p className="text-sm text-slate-500">No category data available.</p>}</div>
                </GlassCard>
                <GlassCard className="p-4">
                  <h3 className="text-sm font-semibold mb-3">Complaint Status Distribution</h3>
                  <div className="h-64">{statusData.length ? <ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={statusData} dataKey="count" nameKey="name" cx="50%" cy="48%" outerRadius={85} label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}>{statusData.map((entry: any, index: number) => <Cell key={entry.name} fill={COLORS[index % COLORS.length]} />)}</Pie><Tooltip contentStyle={tooltipStyle} /><Legend /></PieChart></ResponsiveContainer> : <p className="text-sm text-slate-500">No status data available.</p>}</div>
                </GlassCard>
                <GlassCard className="p-4">
                  <h3 className="text-sm font-semibold mb-3">Priority Distribution</h3>
                  <div className="h-60">{priorityData.length ? <ResponsiveContainer width="100%" height="100%"><BarChart data={priorityData}><CartesianGrid strokeDasharray="3 3" stroke={chartGrid} /><XAxis dataKey="name" tick={{ fill: chartText, fontSize: 11 }} /><YAxis allowDecimals={false} tick={{ fill: chartText, fontSize: 10 }} /><Tooltip contentStyle={tooltipStyle} /><Bar dataKey="count" name="Complaints" fill="#f59e0b" radius={[5, 5, 0, 0]} /></BarChart></ResponsiveContainer> : <p className="text-sm text-slate-500">No priority data available.</p>}</div>
                </GlassCard>
                <GlassCard className="p-4">
                  <h3 className="text-sm font-semibold mb-3">Department-wise Complaints</h3>
                  <div className="h-60">{departmentData.length ? <ResponsiveContainer width="100%" height="100%"><BarChart data={departmentData} layout="vertical" margin={{ left: 18 }}><CartesianGrid strokeDasharray="3 3" stroke={chartGrid} /><XAxis type="number" allowDecimals={false} tick={{ fill: chartText, fontSize: 10 }} /><YAxis type="category" dataKey="name" width={125} tick={{ fill: chartText, fontSize: 10 }} /><Tooltip contentStyle={tooltipStyle} /><Bar dataKey="count" name="Complaints" fill="#a78bfa" radius={[0, 5, 5, 0]} /></BarChart></ResponsiveContainer> : <p className="text-sm text-slate-500">No department data available.</p>}</div>
                </GlassCard>
                <GlassCard className="p-4 lg:col-span-2">
                  <h3 className="text-sm font-semibold mb-3">SLA Performance Breakdown</h3>
                  <div className="h-52">{slaData.length ? <ResponsiveContainer width="100%" height="100%"><LineChart data={slaData}><CartesianGrid strokeDasharray="3 3" stroke={chartGrid} /><XAxis dataKey="name" tick={{ fill: chartText, fontSize: 11 }} /><YAxis allowDecimals={false} tick={{ fill: chartText, fontSize: 10 }} /><Tooltip contentStyle={tooltipStyle} /><Line type="monotone" dataKey="count" name="Complaints" stroke="#34d399" strokeWidth={3} activeDot={{ r: 6 }} /></LineChart></ResponsiveContainer> : <p className="text-sm text-slate-500">No SLA data available.</p>}</div>
                </GlassCard>
              </div>
            </>
          )}
        </section>

        <GlassCard className="p-4 flex flex-wrap items-center gap-3">
          <span className="text-xs font-semibold text-slate-300">Export Scope:</span>
          <select value={categoryFilter} onChange={(e) => setCategoryFilter(e.target.value)} className="glass-input text-xs py-1.5 w-auto bg-slate-900">
            <option value="All">All Categories</option><option value="Network">Network</option><option value="Hardware">Hardware</option><option value="Software">Software</option><option value="Cybersecurity">Cybersecurity</option>
          </select>
          <select value={departmentFilter} onChange={(e) => setDepartmentFilter(e.target.value)} className="glass-input text-xs py-1.5 w-auto bg-slate-900">
            <option value="All">All Departments</option><option value="Engineering & Cloud">Engineering & Cloud</option><option value="Finance & Accounting">Finance & Accounting</option><option value="Human Resources & Ops">Human Resources & Ops</option>
          </select>
          <span className="text-[11px] text-slate-500">Filters apply to charts and complaint details in exported reports.</span>
        </GlassCard>

        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {reportCards.map((rc) => (
            <GlassCard key={rc.type} className="p-5 flex flex-col justify-between space-y-4">
              <div><h3 className="font-bold text-sm text-white">{rc.title}</h3><p className="text-xs text-slate-400 mt-1 leading-relaxed">{rc.desc}</p></div>
              <div className="flex gap-2 pt-3 border-t border-white/10">
                <button type="button" onClick={() => handleExport(rc.type, 'pdf')} disabled={Boolean(downloading)} className="btn-secondary flex-1 py-2 text-xs justify-center">
                  {downloading === `${rc.type}_pdf` ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <FileText className="w-3.5 h-3.5 text-red-400" />} Export PDF
                </button>
                <button type="button" onClick={() => handleExport(rc.type, 'xlsx')} disabled={Boolean(downloading)} className="btn-secondary flex-1 py-2 text-xs justify-center">
                  {downloading === `${rc.type}_xlsx` ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <FileSpreadsheet className="w-3.5 h-3.5 text-emerald-400" />} Export Excel
                </button>
              </div>
            </GlassCard>
          ))}
        </div>
      </div>
    </AppShellLayout>
  );
};
