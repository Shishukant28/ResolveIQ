import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertCircle, Bot, CheckCircle2, ChevronRight, Cpu, Loader2, Sparkles, Tag, Zap } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard, PriorityBadge } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';

export const RaiseComplaintPage: React.FC = () => {
  const navigate = useNavigate();
  const [subject, setSubject] = useState('');
  const [description, setDescription] = useState('');
  const [device, setDevice] = useState('Dell Latitude 7440');
  const [location, setLocation] = useState('HQ - Tower A, Floor 4');
  const [impact, setImpact] = useState('Individual');
  const [urgency, setUrgency] = useState('Medium');

  // AI Live Preview state
  const [analyzing, setAnalyzing] = useState(false);
  const [aiAnalysis, setAiAnalysis] = useState<any>(null);
  const [categoryOverride, setCategoryOverride] = useState('');
  const [priorityOverride, setPriorityOverride] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleRunAiTriage = async () => {
    if (description.length < 10) return;
    setAnalyzing(true);
    setError(null);
    try {
      const res = await apiFetch('/api/v1/tickets/analyze-preview', {
        method: 'POST',
        body: JSON.stringify({ subject, description, impact, urgency }),
      });
      setAiAnalysis(res);
      setCategoryOverride(res.classification.predicted_category);
      setPriorityOverride(res.priority.recommended_priority);
    } catch (err: any) {
      console.error(err);
    } finally {
      setAnalyzing(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (description.length < 10) {
      setError('Please provide a detailed description (at least 10 characters).');
      return;
    }
    setSubmitting(true);
    setError(null);
    try {
      const payload = {
        subject,
        description,
        affected_device: device,
        location,
        impact,
        urgency,
        category_name: categoryOverride || undefined,
        priority_override: priorityOverride || undefined,
      };
      const created = await apiFetch('/api/v1/tickets', {
        method: 'POST',
        body: JSON.stringify(payload),
      });
      navigate(`/employee/tickets/${created.id}`);
    } catch (err: any) {
      setError(err.message || 'Failed to submit complaint.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AppShellLayout portalScope="employee">
      <div className="max-w-4xl mx-auto space-y-6">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-cyan-400 text-xs font-mono uppercase tracking-wider mb-2">
            <Cpu className="w-3.5 h-3.5" />
            Automated NLP Triage Module
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">Raise an IT Complaint</h1>
          <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 mt-1">
            Describe your technical issue in plain language. Our local ML models will automatically classify the category, recommend ITIL priority, and match troubleshooting runbooks.
          </p>
        </div>

        {error && (
          <div className="p-3.5 rounded-xl bg-red-500/10 border border-red-500/30 text-red-400 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <GlassCard className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
                Issue Subject / Brief Headline *
              </label>
              <input
                type="text"
                required
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
                placeholder="e.g. Cisco AnyConnect VPN fails with Error 412 after Windows 11 update"
                className="glass-input"
              />
            </div>

            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                  Detailed Problem Description (Natural Language) *
                </label>
                <button
                  type="button"
                  onClick={handleRunAiTriage}
                  disabled={analyzing || description.length < 10}
                  className="inline-flex items-center gap-1.5 text-xs text-cyan-400 hover:text-cyan-300 font-mono disabled:opacity-40"
                >
                  <Sparkles className="w-3.5 h-3.5" />
                  {analyzing ? 'Analyzing...' : 'Preview Local AI Triage'}
                </button>
              </div>
              <textarea
                required
                rows={4}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                onBlur={handleRunAiTriage}
                placeholder="Include error codes, symptoms, and when the issue started. E.g., Unable to establish VPN tunnel on indore gateway (10.24.0.1). Throws Error 412: Remote peer is no longer responding."
                className="glass-input"
              />
              <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-1">
                Tip: Technical error codes (0x80070005, Error 412, BSOD) are automatically extracted for faster routing.
              </p>
            </div>

            <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 pt-2">
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">Affected Device</label>
                <input
                  type="text"
                  value={device}
                  onChange={(e) => setDevice(e.target.value)}
                  className="glass-input text-xs"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">Physical Location</label>
                <input
                  type="text"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  className="glass-input text-xs"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">Scope of Impact</label>
                <select
                  value={impact}
                  onChange={(e) => setImpact(e.target.value)}
                  className="glass-input text-xs bg-slate-900"
                >
                  <option value="Individual">Individual (Only me)</option>
                  <option value="Department">Department / Team</option>
                  <option value="Organization-Wide">Organization-Wide Outage</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">Urgency Level</label>
                <select
                  value={urgency}
                  onChange={(e) => setUrgency(e.target.value)}
                  className="glass-input text-xs bg-slate-900"
                >
                  <option value="Low">Low</option>
                  <option value="Medium">Medium</option>
                  <option value="High">High</option>
                  <option value="Critical">Critical</option>
                </select>
              </div>
            </div>
          </GlassCard>

          {/* Real-time AI Triage Card */}
          {aiAnalysis && (
            <GlassCard className="border-cyan-500/40 space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-white/10">
                <div className="flex items-center gap-2">
                  <Bot className="w-5 h-5 text-cyan-400" />
                  <span className="font-bold text-sm">Real-Time NLP Prediction Summary</span>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-cyan-500/20 text-cyan-300">
                    Model: {aiAnalysis.classification.model_name}
                  </span>
                </div>
                <span className="text-xs font-mono text-emerald-400">
                  {Math.round(aiAnalysis.classification.confidence * 100)}% Confidence
                </span>
              </div>

              <div className="grid sm:grid-cols-2 gap-4 text-xs">
                <div>
                  <span className="text-slate-400">Predicted Category / Subcategory:</span>
                  <p className="text-sm font-semibold text-white mt-0.5">
                    {aiAnalysis.classification.predicted_category} &rarr; {aiAnalysis.classification.predicted_subcategory}
                  </p>
                </div>
                <div>
                  <span className="text-slate-400">Recommended Priority (ML + ITIL Rules):</span>
                  <div className="flex items-center gap-2 mt-0.5">
                    <PriorityBadge priority={aiAnalysis.priority.recommended_priority} />
                    <span className="text-[11px] text-slate-400 truncate">{aiAnalysis.priority.justification}</span>
                  </div>
                </div>
              </div>

              {/* Extracted Entities */}
              {Object.keys(aiAnalysis.entities || {}).some((k) => (aiAnalysis.entities[k] || []).length > 0) && (
                <div className="pt-2 border-t border-white/10">
                  <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block mb-2">
                    Extracted Technical Diagnostics:
                  </span>
                  <div className="flex flex-wrap gap-1.5">
                    {Object.entries(aiAnalysis.entities).flatMap(([cat, items]: [string, any]) =>
                      (items || []).map((val: string) => (
                        <span key={val} className="px-2 py-0.5 rounded-md bg-white/5 border border-white/10 text-[11px] font-mono text-slate-300">
                          {cat}: <strong className="text-cyan-300">{val}</strong>
                        </span>
                      ))
                    )}
                  </div>
                </div>
              )}

              {/* User Override Panel */}
              <div className="pt-3 border-t border-white/10 flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white/5 p-3 rounded-xl">
                <span className="text-xs text-slate-300 font-medium">
                  Need to correct the classification before submission?
                </span>
                <div className="flex items-center gap-2">
                  <select
                    value={categoryOverride}
                    onChange={(e) => setCategoryOverride(e.target.value)}
                    className="glass-input text-xs py-1.5 bg-slate-900"
                  >
                    <option value="Network">Network</option>
                    <option value="Hardware">Hardware</option>
                    <option value="Software">Software</option>
                    <option value="Account and Access">Account and Access</option>
                    <option value="Email and Collaboration">Email and Collaboration</option>
                    <option value="Cybersecurity">Cybersecurity</option>
                    <option value="Server and Database">Server and Database</option>
                    <option value="Peripherals">Peripherals</option>
                  </select>
                  <select
                    value={priorityOverride}
                    onChange={(e) => setPriorityOverride(e.target.value)}
                    className="glass-input text-xs py-1.5 bg-slate-900"
                  >
                    <option value="P1">P1 - Critical</option>
                    <option value="P2">P2 - High</option>
                    <option value="P3">P3 - Medium</option>
                    <option value="P4">P4 - Low</option>
                  </select>
                </div>
              </div>
            </GlassCard>
          )}

          <div className="flex items-center justify-end gap-3">
            <button
              type="button"
              onClick={() => navigate('/employee/dashboard')}
              className="btn-secondary text-xs py-2.5 px-4"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="btn-primary text-xs py-2.5 px-6"
            >
              {submitting ? <Loader2 className="w-4 h-4 animate-spin" /> : 'Confirm & Submit Ticket'}
            </button>
          </div>
        </form>
      </div>
    </AppShellLayout>
  );
};
