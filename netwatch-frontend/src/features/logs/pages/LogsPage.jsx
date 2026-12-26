import { useQuery } from '@tanstack/react-query';
import { PageHeader, StatusBadge } from '../../../components/common/PageHeader';
import { apiClient } from '../../../services/api/axios';

export function LogsPage() {
  const { data: logs = [] } = useQuery({
    queryKey: ['logs'],
    queryFn: async () => (await apiClient.get('/logs')).data,
  });

  return (
    <div className="space-y-6">
      <PageHeader title="System & Network Logs" description="Syslog, SNMP traps, and device state transition events." />
      <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-800 bg-[#0B1D30] text-xs uppercase text-slate-400">
            <tr>
              <th className="px-4 py-3">Time</th>
              <th className="px-4 py-3">Source</th>
              <th className="px-4 py-3">Severity</th>
              <th className="px-4 py-3">Message</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {logs.map((l) => (
              <tr key={l.id}>
                <td className="px-4 py-2.5 font-mono text-xs text-slate-400">{new Date(l.time).toLocaleString()}</td>
                <td className="px-4 py-2.5 uppercase text-xs text-[#2dd4bf]">{l.source}</td>
                <td className="px-4 py-2.5"><StatusBadge status={l.severity} /></td>
                <td className="px-4 py-2.5 text-slate-200">{l.message}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
