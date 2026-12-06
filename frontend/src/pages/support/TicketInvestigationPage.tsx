import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  AlertTriangle, ArrowLeft, Bot, CheckCircle2, ChevronRight, Clock, Copy, FileText,
  GitMerge, MessageSquare, Send, ShieldAlert, Sliders, Sparkles, UserCheck
} from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard, PriorityBadge, SLABadge, StatusBadge } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';
import { TicketRecord } from '../../types';
import { formatRemainingTime } from '../../utils/formatters';

export const TicketInvestigationPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [ticket, setTicket] = useState<TicketRecord | null>(null);
  const [loading, setLoading] = useState(true);

  // Agent action controls
  const [status, setStatus] = useState('');
  const [priority, setPriority] = useState('');
  const [priorityReason, setPriorityReason] = useState('');
  const [assignedAgentId, setAssignedAgentId] = useState<number | string>('');
  const [resolutionNotes, setResolutionNotes] = useState('');
  const [isEscalated, setIsEscalated] = useState(false);

  // Comment input
  const [commentBody, setCommentBody] = useState('');
  const [isInternal, setIsInternal] = useState(false);

  // Metadata
  const [metaOptions, setMetaOptions] = useState<any>(null);

  const fetchDetail = () => {
    Promise.all([
      apiFetch<TicketRecord>(`/api/v1/tickets/${id}`),
      apiFetch('/api/v1/meta/options'),
    ])
      .then(([t, opts]) => {
        setTicket(t);
        setStatus(t.status);
        setPriority(t.priority);
        setAssignedAgentId(t.assigned_agent_id || '');
        setResolutionNotes(t.resolution_notes || '');
        setIsEscalated(Boolean(t.is_escalated));
        setMetaOptions(opts);
      })
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchDetail();
  }, [id]);

  const handleUpdateTicket = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const payload: any = {
        status,
        priority,
        priority_reason: priorityReason || undefined,
        assigned_agent_id: assignedAgentId ? Number(assignedAgentId) : null,
        resolution_notes: resolutionNotes || undefined,
        is_escalated: isEscalated,
      };
      await apiFetch(`/api/v1/tickets/${id}`, {
        method: 'PATCH',
        body: JSON.stringify(payload),
      });
      fetchDetail();
    } catch (err) {
      console.error(err);
    }
  };

  const handlePostComment = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!commentBody.trim()) return;
    try {
      await apiFetch(`/api/v1/tickets/${id}/comments`, {
        method: 'POST',
        body: JSON.stringify({ body: commentBody, is_internal: isInternal }),
      });
      setCommentBody('');
      fetchDetail();
    } catch (err) {
      console.error(err);
    }
  };

  const handleDuplicateAction = async (matchId: number, action: string) => {
    try {
      await apiFetch(`/api/v1/tickets/${id}/duplicates`, {
        method: 'POST',
        body: JSON.stringify({ match_id: matchId, action }),
      });
      fetchDetail();
    } catch (err) {
      console.error(err);
    }
  };

  if (loading || !ticket) {
    return (
      <AppShellLayout portalScope="support">
        <div className="py-20 text-center text-sm text-slate-400">Loading incident investigation telemetry...</div>
      </AppShellLayout>
    );
  }

  return (
    <AppShellLayout portalScope="support">
      <div className="space-y-6">
        <div>
          <Link to="/support/all-tickets" className="inline-flex items-center gap-1.5 text-xs font-mono text-slate-400 hover:text-cyan-400 mb-2">
            <ArrowLeft className="w-3.5 h-3.5" /> Back to Queue
          </Link>
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <div className="flex items-center gap-3">
                <span className="text-xl font-bold font-mono text-cyan-400">{ticket.ticket_number}</span>
                <StatusBadge status={ticket.status} />
                <PriorityBadge priority={ticket.priority} />
                {ticket.is_escalated === 1 && (
                  <span className="px-2 py-0.5 rounded-full text-xs font-mono font-bold bg-purple-500/20 text-purple-300 border border-purple-500/40">
                    ESCALATED TIER-3
                  </span>
                )}
              </div>
              <h1 className="text-xl sm:text-2xl font-bold tracking-tight mt-1">{ticket.subject}</h1>
            </div>
            <SLABadge slaStatus={ticket.sla_status} remainingText={formatRemainingTime(ticket.remaining_minutes, ticket.sla_status)} />
          </div>
        </div>

        <div className="grid lg:grid-cols-3 gap-6">
          {/* Main 2-Column: Complaint, AI Analysis & Discussion */}
          <div className="lg:col-span-2 space-y-6">
            {/* Original Complaint */}
            <GlassCard className="space-y-4">
              <div>
                <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Employee Complaint:</span>
                <p className="text-xs sm:text-sm text-slate-200 mt-1 whitespace-pre-wrap leading-relaxed">{ticket.description}</p>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-3 gap-4 pt-3 border-t border-white/10 text-xs">
                <div>
                  <span className="text-slate-500">Requester:</span>
                  <p className="font-semibold text-slate-300 mt-0.5">{ticket.requester_name} ({ticket.department_name})</p>
                </div>
                <div>
                  <span className="text-slate-500">Device / Location:</span>
                  <p className="font-semibold text-slate-300 mt-0.5">{ticket.affected_device} • {ticket.location}</p>
                </div>
                <div>
                  <span className="text-slate-500">Impact & Urgency:</span>
                  <p className="font-semibold text-slate-300 mt-0.5">{ticket.impact} • {ticket.urgency}</p>
                </div>
              </div>
            </GlassCard>

            {/* AI NLP Predictions & Diagnostics */}
            <GlassCard className="border-cyan-500/40 space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-white/10">
                <div className="flex items-center gap-2">
                  <Bot className="w-5 h-5 text-cyan-400" />
                  <span className="font-bold text-sm">Local NLP Diagnostics & Triage</span>
                </div>
                <span className="text-xs font-mono text-cyan-300">
                  Confidence: {Math.round((ticket.ai_confidence || 0.94) * 100)}%
                </span>
              </div>

              <div className="grid sm:grid-cols-3 gap-4 text-xs">
                <div>
                  <span className="text-slate-400">Classified Category:</span>
                  <p className="font-bold text-white mt-0.5">{ticket.ai_category} &rarr; {ticket.ai_subcategory}</p>
                </div>
                <div>
                  <span className="text-slate-400">Sentiment Score:</span>
                  <p className="font-semibold text-slate-200 mt-0.5">
                    {ticket.ai_sentiment} ({Math.round((ticket.ai_sentiment_score || 0.5) * 100)}%)
                  </p>
                </div>
                <div>
                  <span className="text-slate-400">ML Priority:</span>
                  <p className="font-mono font-bold text-cyan-300 mt-0.5">{ticket.ai_priority}</p>
                </div>
              </div>

              {/* Extractive Summary */}
              {ticket.ai_summary && (
                <div className="pt-2 border-t border-white/10 text-xs">
                  <span className="text-slate-400 block font-semibold mb-1">Extractive Diagnostic Summary:</span>
                  <p className="text-slate-300 italic bg-white/5 p-2.5 rounded-lg border border-white/10">{ticket.ai_summary}</p>
                </div>
              )}

              {/* Technical NER entities */}
              {ticket.ai_entities && Object.keys(ticket.ai_entities).some((k) => (ticket.ai_entities as any)[k]?.length > 0) && (
                <div className="pt-2 border-t border-white/10">
                  <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block mb-2">
                    Extracted Technical Diagnostics:
                  </span>
                  <div className="flex flex-wrap gap-1.5">
                    {Object.entries(ticket.ai_entities).flatMap(([cat, items]: [string, any]) =>
                      (items || []).map((val: string) => (
                        <span key={val} className="px-2 py-0.5 rounded-md bg-white/5 border border-white/10 text-[11px] font-mono text-slate-300">
                          {cat}: <strong className="text-cyan-300">{val}</strong>
                        </span>
                      ))
                    )}
                  </div>
                </div>
              )}
            </GlassCard>

            {/* Duplicate Ticket Detections */}
            {(ticket.duplicates || []).length > 0 && (
              <GlassCard className="border-amber-500/40 space-y-3">
                <div className="flex items-center gap-2 text-amber-400 font-bold text-sm">
                  <GitMerge className="w-4 h-4" />
                  <span>Potentially Similar Open Complaints (TF-IDF Cosine Similarity)</span>
                </div>
                <div className="space-y-2">
                  {ticket.duplicates?.map((dup) => (
                    <div key={dup.match_id || dup.matched_ticket_id} className="p-3 rounded-xl bg-white/5 border border-white/10 flex items-center justify-between gap-4 text-xs">
                      <div>
                        <div className="flex items-center gap-2">
                          <span className="font-mono font-bold text-cyan-400">{dup.ticket_number}</span>
                          <span className="font-semibold text-slate-200">{dup.subject}</span>
                          <PriorityBadge priority={dup.priority} />
                        </div>
                        <p className="text-[11px] text-slate-400 mt-1">
                          Similarity Match: <strong className="text-amber-400">{Math.round(dup.similarity_score * 100)}%</strong> • Agent: {dup.assigned_agent} • Status: {dup.ticket_status}
                        </p>
                      </div>
                      <div className="flex items-center gap-2">
                        <button
                          type="button"
                          onClick={() => handleDuplicateAction(dup.match_id!, 'LINKED')}
                          className="px-2 py-1 rounded-md bg-blue-500/20 text-blue-300 font-medium text-[11px] hover:bg-blue-500/30"
                        >
                          Link
                        </button>
                        <button
                          type="button"
                          onClick={() => handleDuplicateAction(dup.match_id!, 'MERGED')}
                          className="px-2 py-1 rounded-md bg-purple-500/20 text-purple-300 font-medium text-[11px] hover:bg-purple-500/30"
                        >
                          Merge
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </GlassCard>
            )}

            {/* Communication & Investigation Notes */}
            <GlassCard className="space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-white/10">
                <div className="flex items-center gap-2">
                  <MessageSquare className="w-4 h-4 text-indigo-400" />
                  <h3 className="text-sm font-bold">Investigation History & Remarks</h3>
                </div>
                <span className="text-[11px] text-slate-400">Internal notes are shielded from employees</span>
              </div>

              <div className="space-y-3 max-h-96 overflow-y-auto pr-2">
                {(ticket.comments || []).map((c) => (
                  <div
                    key={c.id}
                    className={`p-3.5 rounded-xl border text-xs space-y-1 ${
                      c.is_internal
                        ? 'bg-amber-500/5 border-amber-500/30'
                        : 'bg-white/5 border-white/10'
                    }`}
                  >
                    <div className="flex items-center justify-between text-[11px]">
                      <span className="font-semibold text-slate-300">
                        {c.author_name} ({c.author_role})
                        {c.is_internal === 1 && (
                          <span className="ml-2 font-mono uppercase text-[10px] px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300 border border-amber-500/30">
                            INTERNAL NOTE
                          </span>
                        )}
                      </span>
                      <span className="text-slate-500 font-mono">{c.created_at}</span>
                    </div>
                    <p className="text-slate-200 whitespace-pre-wrap">{c.body}</p>
                  </div>
                ))}
              </div>

              {/* Add Note / Reply */}
              <form onSubmit={handlePostComment} className="pt-3 border-t border-white/10 space-y-3">
                <textarea
                  rows={3}
                  required
                  value={commentBody}
                  onChange={(e) => setCommentBody(e.target.value)}
                  placeholder="Record investigation findings or reply to the employee..."
                  className="glass-input text-xs"
                />
                <div className="flex items-center justify-between">
                  <label className="flex items-center gap-2 text-xs text-slate-300 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={isInternal}
                      onChange={(e) => setIsInternal(e.target.checked)}
                      className="rounded border-slate-700 bg-slate-900 text-blue-500 focus:ring-0"
                    />
                    <span>Mark as Internal Support Note (Hidden from employee)</span>
                  </label>
                  <button type="submit" className="btn-primary text-xs py-2 px-4">
                    <Send className="w-3.5 h-3.5" /> Post Remark
                  </button>
                </div>
              </form>
            </GlassCard>
          </div>

          {/* Right Sidebar: Agent Action Controls & SLA */}
          <div className="space-y-6">
            <GlassCard className="p-5 space-y-4">
              <h3 className="text-sm font-bold flex items-center gap-2 pb-3 border-b border-white/10">
                <Sliders className="w-4 h-4 text-indigo-400" />
                <span>Incident Controls & Assignment</span>
              </h3>

              <form onSubmit={handleUpdateTicket} className="space-y-4 text-xs">
                <div>
                  <label className="block text-slate-400 mb-1">Status Workflow:</label>
                  <select
                    value={status}
                    onChange={(e) => setStatus(e.target.value)}
                    className="glass-input text-xs bg-slate-900"
                  >
                    <option value="OPEN">OPEN</option>
                    <option value="ASSIGNED">ASSIGNED</option>
                    <option value="IN_PROGRESS">IN_PROGRESS</option>
                    <option value="PENDING_USER">PENDING_USER</option>
                    <option value="RESOLVED">RESOLVED</option>
                    <option value="CLOSED">CLOSED</option>
                  </select>
                </div>

                <div>
                  <label className="block text-slate-400 mb-1">Assigned Support Agent:</label>
                  <select
                    value={assignedAgentId}
                    onChange={(e) => setAssignedAgentId(e.target.value)}
                    className="glass-input text-xs bg-slate-900"
                  >
                    <option value="">Unassigned</option>
                    {metaOptions?.agents?.map((ag: any) => (
                      <option key={ag.id} value={ag.id}>
                        {ag.full_name} ({ag.role_name})
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-slate-400 mb-1">Override Priority (P1-P4):</label>
                  <select
                    value={priority}
                    onChange={(e) => setPriority(e.target.value)}
                    className="glass-input text-xs bg-slate-900"
                  >
                    <option value="P1">P1 - Critical (15m / 4h)</option>
                    <option value="P2">P2 - High (1h / 8h)</option>
                    <option value="P3">P3 - Medium (4h / 24h)</option>
                    <option value="P4">P4 - Low (8h / 72h)</option>
                  </select>
                </div>

                {priority !== ticket.priority && (
                  <div>
                    <label className="block text-amber-400 font-semibold mb-1">Mandatory Priority Reason *:</label>
                    <input
                      type="text"
                      required
                      value={priorityReason}
                      onChange={(e) => setPriorityReason(e.target.value)}
                      placeholder="e.g. Workaround applied; downgraded to P3"
                      className="glass-input text-xs"
                    />
                  </div>
                )}

                <div>
                  <label className="block text-slate-400 mb-1">Resolution Summary Notes:</label>
                  <textarea
                    rows={3}
                    value={resolutionNotes}
                    onChange={(e) => setResolutionNotes(e.target.value)}
                    placeholder="Document root cause and remediation applied..."
                    className="glass-input text-xs"
                  />
                </div>

                <div className="pt-2">
                  <label className="flex items-center gap-2 text-xs text-purple-300 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={isEscalated}
                      onChange={(e) => setIsEscalated(e.target.checked)}
                      className="rounded border-slate-700 bg-slate-900 text-purple-500 focus:ring-0"
                    />
                    <span>Escalate to Tier-3 Technical Lead</span>
                  </label>
                </div>

                <button type="submit" className="btn-primary w-full py-2.5 text-xs">
                  Apply & Save Updates
                </button>
              </form>
            </GlassCard>

            {/* SLA Timer Card */}
            <GlassCard className="p-5 space-y-3">
              <h3 className="text-sm font-bold flex items-center gap-2 pb-2 border-b border-white/10">
                <Clock className="w-4 h-4 text-cyan-400" />
                <span>Backend SLA Deadlines</span>
              </h3>
              <div className="text-xs space-y-2">
                <div>
                  <span className="text-slate-500 block">Response Deadline:</span>
                  <p className="font-mono text-slate-200">{ticket.response_due_at}</p>
                </div>
                <div>
                  <span className="text-slate-500 block">Resolution Deadline:</span>
                  <p className="font-mono text-slate-200">{ticket.resolution_due_at}</p>
                </div>
                <div className="pt-2">
                  <SLABadge slaStatus={ticket.sla_status} remainingText={formatRemainingTime(ticket.remaining_minutes, ticket.sla_status)} />
                </div>
              </div>
            </GlassCard>
          </div>
        </div>
      </div>
    </AppShellLayout>
  );
};
