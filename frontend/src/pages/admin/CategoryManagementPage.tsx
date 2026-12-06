import React, { useEffect, useState } from 'react';
import { FolderKanban } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard, PriorityBadge } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';

export const CategoryManagementPage: React.FC = () => {
  const [categories, setCategories] = useState<any[]>([]);

  useEffect(() => {
    apiFetch<{ categories: any[] }>('/api/v1/admin/overview')
      .then((d) => setCategories(d.categories || []))
      .catch((err) => console.error(err));
  }, []);

  return (
    <AppShellLayout portalScope="admin">
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">IT Classification Categories</h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">8 core taxonomy categories targeted by the Linear SVM classifier.</p>
        </div>

        <div className="grid sm:grid-cols-2 gap-4">
          {categories.map((c) => {
            const subcats = JSON.parse(c.subcategories_json || '[]');
            return (
              <GlassCard key={c.id} className="p-5 space-y-3">
                <div className="flex items-center justify-between">
                  <h3 className="font-bold text-sm text-white">{c.name}</h3>
                  <PriorityBadge priority={c.default_priority} />
                </div>
                <p className="text-xs text-slate-400 leading-relaxed">{c.description}</p>
                <div className="pt-2 border-t border-white/10">
                  <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block mb-1.5">Subcategories:</span>
                  <div className="flex flex-wrap gap-1.5">
                    {subcats.map((s: string) => (
                      <span key={s} className="px-2 py-0.5 rounded bg-white/5 border border-white/10 text-[11px] text-slate-300">
                        {s}
                      </span>
                    ))}
                  </div>
                </div>
              </GlassCard>
            );
          })}
        </div>
      </div>
    </AppShellLayout>
  );
};
