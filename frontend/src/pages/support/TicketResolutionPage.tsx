import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, CheckCircle2, ShieldCheck } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';
import { TicketRecord } from '../../types';

export const TicketResolutionPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [ticket, setTicket] = useState<TicketRecord | null>(null);
  const [notes, setNotes] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiFetch<TicketRecord>(`/api/v1/tickets/${id}`)
      .then((t) => {
        setTicket(t);
        setNotes(t.resolution_notes || '');
      })
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  }, [id]);

  const handleResolve = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch(`/api/v1/tickets/${id}`, {
        method: 'PATCH',
        body: JSON.stringify({ status: 'RESOLVED', resolution_notes: notes }),
      });
      navigate(`/support/investigate/${id}`);
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <AppShellLayout portalScope="support">
      <div className="max-w-2xl mx-auto space-y-6">
        <Link to={`/support/investigate/${id}`} className="inline-flex items-center gap-1.5 text-xs font-mono text-slate-400 hover:text-cyan-400">
          <ArrowLeft className="w-3.5 h-3.5" /> Back to Investigation
        </Link>

        <div>
          <h1 className="text-2xl font-bold tracking-tight">Resolve Incident #{ticket?.ticket_number}</h1>
          <p className="text-xs text-slate-400 mt-1">Provide formal remediation details for employee verification and SLA closure.</p>
        </div>

        <GlassCard className="p-6 space-y-4">
          <form onSubmit={handleResolve} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">Remediation & Resolution Notes *</label>
              <textarea
                rows={5}
                required
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Explain the technical solution applied, verified tests, and any instructions for the employee..."
                className="glass-input text-xs"
              />
            </div>
            <button type="submit" className="btn-primary w-full py-2.5 text-xs bg-gradient-to-r from-emerald-600 to-cyan-600">
              <CheckCircle2 className="w-4 h-4" /> Mark as RESOLVED
            </button>
          </form>
        </GlassCard>
      </div>
    </AppShellLayout>
  );
};
