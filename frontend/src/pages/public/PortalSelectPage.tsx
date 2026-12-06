import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft, ArrowRight, Laptop, Shield, UserCheck, Wrench } from 'lucide-react';

export const PortalSelectPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-[#0B0F19] text-white flex flex-col justify-between p-6">
      <div className="max-w-5xl mx-auto w-full pt-6">
        <Link to="/" className="inline-flex items-center gap-2 text-xs font-mono text-slate-400 hover:text-cyan-400 transition-colors">
          <ArrowLeft className="w-4 h-4" />
          Back to Welcome Overview
        </Link>
      </div>

      <div className="max-w-4xl mx-auto w-full my-auto py-12">
        <div className="text-center mb-10">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-blue-600 via-indigo-600 to-cyan-400 flex items-center justify-center font-bold text-white mx-auto mb-4 shadow-lg shadow-blue-500/20">
            IQ
          </div>
          <h1 className="text-3xl sm:text-4xl font-bold tracking-tight mb-2">Select Your Portal Entry</h1>
          <p className="text-sm text-slate-400 max-w-md mx-auto">
            Choose your designated access gateway. Role authorizations are strictly validated on the backend.
          </p>
        </div>

        <div className="grid md:grid-cols-2 gap-8 max-w-3xl mx-auto">
          {/* Portal A: Employee Portal */}
          <div className="glass-panel p-8 flex flex-col justify-between border-blue-500/30 hover:border-blue-400/60 transition-all hover:-translate-y-1">
            <div>
              <div className="w-14 h-14 rounded-2xl bg-blue-500/10 border border-blue-500/30 text-blue-400 flex items-center justify-center mb-6">
                <Laptop className="w-7 h-7" />
              </div>
              <span className="text-[11px] font-mono uppercase tracking-wider text-blue-400 font-semibold">Portal A</span>
              <h2 className="text-2xl font-bold text-white mt-1 mb-3">Employee Portal</h2>
              <p className="text-sm text-slate-400 leading-relaxed mb-6">
                Raise IT complaints, track your requests and get intelligent troubleshooting assistance powered by local NLP runbook search.
              </p>
            </div>
            <div className="space-y-3">
              <Link to="/employee/login" className="btn-primary w-full py-3 text-sm">
                Continue as Employee
                <ArrowRight className="w-4 h-4" />
              </Link>
              <Link to="/employee/register" className="btn-secondary w-full py-2.5 text-xs text-center block">
                Register New Employee Account
              </Link>
            </div>
          </div>

          {/* Portal B: Technical Support Portal */}
          <div className="glass-panel p-8 flex flex-col justify-between border-indigo-500/30 hover:border-indigo-400/60 transition-all hover:-translate-y-1">
            <div>
              <div className="w-14 h-14 rounded-2xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400 flex items-center justify-center mb-6">
                <Shield className="w-7 h-7" />
              </div>
              <span className="text-[11px] font-mono uppercase tracking-wider text-indigo-400 font-semibold">Portal B</span>
              <h2 className="text-2xl font-bold text-white mt-1 mb-3">Technical Support Portal</h2>
              <p className="text-sm text-slate-400 leading-relaxed mb-6">
                Manage incidents, investigate technical issues, evaluate AI predictions, manage SLA countdowns, and resolve employee complaints.
              </p>
            </div>
            <div className="space-y-3">
              <Link to="/support/login" className="btn-primary w-full py-3 text-sm bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500">
                Continue as Technical Team
                <ArrowRight className="w-4 h-4" />
              </Link>
              <div className="p-2.5 rounded-xl bg-white/5 border border-white/10 text-[11px] text-slate-400 text-center">
                Strict RBAC: Authorized Support Agents & Admins Only
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-5xl mx-auto w-full pb-6 text-center text-xs text-slate-500">
        Demo credentials available in local documentation • 100% Offline Architecture
      </div>
    </div>
  );
};
