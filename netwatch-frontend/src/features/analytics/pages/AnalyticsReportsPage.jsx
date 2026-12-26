import { useQuery } from '@tanstack/react-query';
import { Download } from 'lucide-react';
import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { PageHeader } from '../../../components/common/PageHeader';
import { apiClient } from '../../../services/api/axios';
import { useAuthStore } from '../../../stores/authStore';

const COLORS = ['#087F8C', '#B7D96B', '#E7A23B', '#f43f5e', '#6366f1'];

export function AnalyticsReportsPage() {
  const token = useAuthStore((s) => s.accessToken);

  const { data: analytics } = useQuery({
    queryKey: ['analytics'],
    queryFn: async () => (await apiClient.get('/analytics')).data,
  });

  const handleDownload = async (endpoint, filename) => {
    const res = await fetch(endpoint, {
      headers: { Authorization: `Bearer ${token}` },
    });
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Analytics & Reports"
        description="Infrastructure distribution, top resource consumers, and downloadable exports."
        actions={
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => handleDownload('/api/v1/reports/export/devices.csv', 'netwatch-devices-report.csv')}
              className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-[#102A43] px-4 py-2 text-sm font-medium text-white hover:border-[#087F8C]"
            >
              <Download className="h-4 w-4" /> Export CSV
            </button>
            <button
              onClick={() => handleDownload('/api/v1/reports/export/devices.pdf', 'netwatch-devices-report.pdf')}
              className="inline-flex items-center gap-2 rounded-lg bg-[#087F8C] px-4 py-2 text-sm font-medium text-white hover:bg-[#0a96a5]"
            >
              <Download className="h-4 w-4" /> Export PDF
            </button>
          </div>
        }
      />

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-5">
          <h2 className="mb-4 text-base font-semibold text-white">Top CPU & Memory Consumers</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analytics?.top_cpu_devices || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="name" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: '#0B1D30', borderColor: '#1e293b' }} />
                <Bar dataKey="cpu" name="CPU %" fill="#087F8C" radius={[4, 4, 0, 0]} />
                <Bar dataKey="memory" name="Memory %" fill="#B7D96B" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-5">
          <h2 className="mb-4 text-base font-semibold text-white">Device Type Distribution</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={analytics?.device_distribution || []}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={95}
                  label
                >
                  {(analytics?.device_distribution || []).map((_, idx) => (
                    <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: '#0B1D30', borderColor: '#1e293b' }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
