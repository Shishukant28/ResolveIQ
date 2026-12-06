import React, { useEffect, useState } from 'react';
import { Check, Search, Shield, X } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';

export const UserManagementPage: React.FC = () => {
  const [users, setUsers] = useState<any[]>([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);

  const fetchUsers = () => {
    setLoading(true);
    apiFetch<{ users: any[] }>('/api/v1/admin/overview')
      .then((d) => setUsers(d.users || []))
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchUsers();
  }, []);

  const handleToggleStatus = async (userId: number, currentActive: number) => {
    try {
      await apiFetch(`/api/v1/admin/users/${userId}`, {
        method: 'PATCH',
        body: JSON.stringify({ is_active: currentActive === 1 ? 0 : 1 }),
      });
      fetchUsers();
    } catch (err) {
      console.error(err);
    }
  };

  const filtered = users.filter((u) =>
    u.full_name?.toLowerCase().includes(search.toLowerCase()) ||
    u.email?.toLowerCase().includes(search.toLowerCase()) ||
    u.role_name?.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <AppShellLayout portalScope="admin">
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">User Directory & RBAC Status</h1>
            <p className="text-xs sm:text-sm text-slate-400 mt-1">Enforce role-based access control and account lifecycle state.</p>
          </div>
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search users by name, email, or role..."
            className="glass-input text-xs sm:w-72"
          />
        </div>

        <GlassCard>
          {loading ? (
            <div className="py-12 text-center text-sm text-slate-400">Loading user directory...</div>
          ) : (
            <div className="overflow-x-auto -mx-5 px-5">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-white/10 text-slate-400">
                    <th className="py-3 font-semibold">User</th>
                    <th className="py-3 font-semibold">Email</th>
                    <th className="py-3 font-semibold">Assigned Role</th>
                    <th className="py-3 font-semibold">Department</th>
                    <th className="py-3 font-semibold">Portal Gateway</th>
                    <th className="py-3 font-semibold">Status</th>
                    <th className="py-3 font-semibold text-right">Toggle Active</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/5">
                  {filtered.map((u) => (
                    <tr key={u.id} className="hover:bg-white/5 transition-colors">
                      <td className="py-3 font-semibold text-white">{u.full_name}</td>
                      <td className="py-3 font-mono text-slate-300">{u.email}</td>
                      <td className="py-3">
                        <span className="px-2 py-0.5 rounded-full text-[11px] font-mono bg-purple-500/20 text-purple-300 border border-purple-500/30">
                          {u.role_name}
                        </span>
                      </td>
                      <td className="py-3 text-slate-400">{u.department_name || 'General Operations'}</td>
                      <td className="py-3 font-mono uppercase text-[11px] text-cyan-300">{u.portal_type}</td>
                      <td className="py-3">
                        <span className={`px-2 py-0.5 rounded-full text-[11px] font-semibold ${u.is_active === 1 ? 'bg-emerald-500/20 text-emerald-300' : 'bg-red-500/20 text-red-300'}`}>
                          {u.is_active === 1 ? 'Active' : 'Deactivated'}
                        </span>
                      </td>
                      <td className="py-3 text-right">
                        <button
                          onClick={() => handleToggleStatus(u.id, u.is_active)}
                          className="px-2.5 py-1 rounded-lg bg-white/5 hover:bg-white/10 border border-white/10 text-[11px] text-slate-300"
                        >
                          {u.is_active === 1 ? 'Deactivate' : 'Activate'}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </GlassCard>
      </div>
    </AppShellLayout>
  );
};
