import React, { useEffect, useState } from 'react';
import { Clock, Save } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard, PriorityBadge } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';

export const SLAConfigurationPage: React.FC = () => {
  const [policies, setPolicies] = useState<any[]>([]);
  const [savedMsg, setSavedMsg] = useState<string | null>(null);

  const fetchPolicies = () => {
    apiFetch<{ sla_policies: any[] }>('/api/v1/admin/overview')
      .then((d) => setPolicies(d.sla_policies || []))
      .catch((err) => console.error(err));
  };

  useEffect(() => {
    fetchPolicies();
  }, []);

  const handleUpdate = async (id: number, respMin: number, resMin: number) => {
    try {
      await apiFetch(`/api/v1/admin/sla/${id}`, {
        method: 'PATCH',
        body: JSON.stringify({ response_time_minutes: respMin, resolution_time_minutes: resMin }),
      });
      setSavedMsg(`SLA Policy #${id} successfully updated.`);
      setTimeout(() => setSavedMsg(null), 3000);
      fetchPolicies();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <AppShellLayout portalScope="admin">
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">SLA Policy Configuration</h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">Configurable response and resolution target thresholds for P1–P4 severity tiers.</p>
        </div>

        {savedMsg && (
          <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs">
            {savedMsg}
          </div>
        )}

        <div className="grid sm:grid-cols-2 gap-5">
          {policies.map((p) => (
            <GlassCard key={p.id} className="p-6 space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <PriorityBadge priority={p.priority_level} />
                  <span className="font-bold text-sm text-white">{p.name}</span>
                </div>
                <span className="text-xs font-mono text-slate-400">Policy #{p.id}</span>
              </div>

              <div className="grid grid-cols-2 gap-4 text-xs">
                <div>
                  <label className="block text-slate-400 mb-1">Response Time (Minutes):</label>
                  <input
                    type="number"
                    defaultValue={p.response_time_minutes}
                    onBlur={(e) => handleUpdate(p.id, Number(e.target.value), p.resolution_time_minutes)}
                    className="glass-input font-mono text-xs"
                  />
                  <span className="text-[10px] text-slate-500 mt-0.5 block">{Math.round(p.response_time_minutes / 60)} Hours</span>
                </div>
                <div>
                  <label className="block text-slate-400 mb-1">Resolution Time (Minutes):</label>
                  <input
                    type="number"
                    defaultValue={p.resolution_time_minutes}
                    onBlur={(e) => handleUpdate(p.id, p.response_time_minutes, Number(e.target.value))}
                    className="glass-input font-mono text-xs"
                  />
                  <span className="text-[10px] text-slate-500 mt-0.5 block">{Math.round(p.resolution_time_minutes / 60)} Hours</span>
                </div>
              </div>
            </GlassCard>
          ))}
        </div>
      </div>
    </AppShellLayout>
  );
};
