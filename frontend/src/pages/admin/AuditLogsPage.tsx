import React, { useEffect, useState } from 'react';
import { Activity } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';

export const AuditLogsPage: React.FC = () => {
  const [logs, setLogs] = useState<any[]>([]);

  useEffect(() => {
    apiFetch<{ audit_logs: any[] }>('/api/v1/admin/overview')
      .then((d) => setLogs(d.audit_logs || []))
      .catch((err) => console.error(err));
  }, []);

  return (
    <AppShellLayout portalScope="admin">
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">Enterprise Security Audit Logs</h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">Immutable ledger of platform actions, logins, ticket updates, and SLA modifications.</p>
        </div>

        <GlassCard>
          <div className="overflow-x-auto -mx-5 px-5">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-white/10 text-slate-400">
                  <th className="py-3 font-semibold">Timestamp</th>
                  <th className="py-3 font-semibold">Actor Email</th>
                  <th className="py-3 font-semibold">Role</th>
                  <th className="py-3 font-semibold">Action</th>
                  <th className="py-3 font-semibold">Resource</th>
                  <th className="py-3 font-semibold">Details</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5">
                {logs.map((l) => (
                  <tr key={l.id} className="hover:bg-white/5 transition-colors font-mono">
                    <td className="py-3 text-slate-400">{l.created_at}</td>
                    <td className="py-3 font-semibold text-slate-200">{l.actor_email}</td>
                    <td className="py-3 text-purple-300">{l.actor_role}</td>
                    <td className="py-3 font-bold text-cyan-400">{l.action}</td>
                    <td className="py-3 text-slate-400">{l.resource_type}:{l.resource_id}</td>
                    <td className="py-3 text-slate-400 max-w-xs truncate">{l.details_json}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </GlassCard>
      </div>
    </AppShellLayout>
  );
};
