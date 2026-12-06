import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Filter, Search, Ticket } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard, PriorityBadge, SLABadge, StatusBadge } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';
import { TicketRecord } from '../../types';
import { formatRemainingTime } from '../../utils/formatters';

export const MyTicketsPage: React.FC = () => {
  const [tickets, setTickets] = useState<TicketRecord[]>([]);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [priorityFilter, setPriorityFilter] = useState('ALL');
  const [loading, setLoading] = useState(true);

  const fetchTickets = () => {
    setLoading(true);
    const params = new URLSearchParams({
      search,
      status: statusFilter,
      priority: priorityFilter,
    });
    apiFetch<{ items: TicketRecord[] }>(`/api/v1/tickets?${params.toString()}`)
      .then((data) => setTickets(data.items || []))
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchTickets();
  }, [statusFilter, priorityFilter]);

  return (
    <AppShellLayout portalScope="employee">
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">My Complaint History</h1>
            <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 mt-1">
              Track resolution progress, agent updates, and SLA countdowns on your submitted requests.
            </p>
          </div>
          <Link to="/employee/raise-complaint" className="btn-primary py-2.5 px-4 text-xs">
            + Raise New Complaint
          </Link>
        </div>

        {/* Filter Toolbar */}
        <GlassCard className="p-4 flex flex-col md:flex-row items-center gap-3">
          <div className="relative flex-1 w-full">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && fetchTickets()}
              placeholder="Search by ticket number, keywords, or error codes..."
              className="glass-input pl-10 text-xs"
            />
          </div>
          <div className="flex items-center gap-2 w-full md:w-auto">
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="glass-input text-xs bg-slate-900"
            >
              <option value="ALL">All Statuses</option>
              <option value="OPEN">Open</option>
              <option value="ASSIGNED">Assigned</option>
              <option value="IN_PROGRESS">In Progress</option>
              <option value="RESOLVED">Resolved</option>
              <option value="CLOSED">Closed</option>
            </select>
            <select
              value={priorityFilter}
              onChange={(e) => setPriorityFilter(e.target.value)}
              className="glass-input text-xs bg-slate-900"
            >
              <option value="ALL">All Priorities</option>
              <option value="P1">P1 - Critical</option>
              <option value="P2">P2 - High</option>
              <option value="P3">P3 - Medium</option>
              <option value="P4">P4 - Low</option>
            </select>
            <button onClick={fetchTickets} className="btn-secondary text-xs py-2 px-3">
              Filter
            </button>
          </div>
        </GlassCard>

        {/* Tickets Listing */}
        <GlassCard>
          {loading ? (
            <div className="py-12 text-center text-sm text-slate-400">Loading tickets...</div>
          ) : tickets.length === 0 ? (
            <div className="py-12 text-center text-sm text-slate-400">No tickets matching selected filters.</div>
          ) : (
            <div className="overflow-x-auto -mx-5 px-5">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200/60 dark:border-white/10 text-slate-500 dark:text-slate-400">
                    <th className="py-3 font-semibold">Ticket #</th>
                    <th className="py-3 font-semibold">Subject</th>
                    <th className="py-3 font-semibold">Category</th>
                    <th className="py-3 font-semibold">Assigned Agent</th>
                    <th className="py-3 font-semibold">Priority</th>
                    <th className="py-3 font-semibold">Status</th>
                    <th className="py-3 font-semibold">SLA Status</th>
                    <th className="py-3 font-semibold text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200/40 dark:divide-white/5">
                  {tickets.map((t) => (
                    <tr key={t.id} className="hover:bg-slate-100/60 dark:hover:bg-white/5 transition-colors">
                      <td className="py-3 font-mono font-bold text-blue-500 dark:text-cyan-400">{t.ticket_number}</td>
                      <td className="py-3 max-w-xs truncate text-slate-800 dark:text-slate-200 font-medium">{t.subject}</td>
                      <td className="py-3 text-slate-500 dark:text-slate-400">{t.category_name}</td>
                      <td className="py-3 text-slate-600 dark:text-slate-300">{t.assigned_agent_name || <span className="text-slate-500 italic">Unassigned</span>}</td>
                      <td className="py-3"><PriorityBadge priority={t.priority} /></td>
                      <td className="py-3"><StatusBadge status={t.status} /></td>
                      <td className="py-3"><SLABadge slaStatus={t.sla_status} remainingText={formatRemainingTime(t.remaining_minutes, t.sla_status)} /></td>
                      <td className="py-3 text-right">
                        <Link to={`/employee/tickets/${t.id}`} className="px-2.5 py-1 rounded-lg bg-blue-500/10 hover:bg-blue-500/20 text-blue-400 font-medium text-[11px]">
                          View &rarr;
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
