import React from 'react';
import { Sliders } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard } from '../../components/ui/GlassComponents';

export const AdminSettingsPage: React.FC = () => {
  return (
    <AppShellLayout portalScope="admin">
      <div className="max-w-2xl mx-auto space-y-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">System & Security Settings</h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">Platform deployment parameters and offline security controls.</p>
        </div>

        <GlassCard className="p-6 space-y-4 text-xs">
          <div>
            <span className="text-slate-500 block">External AI API Mode:</span>
            <p className="font-mono text-emerald-400 font-bold mt-0.5">DISABLED (100% Zero-External-API Offline Architecture)</p>
          </div>
          <div>
            <span className="text-slate-500 block">Database Storage:</span>
            <p className="font-mono text-slate-200 mt-0.5">SQLite 3.x (PostgreSQL Schema Compatible)</p>
          </div>
          <div>
            <span className="text-slate-500 block">Password Hashing Algorithm:</span>
            <p className="font-mono text-slate-200 mt-0.5">PBKDF2-HMAC-SHA256 (260,000 Iterations)</p>
          </div>
          <div>
            <span className="text-slate-500 block">JWT Token Signing:</span>
            <p className="font-mono text-slate-200 mt-0.5">HMAC-SHA256 (480 Minute Expiry)</p>
          </div>
        </GlassCard>
      </div>
    </AppShellLayout>
  );
};
