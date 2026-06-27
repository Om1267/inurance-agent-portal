import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Toaster } from 'react-hot-toast';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { ThemeProvider } from './contexts/ThemeContext';
import AppLayout from './components/layout/AppLayout';

// Pages (lazy-loaded)
import LoginPage from './pages/Login';
import DashboardPage from './pages/Dashboard';
import PolicyList from './pages/Policies/PolicyList';
import NewPolicy from './pages/Policies/NewPolicy';
import PolicyDetail from './pages/Policies/PolicyDetail';
import RenewPolicy from './pages/Policies/RenewPolicy';
import ClaimList from './pages/Claims/ClaimList';
import NewClaim from './pages/Claims/NewClaim';
import ReportsPage from './pages/Reports/ReportsPage';
import CustomerList from './pages/Customers/CustomerList';
import UserList from './pages/Users/UserList';
import SettingsPage from './pages/Settings/SettingsPage';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      staleTime: 30000,
    },
  },
});

// Protected route wrapper
function ProtectedRoute({ children, roles }: {
  children: React.ReactNode;
  roles?: string[];
}) {
  const { isAuthenticated, isLoading, user } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50 dark:bg-slate-950">
        <div className="flex flex-col items-center gap-4">
          <div className="w-12 h-12 border-4 border-brand-200 border-t-brand-600
                         rounded-full animate-spin" />
          <p className="text-sm text-slate-500">Loading...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) return <Navigate to="/login" replace />;

  if (roles && user && !roles.includes(user.role)) {
    return <Navigate to="/dashboard" replace />;
  }

  return <>{children}</>;
}

function AppRoutes() {
  return (
    <Routes>
      {/* Public */}
      <Route path="/login" element={<LoginPage />} />
      <Route path="/" element={<Navigate to="/dashboard" replace />} />

      {/* Protected */}
      <Route element={
        <ProtectedRoute>
          <AppLayout />
        </ProtectedRoute>
      }>
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/policies" element={<PolicyList />} />
        <Route path="/claims" element={<ClaimList />} />
        <Route path="/reports" element={
          <ProtectedRoute roles={['admin', 'manager']}>
            <ReportsPage />
          </ProtectedRoute>
        } />

        {/* Functional modules */}
        <Route path="/customers" element={<CustomerList />} />
        <Route path="/settings" element={<SettingsPage />} />
        
        {/* Policy workflows */}
        <Route path="/policies/new" element={<NewPolicy />} />
        <Route path="/policies/:policyNo" element={<PolicyDetail />} />
        <Route path="/policies/:policyNo/renew" element={<RenewPolicy />} />
        
        {/* Claim workflows */}
        <Route path="/claims/new" element={<NewClaim />} />

        {/* Admin only */}
        <Route path="/users" element={
          <ProtectedRoute roles={['admin']}>
            <UserList />
          </ProtectedRoute>
        } />
      </Route>

      {/* 404 */}
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider>
        <AuthProvider>
          <BrowserRouter>
            <AppRoutes />
            <Toaster
              position="top-right"
              toastOptions={{
                duration: 4000,
                style: {
                  borderRadius: '12px',
                  background: '#1e293b',
                  color: '#f1f5f9',
                  border: '1px solid #334155',
                  fontSize: '14px',
                },
                success: { iconTheme: { primary: '#10b981', secondary: '#ffffff' } },
                error: { iconTheme: { primary: '#ef4444', secondary: '#ffffff' } },
              }}
            />
          </BrowserRouter>
        </AuthProvider>
      </ThemeProvider>
    </QueryClientProvider>
  );
}
