import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Check, Radar } from 'lucide-react';
import { toast } from 'sonner';
import { PageHeader, StatusBadge } from '../../../components/common/PageHeader';
import { apiClient } from '../../../services/api/axios';

export function DiscoveryPage() {
  const [cidr, setCidr] = useState('10.0.10.0/29');
  const queryClient = useQueryClient();

  const { data: scans = [] } = useQuery({
    queryKey: ['discovery', 'scans'],
    queryFn: async () => (await apiClient.get('/discovery/scans')).data,
  });

  const { data: discovered = [] } = useQuery({
    queryKey: ['discovery', 'discovered'],
    queryFn: async () => (await apiClient.get('/discovery/discovered')).data,
  });

  const scanMutation = useMutation({
    mutationFn: async () => (await apiClient.post('/discovery/scans', { cidr })).data,
    onSuccess: (res) => {
      toast.success(`Scan completed: ${res.hosts_found} hosts discovered`);
      queryClient.invalidateQueries({ queryKey: ['discovery'] });
    },
    onError: (err) => toast.error(err.response?.data?.detail || 'Scan failed'),
  });

  const approveMutation = useMutation({
    mutationFn: async (id) => (await apiClient.post(`/discovery/discovered/${id}/approve`)).data,
    onSuccess: () => {
      toast.success('Device approved and added to inventory');
      queryClient.invalidateQueries({ queryKey: ['discovery'] });
      queryClient.invalidateQueries({ queryKey: ['devices'] });
    },
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title="Network Discovery"
        description="Run authorized subnet scans and approve discovered infrastructure."
      />

      <div className="flex flex-wrap items-center gap-3 rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-4">
        <input
          value={cidr}
          onChange={(e) => setCidr(e.target.value)}
          placeholder="Authorized CIDR (e.g. 10.0.10.0/24)"
          className="flex-1 min-w-[220px] rounded-lg border border-slate-700 bg-[#0B1D30] px-3 py-2 font-mono text-sm text-white"
        />
        <button
          onClick={() => scanMutation.mutate()}
          disabled={scanMutation.isPending}
          className="inline-flex items-center gap-2 rounded-lg bg-[#087F8C] px-4 py-2 text-sm font-medium text-white hover:bg-[#0a96a5]"
        >
          <Radar className="h-4 w-4" />
          {scanMutation.isPending ? 'Scanning...' : 'Start Authorized Scan'}
        </button>
      </div>

      <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-5">
        <h2 className="mb-3 text-base font-semibold text-white">Discovered Devices ({discovered.length})</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-800 text-xs uppercase text-slate-400">
              <tr>
                <th className="py-2">Hostname</th>
                <th className="py-2">IP</th>
                <th className="py-2">MAC</th>
                <th className="py-2">Vendor / Type</th>
                <th className="py-2">Status</th>
                <th className="py-2 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {discovered.map((d) => (
                <tr key={d.id}>
                  <td className="py-2.5 text-white">{d.hostname}</td>
                  <td className="py-2.5 font-mono text-xs text-slate-300">{d.ip_address}</td>
                  <td className="py-2.5 font-mono text-xs text-slate-400">{d.mac_address}</td>
                  <td className="py-2.5 capitalize text-slate-300">{d.vendor} • {d.detected_type}</td>
                  <td className="py-2.5"><StatusBadge status={d.approval_status} /></td>
                  <td className="py-2.5 text-right">
                    {d.approval_status === 'pending' && (
                      <button
                        onClick={() => approveMutation.mutate(d.id)}
                        className="inline-flex items-center gap-1 rounded-md bg-[#B7D96B]/20 px-2.5 py-1 text-xs font-medium text-[#B7D96B] hover:bg-[#B7D96B]/30"
                      >
                        <Check className="h-3.5 w-3.5" /> Approve
                      </button>
                    )}
                  </td>
                </tr>
              ))}
              {discovered.length === 0 && (
                <tr><td colSpan={6} className="py-6 text-center text-slate-400">No discovered devices yet. Trigger a scan above.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-5">
        <h2 className="mb-3 text-base font-semibold text-white">Recent Scans</h2>
        <div className="space-y-2">
          {scans.map((s) => (
            <div key={s.id} className="flex items-center justify-between rounded-lg border border-slate-800 bg-[#0B1D30]/60 px-4 py-2.5 text-sm">
              <span className="font-mono text-white">{s.cidr}</span>
              <span className="text-xs text-slate-400">{s.hosts_found} hosts found</span>
              <StatusBadge status={s.status} />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
