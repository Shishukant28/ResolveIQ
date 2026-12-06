import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';

// Public Pages
import { LandingPage } from './pages/public/LandingPage';
import { PortalSelectPage } from './pages/public/PortalSelectPage';
import { EmployeeLoginPage } from './pages/public/EmployeeLoginPage';
import { EmployeeRegisterPage } from './pages/public/EmployeeRegisterPage';
import { TechnicalLoginPage } from './pages/public/TechnicalLoginPage';

// Employee Pages
import { EmployeeDashboard } from './pages/employee/EmployeeDashboard';
import { RaiseComplaintPage } from './pages/employee/RaiseComplaintPage';
import { MyTicketsPage } from './pages/employee/MyTicketsPage';
import { TicketDetailsPage } from './pages/employee/TicketDetailsPage';
import { KnowledgeAssistantPage } from './pages/employee/KnowledgeAssistantPage';
import { ProfilePage } from './pages/employee/ProfilePage';

// Technical Support Pages
import { SupportDashboard } from './pages/support/SupportDashboard';
import { AllTicketsPage } from './pages/support/AllTicketsPage';
import { AssignedTicketsPage } from './pages/support/AssignedTicketsPage';
import { UnassignedQueuePage } from './pages/support/UnassignedQueuePage';
import { TicketInvestigationPage } from './pages/support/TicketInvestigationPage';
import { TicketResolutionPage } from './pages/support/TicketResolutionPage';
import { KnowledgeBasePage } from './pages/support/KnowledgeBasePage';
import { AnalyticsReportsPage } from './pages/support/AnalyticsReportsPage';
import { SupportProfilePage } from './pages/support/SupportProfilePage';

// Admin Pages
import { AdminDashboard } from './pages/admin/AdminDashboard';
import { UserManagementPage } from './pages/admin/UserManagementPage';
import { RoleManagementPage } from './pages/admin/RoleManagementPage';
import { DepartmentManagementPage } from './pages/admin/DepartmentManagementPage';
import { CategoryManagementPage } from './pages/admin/CategoryManagementPage';
import { SLAConfigurationPage } from './pages/admin/SLAConfigurationPage';
import { ModelRegistryPage } from './pages/admin/ModelRegistryPage';
import { AuditLogsPage } from './pages/admin/AuditLogsPage';
import { AdminSettingsPage } from './pages/admin/AdminSettingsPage';


class AppErrorBoundary extends React.Component<React.PropsWithChildren, { hasError: boolean; message: string }> {
  state = { hasError: false, message: '' };

  static getDerivedStateFromError(error: unknown) {
    return { hasError: true, message: error instanceof Error ? error.message : 'An unexpected interface error occurred.' };
  }

  componentDidCatch(error: Error, info: React.ErrorInfo) {
    console.error('ResolveIQ page rendering error:', error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen flex items-center justify-center p-6 bg-slate-50 dark:bg-[#090f1d] text-slate-900 dark:text-white">
          <div className="w-full max-w-lg rounded-2xl border border-rose-300/40 bg-white dark:bg-slate-900 p-6 shadow-xl">
            <h1 className="text-lg font-bold">This page hit an unexpected error</h1>
            <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">Your session is still active. You can safely return to the support workspace.</p>
            <p className="mt-3 rounded-lg bg-slate-100 dark:bg-slate-800 p-3 text-xs break-words">{this.state.message}</p>
            <div className="mt-5 flex flex-wrap gap-2">
              <button className="btn-primary" onClick={() => { this.setState({ hasError: false, message: '' }); window.location.assign('/support/dashboard'); }}>Back to Support Workspace</button>
              <button className="btn-secondary" onClick={() => window.location.reload()}>Reload page</button>
            </div>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}

const ProtectedRoute: React.FC<{
  children: React.ReactNode;
  allowedRoles?: string[];
  allowedPortal?: 'employee' | 'technical';
}> = ({ children, allowedRoles, allowedPortal }) => {
  const { user, token, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center gap-5 bg-slate-50 dark:bg-[#090f1d] text-slate-800 dark:text-slate-100" role="status" aria-live="polite">
        <div className="relative w-14 h-14 rounded-2xl bg-gradient-to-br from-blue-600 via-indigo-600 to-cyan-500 flex items-center justify-center text-white text-lg font-extrabold shadow-xl shadow-blue-600/20">
          IQ<span className="absolute -inset-1 rounded-[18px] border border-blue-400/30 animate-ping" />
        </div>
        <div className="text-center"><p className="font-semibold tracking-tight">ResolveIQ AI</p><p className="text-xs text-slate-500 dark:text-slate-400 mt-1">Securing your workspace…</p></div>
        <div className="w-40 h-1 rounded-full bg-slate-200 dark:bg-white/10 overflow-hidden"><div className="h-full w-1/2 rounded-full bg-gradient-to-r from-blue-500 to-cyan-400 animate-pulse" /></div>
      </div>
    );
  }
  if (!token || !user) {
    return <Navigate to="/login-selection" replace />;
  }
  if (allowedPortal && user.portal_type !== allowedPortal && user.role !== 'Administrator') {
    return <Navigate to="/login-selection" replace />;
  }
  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <Navigate to="/login-selection" replace />;
  }
  return <>{children}</>;
};

export const App: React.FC = () => {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <AppErrorBoundary>
          <Routes>
            {/* Public Routes */}
            <Route path="/" element={<LandingPage />} />
            <Route path="/login-selection" element={<PortalSelectPage />} />
            <Route path="/employee/login" element={<EmployeeLoginPage />} />
            <Route path="/employee/register" element={<EmployeeRegisterPage />} />
            <Route path="/support/login" element={<TechnicalLoginPage />} />

            {/* Employee Portal Routes */}
            <Route path="/employee/dashboard" element={<ProtectedRoute allowedPortal="employee"><EmployeeDashboard /></ProtectedRoute>} />
            <Route path="/employee/raise-complaint" element={<ProtectedRoute allowedPortal="employee"><RaiseComplaintPage /></ProtectedRoute>} />
            <Route path="/employee/my-tickets" element={<ProtectedRoute allowedPortal="employee"><MyTicketsPage /></ProtectedRoute>} />
            <Route path="/employee/tickets/:id" element={<ProtectedRoute allowedPortal="employee"><TicketDetailsPage /></ProtectedRoute>} />
            <Route path="/employee/knowledge-assistant" element={<ProtectedRoute allowedPortal="employee"><KnowledgeAssistantPage /></ProtectedRoute>} />
            <Route path="/employee/profile" element={<ProtectedRoute allowedPortal="employee"><ProfilePage /></ProtectedRoute>} />

            {/* Technical Support Routes */}
            <Route path="/support/dashboard" element={<ProtectedRoute allowedRoles={['Support Agent', 'Technical Team Lead', 'Administrator']}><SupportDashboard /></ProtectedRoute>} />
            <Route path="/support/all-tickets" element={<ProtectedRoute allowedRoles={['Support Agent', 'Technical Team Lead', 'Administrator']}><AllTicketsPage /></ProtectedRoute>} />
            <Route path="/support/assigned" element={<ProtectedRoute allowedRoles={['Support Agent', 'Technical Team Lead', 'Administrator']}><AssignedTicketsPage /></ProtectedRoute>} />
            <Route path="/support/unassigned" element={<ProtectedRoute allowedRoles={['Support Agent', 'Technical Team Lead', 'Administrator']}><UnassignedQueuePage /></ProtectedRoute>} />
            <Route path="/support/investigate/:id" element={<ProtectedRoute allowedRoles={['Support Agent', 'Technical Team Lead', 'Administrator']}><TicketInvestigationPage /></ProtectedRoute>} />
            <Route path="/support/resolve/:id" element={<ProtectedRoute allowedRoles={['Support Agent', 'Technical Team Lead', 'Administrator']}><TicketResolutionPage /></ProtectedRoute>} />
            <Route path="/support/knowledge-base" element={<ProtectedRoute allowedRoles={['Support Agent', 'Technical Team Lead', 'Administrator']}><KnowledgeBasePage /></ProtectedRoute>} />
            <Route path="/support/analytics" element={<ProtectedRoute allowedRoles={['Support Agent', 'Technical Team Lead', 'Administrator']}><AnalyticsReportsPage /></ProtectedRoute>} />
            <Route path="/support/profile" element={<ProtectedRoute allowedRoles={['Support Agent', 'Technical Team Lead', 'Administrator']}><SupportProfilePage /></ProtectedRoute>} />

            {/* Admin Routes */}
            <Route path="/admin/dashboard" element={<ProtectedRoute allowedRoles={['Administrator']}><AdminDashboard /></ProtectedRoute>} />
            <Route path="/admin/users" element={<ProtectedRoute allowedRoles={['Administrator']}><UserManagementPage /></ProtectedRoute>} />
            <Route path="/admin/roles" element={<ProtectedRoute allowedRoles={['Administrator']}><RoleManagementPage /></ProtectedRoute>} />
            <Route path="/admin/departments" element={<ProtectedRoute allowedRoles={['Administrator']}><DepartmentManagementPage /></ProtectedRoute>} />
            <Route path="/admin/categories" element={<ProtectedRoute allowedRoles={['Administrator']}><CategoryManagementPage /></ProtectedRoute>} />
            <Route path="/admin/sla-config" element={<ProtectedRoute allowedRoles={['Administrator']}><SLAConfigurationPage /></ProtectedRoute>} />
            <Route path="/admin/models" element={<ProtectedRoute allowedRoles={['Administrator']}><ModelRegistryPage /></ProtectedRoute>} />
            <Route path="/admin/audit-logs" element={<ProtectedRoute allowedRoles={['Administrator']}><AuditLogsPage /></ProtectedRoute>} />
            <Route path="/admin/settings" element={<ProtectedRoute allowedRoles={['Administrator']}><AdminSettingsPage /></ProtectedRoute>} />

            {/* Fallback */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
          </AppErrorBoundary>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
};
