import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { DashboardLayout } from './layouts/DashboardLayout';
import { ProtectedRoute } from '../routes/ProtectedRoute';
import { LoginPage } from '../features/authentication/pages/LoginPage';
import { RegisterPage } from '../features/authentication/pages/RegisterPage';
import { ForgotPasswordPage } from '../features/authentication/pages/ForgotPasswordPage';
import { ResetPasswordPage } from '../features/authentication/pages/ResetPasswordPage';
import { DashboardPage } from '../features/dashboard/pages/DashboardPage';
import { DevicesPage } from '../features/devices/pages/DevicesPage';
import { DeviceDetailsPage } from '../features/devices/pages/DeviceDetailsPage';
import { TopologyPage } from '../features/topology/pages/TopologyPage';
import { DiscoveryPage } from '../features/discovery/pages/DiscoveryPage';
import { MonitoringPage } from '../features/monitoring/pages/MonitoringPage';
import { AlertsPage } from '../features/alerts/pages/AlertsPage';
import { IncidentsPage } from '../features/incidents/pages/IncidentsPage';
import { LogsPage } from '../features/logs/pages/LogsPage';
import { AnalyticsReportsPage } from '../features/analytics/pages/AnalyticsReportsPage';
import {
  AuditLogsPage,
  OrganizationsPage,
  SettingsPage,
  UsersPage,
} from '../features/settings/pages/AdminPages';

export function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/reset-password" element={<ResetPasswordPage />} />

        <Route element={<ProtectedRoute />}>
          <Route element={<DashboardLayout />}>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/monitoring" element={<MonitoringPage />} />
            <Route path="/servers" element={<MonitoringPage />} />
            <Route path="/bandwidth" element={<MonitoringPage />} />
            <Route path="/topology" element={<TopologyPage />} />
            <Route path="/devices" element={<DevicesPage />} />
            <Route path="/devices/:id" element={<DeviceDetailsPage />} />
            <Route path="/discovery" element={<DiscoveryPage />} />
            <Route path="/alerts" element={<AlertsPage />} />
            <Route path="/incidents" element={<IncidentsPage />} />
            <Route path="/logs" element={<LogsPage />} />
            <Route path="/analytics" element={<AnalyticsReportsPage />} />
            <Route path="/reports" element={<AnalyticsReportsPage />} />
            <Route path="/users" element={<UsersPage />} />
            <Route path="/organizations" element={<OrganizationsPage />} />
            <Route path="/audit-logs" element={<AuditLogsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Route>
        </Route>

        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
