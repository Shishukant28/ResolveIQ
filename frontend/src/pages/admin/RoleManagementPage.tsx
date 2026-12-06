import React, { useEffect, useState } from 'react';
import { ShieldAlert } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';

export const RoleManagementPage: React.FC = () => {
  const [roles, setRoles] = useState<any[]>([]);

  useEffect(() => {
    apiFetch<{ roles: any[] }>('/api/v1/admin/overview')
      .then((d) => setRoles(d.roles || []))
      .catch((err) => console.error(err));
  }, []);

  return (
    <AppShellLayout portalScope="admin">
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">Roles & Permissions Matrix</h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">Hierarchical RBAC permission definitions enforced on the backend.</p>
        </div>

        <div className="grid sm:grid-cols-2 gap-4">
          {roles.map((r) => {
            const perms = JSON.parse(r.permissions_json || '[]');
            return (
              <GlassCard key={r.id} className="p-6 space-y-3">
                <div className="flex items-center justify-between">
                  <h3 className="font-bold text-base text-white">{r.name}</h3>
                  <span className="text-xs font-mono text-purple-300">ID #{r.id}</span>
                </div>
                <p className="text-xs text-slate-400 leading-relaxed">{r.description}</p>
                <div className="pt-3 border-t border-white/10">
                  <span className="text-[11px] font-mono uppercase tracking-wider text-slate-400 block mb-2">Granted Scopes:</span>
                  <div className="flex flex-wrap gap-1.5">
                    {perms.map((p: string) => (
                      <span key={p} className="px-2 py-0.5 rounded bg-purple-500/10 border border-purple-500/20 text-[11px] font-mono text-purple-300">
                        {p}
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
