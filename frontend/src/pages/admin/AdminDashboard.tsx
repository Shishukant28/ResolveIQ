import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Activity, Bot, Clock, FolderKanban, Layers, ShieldCheck, Users } from 'lucide-react';
import { AppShellLayout } from '../../layouts/AppShellLayout';
import { GlassCard, MetricCard } from '../../components/ui/GlassComponents';
import { apiFetch } from '../../services/api';

export const AdminDashboard: React.FC = () => {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiFetch('/api/v1/admin/overview')
      .then((d) => setData(d))
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  return (
    <AppShellLayout portalScope="admin">
      <div className="space-y-8">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-purple-500/10 border border-purple-500/20 text-purple-400 text-xs font-mono uppercase tracking-wider mb-2">
            <ShieldCheck className="w-3.5 h-3.5" />
            Executive IT Governance
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">System Administration Console</h1>
          <p className="text-xs sm:text-sm text-slate-400 mt-1">
            Governance, RBAC access controls, SLA policy configuration, and AI model telemetry.
          </p>
        </div>

        {/* Administration KPIs */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricCard label="Total Users" value={data?.users?.length || 0} subtitle="Enterprise Directory" icon={<Users className="w-5 h-5 text-purple-400" />} />
          <MetricCard label="Active Departments" value={data?.departments?.length || 0} subtitle="Organizational Units" accentColor="text-cyan-400" icon={<Layers className="w-5 h-5 text-cyan-400" />} />
          <MetricCard label="IT Categories" value={data?.categories?.length || 0} subtitle="Taxonomy Classes" accentColor="text-blue-400" icon={<FolderKanban className="w-5 h-5 text-blue-400" />} />
          <MetricCard label="Production ML Models" value={data?.models?.length || 0} subtitle="Trained Local Pipelines" accentColor="text-emerald-400" icon={<Bot className="w-5 h-5 text-emerald-400" />} />
        </div>

        {/* Quick Administrative Modules */}
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          <Link to="/admin/users" className="glass-panel p-5 hover:border-purple-500/40 hover:-translate-y-0.5 transition-all">
            <Users className="w-6 h-6 text-purple-400 mb-2" />
            <h3 className="font-bold text-sm text-white">User Management</h3>
            <p className="text-xs text-slate-400 mt-1">View employee and agent directories, activate or deactivate accounts.</p>
          </Link>
          <Link to="/admin/sla-config" className="glass-panel p-5 hover:border-purple-500/40 hover:-translate-y-0.5 transition-all">
            <Clock className="w-6 h-6 text-amber-400 mb-2" />
            <h3 className="font-bold text-sm text-white">SLA Policies</h3>
            <p className="text-xs text-slate-400 mt-1">Configure response and resolution thresholds for P1–P4 severity tiers.</p>
          </Link>
          <Link to="/admin/models" className="glass-panel p-5 hover:border-purple-500/40 hover:-translate-y-0.5 transition-all">
            <Bot className="w-6 h-6 text-cyan-400 mb-2" />
            <h3 className="font-bold text-sm text-white">AI Model Registry</h3>
            <p className="text-xs text-slate-400 mt-1">Inspect accuracy, F1-scores, and performance metrics across classifiers.</p>
          </Link>
          <Link to="/admin/audit-logs" className="glass-panel p-5 hover:border-purple-500/40 hover:-translate-y-0.5 transition-all">
            <Activity className="w-6 h-6 text-emerald-400 mb-2" />
            <h3 className="font-bold text-sm text-white">Security Audit Logs</h3>
            <p className="text-xs text-slate-400 mt-1">Immutable ledger of administrative mutations and authentication events.</p>
          </Link>
          <Link to="/admin/categories" className="glass-panel p-5 hover:border-purple-500/40 hover:-translate-y-0.5 transition-all">
            <FolderKanban className="w-6 h-6 text-blue-400 mb-2" />
            <h3 className="font-bold text-sm text-white">Category Taxonomy</h3>
            <p className="text-xs text-slate-400 mt-1">Inspect 8 classification categories and subcategory mappings.</p>
          </Link>
          <Link to="/admin/departments" className="glass-panel p-5 hover:border-purple-500/40 hover:-translate-y-0.5 transition-all">
            <Layers className="w-6 h-6 text-indigo-400 mb-2" />
            <h3 className="font-bold text-sm text-white">Departments</h3>
            <p className="text-xs text-slate-400 mt-1">Enterprise organizational hierarchies and manager assignments.</p>
          </Link>
        </div>
      </div>
    </AppShellLayout>
  );
};
