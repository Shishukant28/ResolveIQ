import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { AlertTriangle, CheckCircle2, Clock, FolderKanban, ShieldAlert, BookOpen, Info } from 'lucide-react';
import { Bar, BarChart, CartesianGrid, Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard, MetricCard, PriorityBadge, SLABadge, StatusBadge } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';
import { TicketRecord } from '../../types';
import { formatRemainingTime } from '../../utils/formatters';

export const SupportDashboard: React.FC = () => {
  const [analytics, setAnalytics] = useState<any>(null);
  const [criticalTickets, setCriticalTickets] = useState<TicketRecord[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      apiFetch('/api/v1/analytics/dashboard'),
      apiFetch<{ items: TicketRecord[] }>('/api/v1/tickets?priority=P1'),
    ])
      .then(([dash, crit]) => {
        setAnalytics(dash);
        setCriticalTickets(crit.items || []);
      })
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  const kpis = analytics?.kpis || {};
  const charts = analytics?.charts || {};
  const total = Number(kpis.total_tickets || 0);
  const unassigned = Number(kpis.unassigned_tickets || 0);
  const assigned = Number(kpis.assigned_tickets || 0);
  const priorityData = charts.by_priority || [];
  const slaData = (charts.sla_breakdown || []).filter((x: any) => Number(x.count) > 0);
  const statusData = charts.by_status || [];
  const resolved = Number(kpis.resolved_tickets || 0);
  const assignmentData = [{ name: 'Assigned active', value: assigned }, { name: 'Unassigned active', value: unassigned }, { name: 'Resolved / closed', value: resolved }];
  const chartColors = ['#38bdf8', '#34d399', '#fbbf24', '#f87171', '#a78bfa', '#fb923c'];

  return (
    <AppShellLayout portalScope="support">
      <div className="space-y-8">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 text-xs font-mono uppercase tracking-wider mb-2">
              <ShieldAlert className="w-3.5 h-3.5 text-indigo-400" />
              Technical Team Command Center
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">Incident Operations Workspace</h1>
            <p className="text-xs sm:text-sm text-slate-400 mt-1">
              Active queues, P1 critical escalations, and SLA compliance monitoring.
            </p>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/support/unassigned" className="btn-primary py-2.5 px-4 text-xs">
              <Clock className="w-4 h-4" />
              Unassigned Queue ({kpis.unassigned_tickets || 0})
            </Link>
            <Link to="/support/knowledge-base" className="btn-secondary py-2.5 px-3 text-xs">
              Runbooks & RAG
            </Link>
          </div>
        </div>

        {/* Operational KPIs */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricCard label="Incoming Total" value={kpis.total_tickets || 0} subtitle="Enterprise Incidents" icon={<FolderKanban className="w-5 h-5 text-indigo-400" />} />
          <MetricCard label="Unassigned" value={kpis.unassigned_tickets || 0} subtitle="Requires Agent Triage" accentColor="text-amber-400" icon={<Clock className="w-5 h-5 text-amber-400" />} />
          <MetricCard label="P1 Critical" value={kpis.critical_tickets || 0} subtitle="15m Response Target" accentColor="text-red-400" icon={<AlertTriangle className="w-5 h-5 text-red-400" />} />
          <MetricCard label="SLA Compliance" value={`${kpis.sla_compliance_rate ?? 0}%`} subtitle="On Track or Met" accentColor="text-emerald-400" icon={<CheckCircle2 className="w-5 h-5 text-emerald-400" />} />
        </div>

        {/* Visual explanation of the four operational KPIs */}
        <section className="space-y-3">
          <div className="flex items-center gap-2">
            <FolderKanban className="w-4 h-4 text-cyan-400" />
            <h2 className="text-sm font-bold">Incident Metrics at a Glance</h2>
            <span className="text-[11px] text-slate-500">Live visual breakdown of the four cards above</span>
          </div>
          <div className="grid md:grid-cols-2 gap-4">
            <GlassCard className="p-4">
              <div className="flex items-start justify-between gap-3 mb-2"><div><h3 className="text-sm font-semibold">Incoming Total — Status Breakdown</h3><p className="text-[11px] text-slate-400">How all {total} complaints are currently progressing</p></div><span className="text-lg font-bold text-cyan-300">{total}</span></div>
              <div className="h-52">{statusData.length ? <ResponsiveContainer width="100%" height="100%"><BarChart data={statusData} margin={{ top: 8, right: 8, left: -20, bottom: 4 }}><CartesianGrid strokeDasharray="3 3" stroke="#334155" /><XAxis dataKey="name" tick={{ fill: '#cbd5e1', fontSize: 10 }} /><YAxis allowDecimals={false} tick={{ fill: '#cbd5e1', fontSize: 10 }} /><Tooltip /><Bar dataKey="count" name="Complaints" radius={[5,5,0,0]}>{statusData.map((entry: any, i: number) => <Cell key={entry.name} fill={chartColors[i % chartColors.length]} />)}</Bar></BarChart></ResponsiveContainer> : <p className="text-xs text-slate-500 pt-8 text-center">No status data available yet.</p>}</div>
            </GlassCard>
            <GlassCard className="p-4">
              <div className="flex items-start justify-between gap-3 mb-2"><div><h3 className="text-sm font-semibold">Unassigned — Assignment Coverage</h3><p className="text-[11px] text-slate-400">Active ownership queue plus resolved/closed cases</p></div><span className="text-lg font-bold text-amber-300">{unassigned} waiting</span></div>
              <div className="h-52">{total ? <ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={assignmentData} dataKey="value" nameKey="name" cx="50%" cy="48%" innerRadius={48} outerRadius={76} paddingAngle={3} label={({ name, value }) => `${name}: ${value}`}>{assignmentData.map((entry, i) => <Cell key={entry.name} fill={['#34d399', '#fbbf24', '#38bdf8'][i]} />)}</Pie><Tooltip /><Legend /></PieChart></ResponsiveContainer> : <p className="text-xs text-slate-500 pt-8 text-center">No complaints have been raised yet.</p>}</div>
            </GlassCard>
            <GlassCard className="p-4">
              <div className="flex items-start justify-between gap-3 mb-2"><div><h3 className="text-sm font-semibold">P1 Critical — Priority Mix</h3><p className="text-[11px] text-slate-400">Shows how many complaints fall into each priority level</p></div><span className="text-lg font-bold text-red-300">{kpis.critical_tickets || 0} P1</span></div>
              <div className="h-52">{priorityData.length ? <ResponsiveContainer width="100%" height="100%"><BarChart data={priorityData} margin={{ top: 8, right: 8, left: -20, bottom: 4 }}><CartesianGrid strokeDasharray="3 3" stroke="#334155" /><XAxis dataKey="name" tick={{ fill: '#cbd5e1', fontSize: 10 }} /><YAxis allowDecimals={false} tick={{ fill: '#cbd5e1', fontSize: 10 }} /><Tooltip /><Bar dataKey="count" name="Complaints" fill="#f87171" radius={[5,5,0,0]} /></BarChart></ResponsiveContainer> : <p className="text-xs text-slate-500 pt-8 text-center">No priority data available yet.</p>}</div>
            </GlassCard>
            <GlassCard className="p-4">
              <div className="flex items-start justify-between gap-3 mb-2"><div><h3 className="text-sm font-semibold">SLA Compliance — Service Level Agreement</h3><p className="text-[11px] text-slate-400">Time-based service commitments: on track, met, at risk or breached</p></div><span className="text-lg font-bold text-emerald-300">{kpis.sla_compliance_rate ?? 0}%</span></div>
              <div className="h-52">{slaData.length ? <ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={slaData} dataKey="count" nameKey="name" cx="50%" cy="48%" outerRadius={76} label={({ name, value }) => `${name}: ${value}`}>{slaData.map((entry: any, i: number) => <Cell key={entry.name} fill={({ ON_TRACK: '#34d399', MET: '#38bdf8', AT_RISK: '#fbbf24', BREACHED: '#f87171' } as any)[entry.name] || chartColors[i]} />)}</Pie><Tooltip /><Legend /></PieChart></ResponsiveContainer> : <p className="text-xs text-slate-500 pt-8 text-center">No SLA data available yet.</p>}</div>
              <div className="mt-2 rounded-lg bg-cyan-500/5 border border-cyan-500/15 p-3 text-[11px] text-slate-300"><strong className="text-cyan-300">SLA = Service Level Agreement.</strong> It is the agreed time limit for the support team to acknowledge and resolve an incident. Compliance means meeting the promised response and resolution times. “At Risk” means the deadline is approaching; “Breached” means it has passed.</div>
            </GlassCard>
          </div>
        </section>

        {/* Critical & Escalated Incidents Table */}
        <GlassCard>
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-base font-bold text-red-400 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4" />
                Active High-Severity & P1 Incidents
              </h3>
              <p className="text-xs text-slate-400">Immediate attention required to prevent business disruption</p>
            </div>
            <Link to="/support/all-tickets" className="text-xs font-medium text-cyan-400 hover:underline">
              View All Active Incidents &rarr;
            </Link>
          </div>

          {loading ? (
            <div className="py-12 text-center text-sm text-slate-400">Loading incident command metrics...</div>
          ) : criticalTickets.length === 0 ? (
            <div className="py-8 text-center text-xs text-slate-500">No active P1 critical incidents at this moment.</div>
          ) : (
            <div className="overflow-x-auto -mx-5 px-5">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-white/10 text-slate-400">
                    <th className="py-3 font-semibold">Incident #</th>
                    <th className="py-3 font-semibold">Subject</th>
                    <th className="py-3 font-semibold">Category</th>
                    <th className="py-3 font-semibold">Assigned Agent</th>
                    <th className="py-3 font-semibold">Status</th>
                    <th className="py-3 font-semibold">SLA Countdown</th>
                    <th className="py-3 font-semibold text-right">Investigate</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/5">
                  {criticalTickets.slice(0, 6).map((t) => (
                    <tr key={t.id} className="hover:bg-white/5 transition-colors">
                      <td className="py-3 font-mono font-bold text-cyan-400">{t.ticket_number}</td>
                      <td className="py-3 max-w-xs truncate text-slate-200 font-medium">{t.subject}</td>
                      <td className="py-3 text-slate-400">{t.category_name}</td>
                      <td className="py-3 text-slate-300">{t.assigned_agent_name || <span className="text-amber-400 font-mono text-[11px]">UNASSIGNED</span>}</td>
                      <td className="py-3"><StatusBadge status={t.status} /></td>
                      <td className="py-3"><SLABadge slaStatus={t.sla_status} remainingText={formatRemainingTime(t.remaining_minutes, t.sla_status)} /></td>
                      <td className="py-3 text-right">
                        <Link to={`/support/investigate/${t.id}`} className="px-2.5 py-1 rounded-lg bg-indigo-500/20 hover:bg-indigo-500/30 text-indigo-300 font-medium text-[11px]">
                          Triage &rarr;
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </GlassCard>
      </div>
    </AppShellLayout>
  );
};
