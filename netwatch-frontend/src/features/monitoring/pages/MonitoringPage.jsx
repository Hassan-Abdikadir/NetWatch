import { useQuery } from '@tanstack/react-query';
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { PageHeader, StatusBadge } from '../../../components/common/PageHeader';
import { apiClient } from '../../../services/api/axios';

export function MonitoringPage() {
  const { data: bandwidth } = useQuery({
    queryKey: ['bandwidth'],
    queryFn: async () => (await apiClient.get('/bandwidth')).data,
  });

  const { data: servers = [] } = useQuery({
    queryKey: ['servers'],
    queryFn: async () => (await apiClient.get('/servers')).data,
  });

  const history = (bandwidth?.history || []).map((h) => ({
    time: new Date(h.time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    in_mbps: h.in_mbps,
    out_mbps: h.out_mbps,
  }));

  return (
    <div className="space-y-6">
      <PageHeader
        title="Live Monitoring & Bandwidth"
        description="Real-time interface throughput, server health, and traffic trends."
      />

      <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-5">
        <h2 className="mb-4 text-base font-semibold text-white">Aggregate Network Throughput (Mbps)</h2>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={history}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="time" stroke="#94a3b8" fontSize={11} />
              <YAxis stroke="#94a3b8" fontSize={11} />
              <Tooltip contentStyle={{ backgroundColor: '#0B1D30', borderColor: '#1e293b' }} />
              <Area type="monotone" dataKey="in_mbps" name="Inbound Mbps" stroke="#087F8C" fill="#087F8C" fillOpacity={0.25} />
              <Area type="monotone" dataKey="out_mbps" name="Outbound Mbps" stroke="#B7D96B" fill="#B7D96B" fillOpacity={0.2} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-5">
        <h2 className="mb-3 text-base font-semibold text-white">Monitored Servers ({servers.length})</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          {servers.map((srv) => (
            <div key={srv.id} className="rounded-lg border border-slate-800 bg-[#0B1D30]/70 p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-semibold text-white">{srv.name}</p>
                  <p className="font-mono text-xs text-slate-400">{srv.ip_address} • {srv.vendor}</p>
                </div>
                <StatusBadge status={srv.status} />
              </div>
              <div className="mt-3 grid grid-cols-3 gap-2 text-xs text-slate-300">
                <div className="rounded bg-[#102A43]/70 p-2">CPU: <span className="font-bold text-white">{srv.latest_cpu ?? 0}%</span></div>
                <div className="rounded bg-[#102A43]/70 p-2">RAM: <span className="font-bold text-white">{srv.latest_memory ?? 0}%</span></div>
                <div className="rounded bg-[#102A43]/70 p-2">Ping: <span className="font-bold text-white">{srv.latest_latency_ms ?? 0}ms</span></div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
