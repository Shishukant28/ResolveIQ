import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Filter, Search } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard, PriorityBadge, SLABadge, StatusBadge } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';
import { TicketRecord } from '../../types';
import { formatRemainingTime } from '../../utils/formatters';

export const AllTicketsPage: React.FC = () => {
  const [tickets, setTickets] = useState<TicketRecord[]>([]);
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState('ALL');
  const [priority, setPriority] = useState('ALL');
  const [category, setCategory] = useState('ALL');
  const [loading, setLoading] = useState(true);

  const fetchTickets = () => {
    setLoading(true);
    const params = new URLSearchParams({ search, status, priority, category });
    apiFetch<{ items: TicketRecord[] }>(`/api/v1/tickets?${params.toString()}`)
      .then((data) => setTickets(data.items || []))
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchTickets();
  }, [status, priority, category]);

  return (
    <AppShellLayout portalScope="support">
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">Enterprise Ticket Repository</h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">Cross-departmental incident queue with live NLP diagnostic metadata.</p>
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
              placeholder="Search by ticket ID, employee, error codes..."
              className="glass-input pl-10 text-xs"
            />
          </div>
          <div className="flex flex-wrap items-center gap-2 w-full md:w-auto">
            <select value={status} onChange={(e) => setStatus(e.target.value)} className="glass-input text-xs bg-slate-900 w-auto">
              <option value="ALL">All Statuses</option>
              <option value="OPEN">Open</option>
              <option value="ASSIGNED">Assigned</option>
              <option value="IN_PROGRESS">In Progress</option>
              <option value="PENDING_USER">Pending User</option>
              <option value="RESOLVED">Resolved</option>
              <option value="CLOSED">Closed</option>
            </select>
            <select value={priority} onChange={(e) => setPriority(e.target.value)} className="glass-input text-xs bg-slate-900 w-auto">
              <option value="ALL">All Priorities</option>
              <option value="P1">P1 - Critical</option>
              <option value="P2">P2 - High</option>
              <option value="P3">P3 - Medium</option>
              <option value="P4">P4 - Low</option>
            </select>
            <select value={category} onChange={(e) => setCategory(e.target.value)} className="glass-input text-xs bg-slate-900 w-auto">
              <option value="ALL">All Categories</option>
              <option value="Network">Network</option>
              <option value="Hardware">Hardware</option>
              <option value="Software">Software</option>
              <option value="Account and Access">Account and Access</option>
              <option value="Email and Collaboration">Email and Collaboration</option>
              <option value="Cybersecurity">Cybersecurity</option>
              <option value="Server and Database">Server and Database</option>
              <option value="Peripherals">Peripherals</option>
            </select>
            <button onClick={fetchTickets} className="btn-secondary text-xs py-2 px-3">
              Filter
            </button>
          </div>
        </GlassCard>

        {/* Incident Table */}
        <GlassCard>
          {loading ? (
            <div className="py-12 text-center text-sm text-slate-400">Loading incident repository...</div>
          ) : (
            <div className="overflow-x-auto -mx-5 px-5">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-white/10 text-slate-400">
                    <th className="py-3 font-semibold">Incident #</th>
                    <th className="py-3 font-semibold">Subject</th>
                    <th className="py-3 font-semibold">Requester</th>
                    <th className="py-3 font-semibold">Category</th>
                    <th className="py-3 font-semibold">Assigned Agent</th>
                    <th className="py-3 font-semibold">Priority</th>
                    <th className="py-3 font-semibold">Status</th>
                    <th className="py-3 font-semibold">SLA Countdown</th>
                    <th className="py-3 font-semibold text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/5">
                  {tickets.map((t) => (
                    <tr key={t.id} className="hover:bg-white/5 transition-colors">
                      <td className="py-3 font-mono font-bold text-cyan-400">{t.ticket_number}</td>
                      <td className="py-3 max-w-xs truncate text-slate-200 font-medium">{t.subject}</td>
                      <td className="py-3 text-slate-400">{t.requester_name}</td>
                      <td className="py-3 text-slate-400">{t.category_name}</td>
                      <td className="py-3 text-slate-300">{t.assigned_agent_name || <span className="text-amber-400 italic">Unassigned</span>}</td>
                      <td className="py-3"><PriorityBadge priority={t.priority} /></td>
                      <td className="py-3"><StatusBadge status={t.status} /></td>
                      <td className="py-3"><SLABadge slaStatus={t.sla_status} remainingText={formatRemainingTime(t.remaining_minutes, t.sla_status)} /></td>
                      <td className="py-3 text-right">
                        <Link to={`/support/investigate/${t.id}`} className="px-2.5 py-1 rounded-lg bg-indigo-500/20 hover:bg-indigo-500/30 text-indigo-300 font-medium text-[11px]">
                          Investigate &rarr;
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
