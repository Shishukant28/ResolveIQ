import React, { useEffect, useRef, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import {
  Activity, BarChart3, BookOpen, Bot, CheckCircle2, Clock, FilePlus2,
  FolderKanban, Layers, LayoutDashboard, LogOut, Menu, Moon, Shield,
  ShieldAlert, Sliders, Sun, Ticket, Users, X
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { ChatbotWidget } from '../components/ChatbotWidget';

export const AppShellLayout: React.FC<{ children: React.ReactNode; portalScope: 'employee' | 'support' | 'admin' }> = ({
  children,
  portalScope,
}) => {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const location = useLocation();
  const navigate = useNavigate();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [scrollProgress, setScrollProgress] = useState(0);
  const mainRef = useRef<HTMLElement>(null);

  useEffect(() => {
    const el = mainRef.current;
    if (!el) return;
    const isDesktop = () => window.matchMedia('(min-width: 1024px)').matches;
    const update = () => {
      if (isDesktop()) {
        const range = el.scrollHeight - el.clientHeight;
        setScrollProgress(range > 0 ? (el.scrollTop / range) * 100 : 0);
      } else {
        const range = document.documentElement.scrollHeight - window.innerHeight;
        setScrollProgress(range > 0 ? (window.scrollY / range) * 100 : 0);
      }
    };
    // Each route starts at the top; desktop uses the content pane, mobile uses page scroll.
    if (isDesktop()) el.scrollTo({ top: 0, behavior: 'auto' });
    else window.scrollTo({ top: 0, behavior: 'auto' });
    update();
    el.addEventListener('scroll', update, { passive: true });
    window.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', update);
    return () => {
      el.removeEventListener('scroll', update);
      window.removeEventListener('scroll', update);
      window.removeEventListener('resize', update);
    };
  }, [location.pathname]);

  const employeeLinks = [
    { to: '/employee/dashboard', label: 'Dashboard', icon: <LayoutDashboard className="w-4 h-4" /> },
    { to: '/employee/raise-complaint', label: 'Raise Complaint', icon: <FilePlus2 className="w-4 h-4" /> },
    { to: '/employee/my-tickets', label: 'My Tickets', icon: <Ticket className="w-4 h-4" /> },
    { to: '/employee/knowledge-assistant', label: 'ResolveIQ Chatbot', icon: <Bot className="w-4 h-4" /> },
    { to: '/employee/profile', label: 'Profile & Settings', icon: <Sliders className="w-4 h-4" /> },
  ];

  const supportLinks = [
    { to: '/support/dashboard', label: 'Support Workspace', icon: <LayoutDashboard className="w-4 h-4" /> },
    { to: '/support/all-tickets', label: 'All Tickets', icon: <FolderKanban className="w-4 h-4" /> },
    { to: '/support/unassigned', label: 'Unassigned Queue', icon: <Clock className="w-4 h-4" /> },
    { to: '/support/assigned', label: 'Assigned to Me', icon: <CheckCircle2 className="w-4 h-4" /> },
    { to: '/support/knowledge-base', label: 'Knowledge Base & RAG', icon: <BookOpen className="w-4 h-4" /> },
    { to: '/support/analytics', label: 'Analytics & Reports', icon: <BarChart3 className="w-4 h-4" /> },
    { to: '/support/profile', label: 'Profile & Settings', icon: <Sliders className="w-4 h-4" /> },
  ];

  const adminLinks = [
    { to: '/admin/dashboard', label: 'Admin Governance', icon: <Shield className="w-4 h-4" /> },
    { to: '/admin/users', label: 'User Management', icon: <Users className="w-4 h-4" /> },
    { to: '/admin/roles', label: 'Roles & Permissions', icon: <ShieldAlert className="w-4 h-4" /> },
    { to: '/admin/departments', label: 'Departments', icon: <Layers className="w-4 h-4" /> },
    { to: '/admin/categories', label: 'IT Categories', icon: <FolderKanban className="w-4 h-4" /> },
    { to: '/admin/sla-config', label: 'SLA Policies', icon: <Clock className="w-4 h-4" /> },
    { to: '/admin/models', label: 'AI Model Registry', icon: <Bot className="w-4 h-4" /> },
    { to: '/admin/audit-logs', label: 'Security Audit Logs', icon: <Activity className="w-4 h-4" /> },
    { to: '/admin/settings', label: 'System Settings', icon: <Sliders className="w-4 h-4" /> },
  ];

  const activeLinks =
    portalScope === 'admin' ? adminLinks : portalScope === 'support' ? supportLinks : employeeLinks;

  const handleLogout = () => {
    logout();
    navigate('/login-selection');
  };

  return (
    <div className="app-shell min-h-screen flex flex-col lg:flex-row bg-slate-50 dark:bg-[#0B0F19] text-slate-900 dark:text-slate-100">
      <div className="route-progress" style={{ width: `${scrollProgress}%` }} aria-hidden="true" />
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:w-68 xl:w-72 flex-col glass-panel rounded-none border-y-0 border-l-0 p-5 shrink-0">
        <div className="flex items-center justify-between pb-5 border-b border-slate-200/70 dark:border-white/10">
          <Link to="/" className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-500 via-indigo-500 to-cyan-400 flex items-center justify-center text-white font-bold shadow-lg shadow-blue-500/20">
              IQ
            </div>
            <div>
              <span className="font-bold tracking-tight text-base block">ResolveIQ AI</span>
              <span className="text-[11px] font-mono uppercase tracking-wider text-blue-500 dark:text-cyan-400">
                {portalScope.toUpperCase()} PORTAL
              </span>
            </div>
          </Link>
        </div>

        <nav className="flex-1 py-5 space-y-1.5 overflow-y-auto">
          {activeLinks.map((item) => {
            const isActive = location.pathname === item.to;
            return (
              <Link
                key={item.to}
                to={item.to}
                className={`flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${
                  isActive
                    ? 'bg-gradient-to-r from-blue-600/90 to-indigo-600/90 text-white shadow-md shadow-blue-500/20'
                    : 'text-slate-600 dark:text-slate-400 hover:bg-slate-200/60 dark:hover:bg-white/5 hover:text-slate-900 dark:hover:text-white'
                }`}
              >
                {item.icon}
                <span>{item.label}</span>
              </Link>
            );
          })}

          {user?.role === 'Administrator' && portalScope !== 'admin' && (
            <div className="pt-4 mt-4 border-t border-slate-200/60 dark:border-white/10">
              <Link
                to="/admin/dashboard"
                className="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold uppercase tracking-wider text-purple-500 dark:text-purple-400 hover:bg-purple-500/10"
              >
                <Shield className="w-4 h-4" />
                Switch to Admin Console
              </Link>
            </div>
          )}
          {user?.role === 'Administrator' && portalScope === 'admin' && (
            <div className="pt-4 mt-4 border-t border-slate-200/60 dark:border-white/10">
              <Link
                to="/support/dashboard"
                className="flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-xs font-semibold uppercase tracking-wider text-cyan-500 dark:text-cyan-400 hover:bg-cyan-500/10"
              >
                <LayoutDashboard className="w-4 h-4" />
                Switch to Support Workspace
              </Link>
            </div>
          )}
        </nav>

        <div className="pt-4 border-t border-slate-200/70 dark:border-white/10 space-y-3">
          <div className="flex items-center justify-between px-2">
            <div className="truncate">
              <p className="text-xs font-semibold truncate">{user?.full_name}</p>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 truncate">{user?.role} • {user?.email}</p>
            </div>
            <button onClick={toggleTheme} role="switch" aria-checked={theme === 'dark'} aria-label="Toggle dark mode" title={theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'} className={`theme-switch ${theme === 'dark' ? 'is-dark' : ''}`}>
              <span className="theme-switch-icon">{theme === 'dark' ? <Moon className="w-3.5 h-3.5" /> : <Sun className="w-3.5 h-3.5" />}</span>
              <span className="theme-switch-label">{theme === 'dark' ? 'Dark' : 'Light'}</span>
              <span className="theme-switch-track"><span className="theme-switch-thumb" /></span>
            </button>
          </div>
          <button
            onClick={handleLogout}
            className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-xl text-xs font-semibold text-red-500 hover:bg-red-500/10 border border-red-500/20 transition-all"
          >
            <LogOut className="w-3.5 h-3.5" />
            Sign Out Securely
          </button>
        </div>
      </aside>

      {/* Mobile Header & Drawer */}
      <div className="lg:hidden glass-panel rounded-none border-x-0 border-t-0 px-4 py-3 flex items-center justify-between sticky top-0 z-40">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-600 to-cyan-500 flex items-center justify-center text-white font-bold text-sm">
            IQ
          </div>
          <span className="font-bold text-sm">ResolveIQ AI ({portalScope})</span>
        </Link>
        <div className="flex items-center gap-2">
          <button onClick={toggleTheme} role="switch" aria-checked={theme === 'dark'} aria-label="Toggle dark mode" className={`theme-switch compact ${theme === 'dark' ? 'is-dark' : ''}`}>
            <span className="theme-switch-icon">{theme === 'dark' ? <Moon className="w-3.5 h-3.5" /> : <Sun className="w-3.5 h-3.5" />}</span><span className="theme-switch-track"><span className="theme-switch-thumb" /></span>
          </button>
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="p-2 rounded-lg bg-slate-200/70 dark:bg-white/5"
          >
            {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
      </div>

      {mobileMenuOpen && (
        <div className="lg:hidden glass-panel mx-4 my-2 p-4 space-y-2 z-30">
          {activeLinks.map((item) => (
            <Link
              key={item.to}
              to={item.to}
              onClick={() => setMobileMenuOpen(false)}
              className="flex items-center gap-3 px-3 py-2 rounded-xl text-sm font-medium hover:bg-blue-500/10"
            >
              {item.icon}
              <span>{item.label}</span>
            </Link>
          ))}
          <button
            onClick={handleLogout}
            className="w-full flex items-center gap-2 px-3 py-2 rounded-xl text-sm font-medium text-red-400 hover:bg-red-500/10"
          >
            <LogOut className="w-4 h-4" />
            Sign Out
          </button>
        </div>
      )}

      {/* Main Content Area */}
      <main ref={mainRef} className="app-main flex-1 p-4 sm:p-6 lg:p-8 overflow-y-auto max-w-7xl w-full mx-auto">
        <div key={location.pathname} className="page-enter">{children}</div>
      </main>
      {location.pathname !== '/employee/knowledge-assistant' && <ChatbotWidget />}
    </div>
  );
};
