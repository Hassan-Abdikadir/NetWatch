import { Outlet } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { Sidebar } from '../../navigation/Sidebar';
import { Topbar } from '../../navigation/Topbar';
import { apiClient } from '../../services/api/axios';

export function DashboardLayout() {
  const { data: overview } = useQuery({
    queryKey: ['dashboard', 'overview'],
    queryFn: async () => (await apiClient.get('/dashboard/overview')).data,
  });

  const activeAlertsCount = overview?.kpis?.active_alerts || 0;

  return (
    <div className="flex h-screen overflow-hidden bg-[#091522] text-slate-100">
      <Sidebar activeAlertsCount={activeAlertsCount} />
      <div className="flex flex-1 flex-col overflow-hidden">
        <Topbar activeAlertsCount={activeAlertsCount} />
        <main className="flex-1 overflow-y-auto p-4 sm:p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
