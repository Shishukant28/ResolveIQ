import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Check, Clock } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard, PriorityBadge, SLABadge, StatusBadge } from '../../components/ui/GlassComponents';
import { useAuth } from '../../context/AuthContext';
import { apiFetch } from '../../services/api';
import { TicketRecord } from '../../types';
import { formatRemainingTime } from '../../utils/formatters';

export const UnassignedQueuePage: React.FC = () => {
  const { user } = useAuth();
  const [tickets, setTickets] = useState<TicketRecord[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchQueue = () => {
    setLoading(true);
    apiFetch<{ items: TicketRecord[] }>('/api/v1/tickets?assigned=unassigned')
      .then((d) => setTickets(d.items || []))
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchQueue();
  }, []);

  const handleClaim = async (ticketId: number) => {
    if (!user) return;
    try {
      await apiFetch(`/api/v1/tickets/${ticketId}`, {
        method: 'PATCH',
        body: JSON.stringify({ assigned_agent_id: user.id, status: 'ASSIGNED' }),
      });
      fetchQueue();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <AppShellLayout portalScope="support">
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">Unassigned Triage Queue</h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">Accept incoming employee complaints into your active investigation queue.</p>
        </div>

        <GlassCard>
          {loading ? (
            <div className="py-12 text-center text-sm text-slate-400">Loading unassigned queue...</div>
          ) : tickets.length === 0 ? (
            <div className="py-12 text-center text-sm text-emerald-400">Queue is clear! Zero unassigned incidents.</div>
          ) : (
            <div className="overflow-x-auto -mx-5 px-5">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-white/10 text-slate-400">
                    <th className="py-3 font-semibold">Incident #</th>
                    <th className="py-3 font-semibold">Subject</th>
                    <th className="py-3 font-semibold">Department</th>
                    <th className="py-3 font-semibold">Category</th>
                    <th className="py-3 font-semibold">Priority</th>
                    <th className="py-3 font-semibold">SLA Countdown</th>
                    <th className="py-3 font-semibold text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/5">
                  {tickets.map((t) => (
                    <tr key={t.id} className="hover:bg-white/5 transition-colors">
                      <td className="py-3 font-mono font-bold text-cyan-400">{t.ticket_number}</td>
                      <td className="py-3 max-w-xs truncate text-slate-200 font-medium">{t.subject}</td>
                      <td className="py-3 text-slate-400">{t.department_name}</td>
                      <td className="py-3 text-slate-400">{t.category_name}</td>
                      <td className="py-3"><PriorityBadge priority={t.priority} /></td>
                      <td className="py-3"><SLABadge slaStatus={t.sla_status} remainingText={formatRemainingTime(t.remaining_minutes, t.sla_status)} /></td>
                      <td className="py-3 text-right flex items-center justify-end gap-2">
                        <button
                          onClick={() => handleClaim(t.id)}
                          className="px-2.5 py-1 rounded-lg bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 font-medium text-[11px] inline-flex items-center gap-1"
                        >
                          <Check className="w-3 h-3" /> Claim Ticket
                        </button>
                        <Link to={`/support/investigate/${t.id}`} className="px-2.5 py-1 rounded-lg bg-indigo-500/20 hover:bg-indigo-500/30 text-indigo-300 font-medium text-[11px]">
                          View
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
