import React, { useEffect, useState } from 'react';
import { Bot, CheckCircle2 } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';

export const ModelRegistryPage: React.FC = () => {
  const [models, setModels] = useState<any[]>([]);

  useEffect(() => {
    apiFetch<{ models: any[] }>('/api/v1/admin/overview')
      .then((d) => setModels(d.models || []))
      .catch((err) => console.error(err));
  }, []);

  return (
    <AppShellLayout portalScope="admin">
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">AI & NLP Model Registry</h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">MAI-306 Minor Project experimental benchmarks and production classifier metrics.</p>
        </div>

        <div className="grid sm:grid-cols-2 gap-5">
          {models.map((m) => (
            <GlassCard key={m.id} className="p-6 space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-white/10">
                <div>
                  <div className="flex items-center gap-2">
                    <h3 className="font-bold text-sm text-white">{m.model_name}</h3>
                    {m.is_production === 1 && (
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                        PRODUCTION DEFAULT
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-slate-400 mt-0.5">{m.task} • v{m.version}</p>
                </div>
              </div>

              <div className="grid grid-cols-4 gap-2 text-center text-xs">
                <div className="p-2 rounded-xl bg-white/5 border border-white/10">
                  <span className="text-[10px] text-slate-400 uppercase block">Accuracy</span>
                  <span className="font-mono font-bold text-cyan-400 text-sm">{Math.round(m.accuracy * 100)}%</span>
                </div>
                <div className="p-2 rounded-xl bg-white/5 border border-white/10">
                  <span className="text-[10px] text-slate-400 uppercase block">Precision</span>
                  <span className="font-mono font-bold text-indigo-400 text-sm">{Math.round(m.precision_score * 100)}%</span>
                </div>
                <div className="p-2 rounded-xl bg-white/5 border border-white/10">
                  <span className="text-[10px] text-slate-400 uppercase block">Recall</span>
                  <span className="font-mono font-bold text-purple-400 text-sm">{Math.round(m.recall_score * 100)}%</span>
                </div>
                <div className="p-2 rounded-xl bg-white/5 border border-white/10">
                  <span className="text-[10px] text-slate-400 uppercase block">F1-Score</span>
                  <span className="font-mono font-bold text-emerald-400 text-sm">{Math.round(m.f1_score * 100)}%</span>
                </div>
              </div>

              <div className="pt-2 text-[11px] text-slate-400 flex items-center justify-between font-mono">
                <span>Trained Samples: {m.trained_samples}</span>
                <span>Trained: {m.trained_at}</span>
              </div>
            </GlassCard>
          ))}
        </div>
      </div>
    </AppShellLayout>
  );
};
