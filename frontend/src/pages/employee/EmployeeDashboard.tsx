import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bot, CheckCircle2, Clock, FilePlus2, LifeBuoy, Sparkles, Ticket } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard, MetricCard, PriorityBadge, SLABadge, StatusBadge } from '../../components/ui/GlassComponents';
import { useAuth } from '../../context/AuthContext';
import { apiFetch } from '../../services/api';
import { TicketRecord } from '../../types';
import { formatRemainingTime } from '../../utils/formatters';

export const EmployeeDashboard: React.FC = () => {
  const { user } = useAuth();
  const [tickets, setTickets] = useState<TicketRecord[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiFetch<{ items: TicketRecord[] }>('/api/v1/tickets')
      .then((data) => setTickets(data.items || []))
      .catch((err) => console.error('Failed to load tickets', err))
      .finally(() => setLoading(false));
  }, []);

  const totalCount = tickets.length;
  const openCount = tickets.filter((t) => t.status === 'OPEN').length;
  const inProgressCount = tickets.filter((t) => t.status === 'ASSIGNED' || t.status === 'IN_PROGRESS' || t.status === 'PENDING_USER').length;
  const resolvedCount = tickets.filter((t) => t.status === 'RESOLVED' || t.status === 'CLOSED').length;
  const recentTickets = tickets.slice(0, 5);

  return (
    <AppShellLayout portalScope="employee">
      <div className="space-y-8">
        {/* Welcome Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-xs font-mono uppercase tracking-wider mb-2">
              <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
              Employee Support Portal
            </div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">
              Welcome back, {user?.full_name}
            </h1>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
              Department: <span className="font-semibold text-slate-700 dark:text-slate-200">{user?.department_name || 'General Operations'}</span> • Live Ticket Telemetry
            </p>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/employee/raise-complaint" className="btn-primary py-2.5 px-4">
              <FilePlus2 className="w-4 h-4" />
              Raise Complaint
            </Link>
            <Link to="/employee/knowledge-assistant" className="btn-secondary py-2.5 px-3">
              <Bot className="w-4 h-4 text-cyan-400" />
              Knowledge Assistant
            </Link>
          </div>
        </div>

        {/* Real-time KPI Metric Cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricCard label="Total Tickets" value={totalCount} subtitle="All Lifetime Requests" icon={<Ticket className="w-5 h-5" />} />
          <MetricCard label="Open Queue" value={openCount} subtitle="Pending Initial Triage" accentColor="text-cyan-400" icon={<Clock className="w-5 h-5" />} />
          <MetricCard label="In Progress" value={inProgressCount} subtitle="Active Investigation" accentColor="text-amber-400" icon={<LifeBuoy className="w-5 h-5" />} />
          <MetricCard label="Resolved / Closed" value={resolvedCount} subtitle="Remediated & Verified" accentColor="text-emerald-400" icon={<CheckCircle2 className="w-5 h-5" />} />
        </div>

        {/* Recent Tickets Table */}
        <GlassCard>
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-base font-bold">Recent Complaints & Service Requests</h3>
              <p className="text-xs text-slate-500 dark:text-slate-400">Live synchronization from local SQLite database</p>
            </div>
            <Link to="/employee/my-tickets" className="text-xs font-medium text-blue-400 hover:underline">
              View All Tickets ({totalCount}) &rarr;
            </Link>
          </div>

          {loading ? (
            <div className="py-12 text-center text-sm text-slate-400">Loading live incident records...</div>
          ) : recentTickets.length === 0 ? (
            <div className="py-12 text-center">
              <Ticket className="w-10 h-10 text-slate-500 mx-auto mb-3 opacity-40" />
              <p className="text-sm text-slate-400">You haven't submitted any complaints yet.</p>
              <Link to="/employee/raise-complaint" className="btn-primary mt-4 inline-flex text-xs py-2 px-4">
                Submit Your First Ticket
              </Link>
            </div>
          ) : (
            <div className="overflow-x-auto -mx-5 px-5">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200/60 dark:border-white/10 text-slate-500 dark:text-slate-400">
                    <th className="py-3 font-semibold">Ticket ID</th>
                    <th className="py-3 font-semibold">Subject</th>
                    <th className="py-3 font-semibold">Category</th>
                    <th className="py-3 font-semibold">Priority</th>
                    <th className="py-3 font-semibold">Status</th>
                    <th className="py-3 font-semibold">SLA Target</th>
                    <th className="py-3 font-semibold text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200/40 dark:divide-white/5">
                  {recentTickets.map((t) => (
                    <tr key={t.id} className="hover:bg-slate-100/60 dark:hover:bg-white/5 transition-colors">
                      <td className="py-3 font-mono font-bold text-blue-500 dark:text-cyan-400">{t.ticket_number}</td>
                      <td className="py-3 max-w-xs truncate text-slate-800 dark:text-slate-200 font-medium">{t.subject}</td>
                      <td className="py-3 text-slate-500 dark:text-slate-400">{t.category_name}</td>
                      <td className="py-3"><PriorityBadge priority={t.priority} /></td>
                      <td className="py-3"><StatusBadge status={t.status} /></td>
                      <td className="py-3"><SLABadge slaStatus={t.sla_status} remainingText={formatRemainingTime(t.remaining_minutes, t.sla_status)} /></td>
                      <td className="py-3 text-right">
                        <Link to={`/employee/tickets/${t.id}`} className="px-2.5 py-1 rounded-lg bg-blue-500/10 hover:bg-blue-500/20 text-blue-400 font-medium text-[11px] transition-colors">
                          Details &rarr;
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
