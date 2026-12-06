import React from 'react';
import { Link } from 'react-router-dom';
import { useTheme } from '../../context/ThemeContext';
import { Moon, Sun } from 'lucide-react';
import { ArrowRight, Bot, CheckCircle2, Cpu, FileText, Lock, ShieldCheck, Sparkles, Zap } from 'lucide-react';

export const LandingPage: React.FC = () => {
  const { theme, toggleTheme } = useTheme();
  return (
    <div className={`landing-page min-h-screen selection:bg-blue-500 selection:text-white ${theme === 'dark' ? 'is-dark' : 'is-light'}`}>
      {/* Top Navbar */}
      <header className="landing-header border-b backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-blue-600 via-indigo-600 to-cyan-400 flex items-center justify-center font-bold text-white shadow-lg shadow-blue-500/20">
              IQ
            </div>
            <div>
              <span className="font-bold text-lg tracking-tight">ResolveIQ AI</span>
              <span className="hidden sm:inline-block ml-2 text-[10px] uppercase font-mono px-2 py-0.5 rounded-full bg-blue-500/20 text-cyan-300 border border-blue-500/30">
                Enterprise v2.4
              </span>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <button onClick={toggleTheme} role="switch" aria-checked={theme === 'dark'} aria-label="Toggle dark mode" className={`theme-switch ${theme === 'dark' ? 'is-dark' : ''}`}><span className="theme-switch-icon">{theme === 'dark' ? <Moon className="w-3.5 h-3.5" /> : <Sun className="w-3.5 h-3.5" />}</span><span className="theme-switch-label">{theme === 'dark' ? 'Dark' : 'Light'}</span><span className="theme-switch-track"><span className="theme-switch-thumb" /></span></button>
            <Link to="/login-selection" className="btn-primary text-xs sm:text-sm py-2 px-4">
              Enter Platform
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative px-6 pt-20 pb-24 max-w-5xl mx-auto text-center overflow-hidden">
        <div className="hero-eyebrow inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-mono uppercase tracking-wider mb-6">
          <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
          MAI-306 NLP Minor Project — 100% Local Inference Guarantee
        </div>
        <h1 className="landing-heading text-4xl sm:text-6xl font-extrabold tracking-tight bg-clip-text leading-tight mb-6">
          Understand Issues. <br />
          <span className="landing-heading-accent bg-gradient-to-r from-blue-400 via-indigo-400 to-cyan-400 bg-clip-text text-transparent">
            Resolve Faster. Work Smarter.
          </span>
        </h1>
        <p className="landing-copy text-base sm:text-lg max-w-3xl mx-auto mb-10 leading-relaxed">
          ResolveIQ AI is an enterprise-grade intelligent IT Service Desk and Knowledge Management System.
          Powered by local Natural Language Processing, Linear SVM categorization, extractive summarization, and local hybrid RAG retrieval—operating completely offline with zero external cloud dependencies.
        </p>

        {/* Dual Portal Entry Direct Cards */}
        <div className="grid md:grid-cols-2 gap-6 max-w-3xl mx-auto text-left">
          <div className="glass-panel p-6 border-blue-500/30 hover:border-blue-400/60 transition-all hover:-translate-y-1 group">
            <div className="w-12 h-12 rounded-xl bg-blue-500/15 border border-blue-500/30 text-blue-400 flex items-center justify-center mb-4 group-hover:scale-105 transition-transform">
              <Bot className="w-6 h-6" />
            </div>
            <h3 className="landing-card-title text-xl font-bold mb-2">Employee Portal</h3>
            <p className="text-sm text-slate-400 mb-6 leading-relaxed">
              Submit natural-language IT complaints, receive real-time automated NLP triage, track lifecycle progress, and ask the local Knowledge Assistant for instant runbook guidance.
            </p>
            <div className="flex gap-2.5">
              <Link to="/employee/login" className="btn-primary flex-1 text-center py-2 text-xs">
                Employee Login
              </Link>
              <Link to="/employee/register" className="btn-secondary text-xs py-2 px-3">
                Register
              </Link>
            </div>
          </div>

          <div className="glass-panel p-6 border-indigo-500/30 hover:border-indigo-400/60 transition-all hover:-translate-y-1 group">
            <div className="w-12 h-12 rounded-xl bg-indigo-500/15 border border-indigo-500/30 text-indigo-400 flex items-center justify-center mb-4 group-hover:scale-105 transition-transform">
              <ShieldCheck className="w-6 h-6" />
            </div>
            <h3 className="landing-card-title text-xl font-bold mb-2">Technical Support Portal</h3>
            <p className="text-sm text-slate-400 mb-6 leading-relaxed">
              Enterprise workspace for Support Agents, Team Leads, and Administrators. Investigate incidents, evaluate AI confidence, manage SLA countdowns, and export PDF/Excel audits.
            </p>
            <Link to="/support/login" className="btn-primary w-full text-center py-2 text-xs bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 shadow-indigo-500/20">
              Technical Staff Login
            </Link>
          </div>
        </div>
      </section>

      {/* Feature Highlights Grid */}
      <section className="max-w-6xl mx-auto px-6 py-16 border-t border-white/10">
        <h2 className="landing-card-title text-2xl sm:text-3xl font-bold text-center mb-12">Built for Academic Rigor & Enterprise Scale</h2>
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
          <div className="glass-panel p-5">
            <Cpu className="w-6 h-6 text-cyan-400 mb-3" />
            <h4 className="landing-card-title font-semibold mb-1">Local NLP Pipeline</h4>
            <p className="text-xs text-slate-400 leading-relaxed">
              Linear SVM, Logistic Regression, and Multinomial NB benchmarked with &gt;98% accuracy on 8 IT complaint classes.
            </p>
          </div>
          <div className="glass-panel p-5">
            <Zap className="w-6 h-6 text-amber-400 mb-3" />
            <h4 className="landing-card-title font-semibold mb-1">Zero External APIs</h4>
            <p className="text-xs text-slate-400 leading-relaxed">
              100% offline scikit-learn models, ReportLab PDFs, and openpyxl Excel reports with zero reliance on cloud LLMs.
            </p>
          </div>
          <div className="glass-panel p-5">
            <Lock className="w-6 h-6 text-emerald-400 mb-3" />
            <h4 className="landing-card-title font-semibold mb-1">Strict RBAC & Audit</h4>
            <p className="text-xs text-slate-400 leading-relaxed">
              4 distinct roles with server-side validation, PBKDF2-HMAC-SHA256 password hashing, and immutable event logging.
            </p>
          </div>
          <div className="glass-panel p-5">
            <FileText className="w-6 h-6 text-purple-400 mb-3" />
            <h4 className="landing-card-title font-semibold mb-1">Local Hybrid RAG</h4>
            <p className="text-xs text-slate-400 leading-relaxed">
              Retrieves local troubleshooting steps from chunked PDF, DOCX, and TXT guides with exact page-level citations.
            </p>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="landing-footer border-t py-8 text-center text-xs">
        <p>ResolveIQ AI — Design and Development of an Intelligent IT Service Desk and Enterprise Knowledge Management System.</p>
        <p className="mt-1">MCA (Artificial Intelligence & Machine Learning) • MAI-306 NLP Minor Project</p>
      </footer>
    </div>
  );
};
