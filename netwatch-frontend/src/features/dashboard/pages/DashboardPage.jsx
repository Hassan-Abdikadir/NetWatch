import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Activity, AlertTriangle, CheckCircle2, Cpu, Flame, RefreshCw, Router, ServerCrash } from 'lucide-react';
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { toast } from 'sonner';
import { KpiCard, PageHeader, StatusBadge } from '../../../components/common/PageHeader';
import { apiClient } from '../../../services/api/axios';

export function DashboardPage() {
  const queryClient = useQueryClient();

  const { data: overview, isLoading } = useQuery({
    queryKey: ['dashboard', 'overview'],
    queryFn: async () => (await apiClient.get('/dashboard/overview')).data,
  });

  const { data: metrics = [] } = useQuery({
    queryKey: ['monitoring', 'metrics'],
    queryFn: async () => (await apiClient.get('/monitoring/metrics?limit=24')).data,
  });

  const pollMutation = useMutation({
    mutationFn: async () => (await apiClient.post('/monitoring/poll-now')).data,
    onSuccess: (res) => {
      toast.success(`Polled ${res.polled_devices} devices`);
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
      queryClient.invalidateQueries({ queryKey: ['monitoring'] });
      queryClient.invalidateQueries({ queryKey: ['devices'] });
      queryClient.invalidateQueries({ queryKey: ['alerts'] });
    },
  });

  const kpis = overview?.kpis || {};
  const chartData = metrics.map((m) => ({
    time: new Date(m.time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    cpu: m.cpu_percent,
    memory: m.memory_percent,
    latency: m.latency_ms,
  }));

  return (
    <div className="space-y-6">
      <PageHeader
        title="Network Operations Overview"
        description="Real-time infrastructure health, telemetry, and active operational events."
        actions={
          <button
            onClick={() => pollMutation.mutate()}
            disabled={pollMutation.isPending}
            className="inline-flex items-center gap-2 rounded-lg bg-[#087F8C] px-4 py-2 text-sm font-medium text-white hover:bg-[#0a96a5] disabled:opacity-60"
          >
            <RefreshCw className={`h-4 w-4 ${pollMutation.isPending ? 'animate-spin' : ''}`} />
            Poll Infrastructure Now
          </button>
        }
      />

      {isLoading ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="h-28 animate-pulse rounded-xl bg-[#102A43]/60" />
          ))}
        </div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <KpiCard
            title="Total Devices"
            value={kpis.total_devices ?? 0}
            subtitle={`${kpis.online_devices ?? 0} Online • ${kpis.offline_devices ?? 0} Offline`}
            icon={Router}
            accent="teal"
          />
          <KpiCard
            title="Network Health"
            value={`${kpis.health_score ?? 100}%`}
            subtitle={`Avg Latency: ${kpis.avg_latency_ms ?? 0} ms`}
            icon={CheckCircle2}
            accent="lime"
          />
          <KpiCard
            title="Active Alerts"
            value={kpis.active_alerts ?? 0}
            subtitle={`Avg CPU: ${kpis.avg_cpu ?? 0}% • RAM: ${kpis.avg_memory ?? 0}%`}
            icon={AlertTriangle}
            accent="amber"
          />
          <KpiCard
            title="Open Incidents"
            value={kpis.open_incidents ?? 0}
            subtitle={`${kpis.branches ?? 0} Monitored Branches`}
            icon={Flame}
            accent="rose"
          />
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-5 lg:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="text-base font-semibold text-white">Real-Time CPU & Memory Telemetry</h2>
              <p className="text-xs text-slate-400">Aggregated across monitored devices</p>
            </div>
            <Activity className="h-4 w-4 text-[#B7D96B]" />
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData}>
                <defs>
                  <linearGradient id="cpuGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#087F8C" stopOpacity={0.5} />
                    <stop offset="95%" stopColor="#087F8C" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="memGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#B7D96B" stopOpacity={0.4} />
                    <stop offset="95%" stopColor="#B7D96B" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="time" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} domain={[0, 100]} />
                <Tooltip contentStyle={{ backgroundColor: '#0B1D30', borderColor: '#1e293b', color: '#fff' }} />
                <Area type="monotone" dataKey="cpu" name="CPU %" stroke="#087F8C" fill="url(#cpuGrad)" strokeWidth={2} />
                <Area type="monotone" dataKey="memory" name="Memory %" stroke="#B7D96B" fill="url(#memGrad)" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-5">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-base font-semibold text-white">Recent Alerts</h2>
            <ServerCrash className="h-4 w-4 text-[#E7A23B]" />
          </div>
          <div className="space-y-3">
            {(overview?.recent_alerts || []).slice(0, 5).map((alert) => (
              <div key={alert.id} className="rounded-lg border border-slate-800 bg-[#0B1D30]/70 p-3">
                <div className="flex items-center justify-between gap-2">
                  <span className="truncate text-xs font-semibold text-white">{alert.title}</span>
                  <StatusBadge status={alert.severity} />
                </div>
                <p className="mt-1 truncate text-xs text-slate-400">{alert.message}</p>
              </div>
            ))}
            {(!overview?.recent_alerts || overview.recent_alerts.length === 0) && (
              <p className="text-xs text-slate-400">No active alerts. All systems nominal.</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
