import React, { useState } from 'react';
import { KeyRound, Shield, User } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard } from '../../components/ui/GlassComponents';
import { useAuth } from '../../context/AuthContext';

export const ProfilePage: React.FC = () => {
  const { user } = useAuth();
  const [msg, setMsg] = useState<string | null>(null);

  return (
    <AppShellLayout portalScope="employee">
      <div className="max-w-2xl mx-auto space-y-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">Profile & Preferences</h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">Manage your corporate credentials and notification settings.</p>
        </div>

        <GlassCard className="p-6 space-y-4">
          <div className="flex items-center gap-4 pb-4 border-b border-white/10">
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-tr from-blue-600 to-cyan-500 flex items-center justify-center font-bold text-xl text-white">
              {user?.full_name?.charAt(0) || 'U'}
            </div>
            <div>
              <h2 className="text-lg font-bold">{user?.full_name}</h2>
              <p className="text-xs text-slate-400">{user?.email}</p>
              <span className="inline-block mt-1 px-2.5 py-0.5 rounded-full text-[10px] font-mono uppercase bg-blue-500/20 text-cyan-300 border border-blue-500/30">
                {user?.role}
              </span>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4 text-xs">
            <div>
              <span className="text-slate-500">Department:</span>
              <p className="font-semibold text-slate-200 mt-0.5">{user?.department_name || 'Engineering & Cloud'}</p>
            </div>
            <div>
              <span className="text-slate-500">Portal Type:</span>
              <p className="font-semibold text-slate-200 mt-0.5 font-mono uppercase">{user?.portal_type}</p>
            </div>
          </div>
        </GlassCard>
      </div>
    </AppShellLayout>
  );
};
