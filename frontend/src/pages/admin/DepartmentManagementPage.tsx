import React, { useEffect, useState } from 'react';
import { Layers } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';

export const DepartmentManagementPage: React.FC = () => {
  const [departments, setDepartments] = useState<any[]>([]);

  useEffect(() => {
    apiFetch<{ departments: any[] }>('/api/v1/admin/overview')
      .then((d) => setDepartments(d.departments || []))
      .catch((err) => console.error(err));
  }, []);

  return (
    <AppShellLayout portalScope="admin">
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">Organizational Departments</h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">Configured business units, managers, and workplace locations.</p>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {departments.map((d) => (
            <GlassCard key={d.id} className="p-5 space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-mono text-xs font-bold text-cyan-400 px-2 py-0.5 rounded bg-cyan-500/10 border border-cyan-500/20">
                  {d.code}
                </span>
                <span className="text-[11px] text-slate-500 font-mono">Dept #{d.id}</span>
              </div>
              <h3 className="font-bold text-sm text-white">{d.name}</h3>
              <p className="text-xs text-slate-400">Manager: <strong className="text-slate-200">{d.manager_name}</strong></p>
              <p className="text-xs text-slate-400">Location: {d.location}</p>
            </GlassCard>
          ))}
        </div>
      </div>
    </AppShellLayout>
  );
};
