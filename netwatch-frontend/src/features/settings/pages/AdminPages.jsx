import { useQuery } from '@tanstack/react-query';
import { PageHeader, StatusBadge } from '../../../components/common/PageHeader';
import { apiClient } from '../../../services/api/axios';

export function UsersPage() {
  const { data: users = [] } = useQuery({
    queryKey: ['users'],
    queryFn: async () => (await apiClient.get('/users')).data,
  });

  return (
    <div className="space-y-6">
      <PageHeader title="Users & Access Control" description="Manage platform users and RBAC role assignments." />
      <div className="overflow-x-auto rounded-xl border border-slate-800/80 bg-[#102A43]/60">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-800 bg-[#0B1D30] text-xs uppercase text-slate-400">
            <tr>
              <th className="px-4 py-3">Full Name</th>
              <th className="px-4 py-3">Email</th>
              <th className="px-4 py-3">Role</th>
              <th className="px-4 py-3">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {users.map((u) => (
              <tr key={u.id}>
                <td className="px-4 py-3 font-medium text-white">{u.full_name}</td>
                <td className="px-4 py-3 text-slate-300">{u.email}</td>
                <td className="px-4 py-3 text-[#B7D96B]">{u.role?.name}</td>
                <td className="px-4 py-3"><StatusBadge status={u.is_active ? 'active' : 'offline'} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export function OrganizationsPage() {
  const { data: orgs = [] } = useQuery({
    queryKey: ['organizations'],
    queryFn: async () => (await apiClient.get('/organizations')).data,
  });
  const { data: branches = [] } = useQuery({
    queryKey: ['branches'],
    queryFn: async () => (await apiClient.get('/branches')).data,
  });

  return (
    <div className="space-y-6">
      <PageHeader title="Organizations & Branches" description="Multi-tenant organization workspaces and physical branch sites." />
      <div className="grid gap-4 sm:grid-cols-2">
        {orgs.map((o) => (
          <div key={o.id} className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-5">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold text-white">{o.name}</h3>
              <StatusBadge status={o.status} />
            </div>
            <p className="mt-1 font-mono text-xs text-slate-400">Slug: {o.slug} • Tier: {o.plan_tier}</p>
          </div>
        ))}
      </div>
      <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-5">
        <h2 className="mb-3 text-base font-semibold text-white">Branches ({branches.length})</h2>
        <div className="grid gap-3 sm:grid-cols-2">
          {branches.map((b) => (
            <div key={b.id} className="rounded-lg border border-slate-800 bg-[#0B1D30]/70 p-3">
              <p className="font-semibold text-white">{b.name} ({b.code})</p>
              <p className="text-xs text-slate-400">{b.city}, {b.country} • {b.timezone}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export function AuditLogsPage() {
  const { data: logs = [] } = useQuery({
    queryKey: ['audit-logs'],
    queryFn: async () => (await apiClient.get('/audit-logs')).data,
  });

  return (
    <div className="space-y-6">
      <PageHeader title="Audit Logs" description="Immutable security trail of user and system actions." />
      <div className="overflow-x-auto rounded-xl border border-slate-800/80 bg-[#102A43]/60">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-800 bg-[#0B1D30] text-xs uppercase text-slate-400">
            <tr>
              <th className="px-4 py-3">Timestamp</th>
              <th className="px-4 py-3">Action</th>
              <th className="px-4 py-3">Resource</th>
              <th className="px-4 py-3">IP</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {logs.map((l) => (
              <tr key={l.id}>
                <td className="px-4 py-2.5 font-mono text-xs text-slate-400">{new Date(l.created_at).toLocaleString()}</td>
                <td className="px-4 py-2.5 font-mono text-xs text-[#B7D96B]">{l.action}</td>
                <td className="px-4 py-2.5 text-slate-300">{l.resource_type}</td>
                <td className="px-4 py-2.5 font-mono text-xs text-slate-400">{l.ip_address || '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export function SettingsPage() {
  return (
    <div className="space-y-6">
      <PageHeader title="System Settings" description="Platform polling intervals, retention policies, and notification channels." />
      <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-6 text-sm text-slate-300 space-y-2">
        <p><span className="font-semibold text-white">Default Polling Interval:</span> 60 seconds</p>
        <p><span className="font-semibold text-white">Metrics Retention (TimescaleDB):</span> 90 days raw • 2 years aggregated</p>
        <p><span className="font-semibold text-white">Credential Encryption:</span> Fernet AES-128-CBC + HMAC-SHA256 at rest</p>
      </div>
    </div>
  );
}
