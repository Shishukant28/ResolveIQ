import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, Clock, MessageSquare, Send, ShieldCheck, Star, User } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard, PriorityBadge, SLABadge, StatusBadge } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';
import { TicketRecord } from '../../types';
import { formatRemainingTime } from '../../utils/formatters';

export const TicketDetailsPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [ticket, setTicket] = useState<TicketRecord | null>(null);
  const [commentText, setCommentText] = useState('');
  const [rating, setRating] = useState(5);
  const [feedbackComment, setFeedbackComment] = useState('');
  const [loading, setLoading] = useState(true);

  const fetchDetail = () => {
    apiFetch<TicketRecord>(`/api/v1/tickets/${id}`)
      .then((t) => setTicket(t))
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchDetail();
  }, [id]);

  const handlePostComment = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!commentText.trim()) return;
    try {
      await apiFetch(`/api/v1/tickets/${id}/comments`, {
        method: 'POST',
        body: JSON.stringify({ body: commentText, is_internal: false }),
      });
      setCommentText('');
      fetchDetail();
    } catch (err) {
      console.error(err);
    }
  };

  const handleSendFeedback = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch(`/api/v1/tickets/${id}/feedback`, {
        method: 'POST',
        body: JSON.stringify({ rating, comment: feedbackComment }),
      });
      fetchDetail();
    } catch (err) {
      console.error(err);
    }
  };

  if (loading) {
    return (
      <AppShellLayout portalScope="employee">
        <div className="py-20 text-center text-sm text-slate-400">Loading ticket #{id}...</div>
      </AppShellLayout>
    );
  }

  if (!ticket) {
    return (
      <AppShellLayout portalScope="employee">
        <div className="py-20 text-center text-sm text-red-400">Ticket not found or unauthorized.</div>
      </AppShellLayout>
    );
  }

  return (
    <AppShellLayout portalScope="employee">
      <div className="max-w-5xl mx-auto space-y-6">
        <div>
          <Link to="/employee/my-tickets" className="inline-flex items-center gap-1.5 text-xs font-mono text-slate-400 hover:text-cyan-400 mb-3">
            <ArrowLeft className="w-3.5 h-3.5" /> Back to My Tickets
          </Link>
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <div className="flex items-center gap-3">
                <span className="text-xl font-bold font-mono text-cyan-400">{ticket.ticket_number}</span>
                <StatusBadge status={ticket.status} />
                <PriorityBadge priority={ticket.priority} />
              </div>
              <h1 className="text-xl sm:text-2xl font-bold tracking-tight mt-1">{ticket.subject}</h1>
            </div>
            <SLABadge slaStatus={ticket.sla_status} remainingText={formatRemainingTime(ticket.remaining_minutes, ticket.sla_status)} />
          </div>
        </div>

        {/* Complaint Overview Card */}
        <GlassCard className="space-y-4">
          <div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Problem Description:</span>
            <p className="text-sm text-slate-200 mt-1 whitespace-pre-wrap leading-relaxed">{ticket.description}</p>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 pt-4 border-t border-white/10 text-xs">
            <div>
              <span className="text-slate-500">Category:</span>
              <p className="font-semibold text-slate-200 mt-0.5">{ticket.category_name} &rarr; {ticket.subcategory}</p>
            </div>
            <div>
              <span className="text-slate-500">Device:</span>
              <p className="font-semibold text-slate-200 mt-0.5">{ticket.affected_device}</p>
            </div>
            <div>
              <span className="text-slate-500">Assigned Agent:</span>
              <p className="font-semibold text-cyan-300 mt-0.5">{ticket.assigned_agent_name || 'Pending Support Assignment'}</p>
            </div>
            <div>
              <span className="text-slate-500">Created:</span>
              <p className="font-mono text-slate-300 mt-0.5">{ticket.created_at}</p>
            </div>
          </div>
        </GlassCard>

        {/* Resolution Notes Banner */}
        {ticket.resolution_notes && (
          <GlassCard className="border-emerald-500/40 bg-emerald-500/5 p-5">
            <div className="flex items-center gap-2 mb-2">
              <ShieldCheck className="w-5 h-5 text-emerald-400" />
              <h3 className="text-sm font-bold text-emerald-400">Support Team Resolution Notes</h3>
            </div>
            <p className="text-xs text-slate-200 leading-relaxed">{ticket.resolution_notes}</p>
          </GlassCard>
        )}

        {/* 5-Star Feedback Form when Resolved */}
        {ticket.status === 'RESOLVED' && !ticket.feedback_rating && (
          <GlassCard className="border-cyan-500/40 p-5">
            <h3 className="text-sm font-bold mb-1">How was your resolution experience?</h3>
            <p className="text-xs text-slate-400 mb-4">Please rate the assistance provided before closing this ticket.</p>
            <form onSubmit={handleSendFeedback} className="space-y-3">
              <div className="flex items-center gap-2">
                {[1, 2, 3, 4, 5].map((s) => (
                  <button
                    key={s}
                    type="button"
                    onClick={() => setRating(s)}
                    className="p-1.5"
                  >
                    <Star className={`w-6 h-6 ${s <= rating ? 'text-amber-400 fill-amber-400' : 'text-slate-600'}`} />
                  </button>
                ))}
                <span className="text-xs font-mono ml-2 text-slate-300">{rating} of 5 Stars</span>
              </div>
              <input
                type="text"
                value={feedbackComment}
                onChange={(e) => setFeedbackComment(e.target.value)}
                placeholder="Optional resolution remarks..."
                className="glass-input text-xs"
              />
              <button type="submit" className="btn-primary text-xs py-2 px-4">
                Submit Feedback & Close Ticket
              </button>
            </form>
          </GlassCard>
        )}

        {/* Communication Thread */}
        <GlassCard className="space-y-4">
          <div className="flex items-center gap-2 pb-3 border-b border-white/10">
            <MessageSquare className="w-4 h-4 text-cyan-400" />
            <h3 className="text-sm font-bold">Communication & Activity</h3>
          </div>

          <div className="space-y-3 max-h-96 overflow-y-auto pr-2">
            {(ticket.comments || []).length === 0 ? (
              <p className="text-xs text-slate-500 italic py-4">No public replies yet.</p>
            ) : (
              ticket.comments?.map((c) => (
                <div key={c.id} className="p-3.5 rounded-xl bg-white/5 border border-white/10 space-y-1">
                  <div className="flex items-center justify-between text-[11px]">
                    <span className="font-semibold text-slate-300">{c.author_name} ({c.author_role})</span>
                    <span className="text-slate-500 font-mono">{c.created_at}</span>
                  </div>
                  <p className="text-xs text-slate-200 whitespace-pre-wrap">{c.body}</p>
                </div>
              ))
            )}
          </div>

          {/* Add Reply */}
          {ticket.status !== 'CLOSED' && (
            <form onSubmit={handlePostComment} className="flex gap-2 pt-3 border-t border-white/10">
              <input
                type="text"
                required
                value={commentText}
                onChange={(e) => setCommentText(e.target.value)}
                placeholder="Reply to the technical support team..."
                className="glass-input text-xs flex-1"
              />
              <button type="submit" className="btn-primary text-xs py-2 px-4">
                <Send className="w-3.5 h-3.5" />
                Reply
              </button>
            </form>
          )}
        </GlassCard>
      </div>
    </AppShellLayout>
  );
};
