import { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Plus, Search, Trash2, Eye } from 'lucide-react';
import { toast } from 'sonner';
import { PageHeader, StatusBadge } from '../../../components/common/PageHeader';
import { apiClient } from '../../../services/api/axios';

export function DevicesPage() {
  const [searchParams] = useSearchParams();
  const [search, setSearch] = useState(searchParams.get('search') || '');
  const [statusFilter, setStatusFilter] = useState('');
  const [typeFilter, setTypeFilter] = useState('');
  const [showAdd, setShowAdd] = useState(false);
  const [form, setForm] = useState({
    name: '',
    ip_address: '',
    device_type: 'router',
    vendor: '',
    model: '',
    polling_interval_sec: 60,
  });

  const queryClient = useQueryClient();

  const { data: devices = [], isLoading } = useQuery({
    queryKey: ['devices', search, statusFilter, typeFilter],
    queryFn: async () => {
      const params = {};
      if (search) params.search = search;
      if (statusFilter) params.status = statusFilter;
      if (typeFilter) params.device_type = typeFilter;
      return (await apiClient.get('/devices', { params })).data;
    },
  });

  const createMutation = useMutation({
    mutationFn: async (payload) => (await apiClient.post('/devices', payload)).data,
    onSuccess: () => {
      toast.success('Device registered');
      setShowAdd(false);
      setForm({ name: '', ip_address: '', device_type: 'router', vendor: '', model: '', polling_interval_sec: 60 });
      queryClient.invalidateQueries({ queryKey: ['devices'] });
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
    },
    onError: (err) => toast.error(err.response?.data?.detail || 'Failed to add device'),
  });

  const deleteMutation = useMutation({
    mutationFn: async (id) => (await apiClient.delete(`/devices/${id}`)).data,
    onSuccess: () => {
      toast.success('Device removed');
      queryClient.invalidateQueries({ queryKey: ['devices'] });
    },
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title="Network Devices"
        description="Manage routers, switches, firewalls, access points, and servers."
        actions={
          <button
            onClick={() => setShowAdd(true)}
            className="inline-flex items-center gap-2 rounded-lg bg-[#087F8C] px-4 py-2 text-sm font-medium text-white hover:bg-[#0a96a5]"
          >
            <Plus className="h-4 w-4" />
            Add Device
          </button>
        }
      />

      <div className="flex flex-wrap items-center gap-3 rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-4">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Filter by name, IP, or hostname..."
            className="w-full rounded-lg border border-slate-700 bg-[#0B1D30] py-2 pl-9 pr-3 text-sm text-white focus:border-[#087F8C] focus:outline-none"
          />
        </div>
        <select
          value={typeFilter}
          onChange={(e) => setTypeFilter(e.target.value)}
          className="rounded-lg border border-slate-700 bg-[#0B1D30] px-3 py-2 text-sm text-white"
        >
          <option value="">All Types</option>
          <option value="router">Router</option>
          <option value="switch">Switch</option>
          <option value="firewall">Firewall</option>
          <option value="access_point">Access Point</option>
          <option value="server">Server</option>
        </select>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="rounded-lg border border-slate-700 bg-[#0B1D30] px-3 py-2 text-sm text-white"
        >
          <option value="">All Statuses</option>
          <option value="online">Online</option>
          <option value="warning">Warning</option>
          <option value="critical">Critical</option>
          <option value="offline">Offline</option>
        </select>
      </div>

      <div className="overflow-x-auto rounded-xl border border-slate-800/80 bg-[#102A43]/60">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-800 bg-[#0B1D30]/80 text-xs uppercase text-slate-400">
            <tr>
              <th className="px-4 py-3">Device</th>
              <th className="px-4 py-3">IP Address</th>
              <th className="px-4 py-3">Type / Vendor</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">CPU / RAM</th>
              <th className="px-4 py-3">Latency</th>
              <th className="px-4 py-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {isLoading ? (
              <tr><td colSpan={7} className="px-4 py-8 text-center text-slate-400">Loading devices...</td></tr>
            ) : devices.length === 0 ? (
              <tr><td colSpan={7} className="px-4 py-8 text-center text-slate-400">No devices found.</td></tr>
            ) : (
              devices.map((d) => (
                <tr key={d.id} className="hover:bg-[#0B1D30]/40">
                  <td className="px-4 py-3 font-medium text-white">{d.name}</td>
                  <td className="px-4 py-3 font-mono text-xs text-slate-300">{d.ip_address}</td>
                  <td className="px-4 py-3 capitalize text-slate-300">
                    {d.device_type.replace('_', ' ')} {d.vendor ? `• ${d.vendor}` : ''}
                  </td>
                  <td className="px-4 py-3"><StatusBadge status={d.status} /></td>
                  <td className="px-4 py-3 text-xs text-slate-300">
                    {d.latest_cpu ?? 0}% / {d.latest_memory ?? 0}%
                  </td>
                  <td className="px-4 py-3 text-xs text-slate-300">{d.latest_latency_ms ?? 0} ms</td>
                  <td className="px-4 py-3 text-right">
                    <div className="inline-flex items-center gap-2">
                      <Link
                        to={`/devices/${d.id}`}
                        className="rounded-md p-1.5 text-slate-300 hover:bg-slate-800 hover:text-white"
                        title="View Details"
                      >
                        <Eye className="h-4 w-4" />
                      </Link>
                      <button
                        onClick={() => deleteMutation.mutate(d.id)}
                        className="rounded-md p-1.5 text-slate-400 hover:bg-rose-500/15 hover:text-rose-400"
                        title="Delete Device"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {showAdd && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4">
          <div className="w-full max-w-md rounded-xl border border-slate-700 bg-[#0B1D30] p-6 shadow-2xl">
            <h2 className="mb-4 text-lg font-bold text-white">Register Network Device</h2>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                createMutation.mutate(form);
              }}
              className="space-y-3"
            >
              <input
                required
                placeholder="Device Name (e.g. Core-Router-02)"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="w-full rounded-lg border border-slate-700 bg-[#102A43] px-3 py-2 text-sm text-white"
              />
              <input
                required
                placeholder="IP Address (e.g. 10.0.0.10)"
                value={form.ip_address}
                onChange={(e) => setForm({ ...form, ip_address: e.target.value })}
                className="w-full rounded-lg border border-slate-700 bg-[#102A43] px-3 py-2 text-sm text-white"
              />
              <select
                value={form.device_type}
                onChange={(e) => setForm({ ...form, device_type: e.target.value })}
                className="w-full rounded-lg border border-slate-700 bg-[#102A43] px-3 py-2 text-sm text-white"
              >
                <option value="router">Router</option>
                <option value="switch">Switch</option>
                <option value="firewall">Firewall</option>
                <option value="access_point">Access Point</option>
                <option value="server">Server</option>
              </select>
              <div className="grid grid-cols-2 gap-2">
                <input
                  placeholder="Vendor (Cisco, Dell...)"
                  value={form.vendor}
                  onChange={(e) => setForm({ ...form, vendor: e.target.value })}
                  className="rounded-lg border border-slate-700 bg-[#102A43] px-3 py-2 text-sm text-white"
                />
                <input
                  placeholder="Model"
                  value={form.model}
                  onChange={(e) => setForm({ ...form, model: e.target.value })}
                  className="rounded-lg border border-slate-700 bg-[#102A43] px-3 py-2 text-sm text-white"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowAdd(false)}
                  className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300 hover:bg-slate-800"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={createMutation.isPending}
                  className="rounded-lg bg-[#087F8C] px-4 py-2 text-sm font-medium text-white hover:bg-[#0a96a5]"
                >
                  Save Device
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
