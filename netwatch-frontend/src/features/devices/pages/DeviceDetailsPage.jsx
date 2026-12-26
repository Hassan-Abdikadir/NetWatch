import { useParams, Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { ArrowLeft } from 'lucide-react';
import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis, CartesianGrid } from 'recharts';
import { PageHeader, StatusBadge } from '../../../components/common/PageHeader';
import { apiClient } from '../../../services/api/axios';

export function DeviceDetailsPage() {
  const { id } = useParams();

  const { data: device } = useQuery({
    queryKey: ['devices', id],
    queryFn: async () => (await apiClient.get(`/devices/${id}`)).data,
  });

  const { data: metrics = [] } = useQuery({
    queryKey: ['devices', id, 'metrics'],
    queryFn: async () => (await apiClient.get(`/devices/${id}/metrics?limit=30`)).data,
  });

  if (!device) return <div className="text-slate-400">Loading device telemetry...</div>;

  const chartData = metrics.map((m) => ({
    time: new Date(m.time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    cpu: m.cpu_percent,
    memory: m.memory_percent,
    latency: m.latency_ms,
  }));

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <Link to="/devices" className="rounded-lg border border-slate-700 p-2 text-slate-300 hover:bg-slate-800">
          <ArrowLeft className="h-4 w-4" />
        </Link>
        <PageHeader
          title={device.name}
          description={`${device.ip_address} • ${device.vendor || 'Generic'} ${device.model || ''}`}
          actions={<StatusBadge status={device.status} />}
        />
      </div>

      <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-5">
        <h2 className="mb-4 text-base font-semibold text-white">Performance History</h2>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="time" stroke="#94a3b8" fontSize={11} />
              <YAxis stroke="#94a3b8" fontSize={11} />
              <Tooltip contentStyle={{ backgroundColor: '#0B1D30', borderColor: '#1e293b' }} />
              <Line type="monotone" dataKey="cpu" name="CPU %" stroke="#087F8C" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="memory" name="Memory %" stroke="#B7D96B" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="latency" name="Latency ms" stroke="#E7A23B" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-5">
        <h2 className="mb-3 text-base font-semibold text-white">Network Interfaces</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-800 text-xs uppercase text-slate-400">
              <tr>
                <th className="py-2">Interface</th>
                <th className="py-2">IP</th>
                <th className="py-2">Speed</th>
                <th className="py-2">Status</th>
                <th className="py-2">Inbound</th>
                <th className="py-2">Outbound</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {(device.interfaces || []).map((iface) => (
                <tr key={iface.id}>
                  <td className="py-2.5 font-medium text-white">{iface.name}</td>
                  <td className="py-2.5 font-mono text-xs text-slate-300">{iface.ip_address || '-'}</td>
                  <td className="py-2.5 text-slate-300">{iface.speed_mbps} Mbps</td>
                  <td className="py-2.5"><StatusBadge status={iface.oper_status === 'up' ? 'online' : 'offline'} /></td>
                  <td className="py-2.5 text-xs text-[#B7D96B]">{(iface.in_bps / 1e6).toFixed(2)} Mbps</td>
                  <td className="py-2.5 text-xs text-[#087F8C]">{(iface.out_bps / 1e6).toFixed(2)} Mbps</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
