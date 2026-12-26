import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Check, CheckCircle2, Plus } from 'lucide-react';
import { toast } from 'sonner';
import { PageHeader, StatusBadge } from '../../../components/common/PageHeader';
import { apiClient } from '../../../services/api/axios';

export function AlertsPage() {
  const [statusFilter, setStatusFilter] = useState('');
  const [showRule, setShowRule] = useState(false);
  const [ruleForm, setRuleForm] = useState({
    name: '',
    metric_type: 'cpu_percent',
    condition_op: '>',
    threshold_value: 85,
    severity: 'warning',
  });
  const queryClient = useQueryClient();

  const { data: alerts = [] } = useQuery({
    queryKey: ['alerts', statusFilter],
    queryFn: async () => {
      const params = statusFilter ? { status: statusFilter } : {};
      return (await apiClient.get('/alerts', { params })).data;
    },
  });

  const { data: rules = [] } = useQuery({
    queryKey: ['alert-rules'],
    queryFn: async () => (await apiClient.get('/alerts/rules')).data,
  });

  const ackMutation = useMutation({
    mutationFn: async (id) => (await apiClient.post(`/alerts/${id}/acknowledge`)).data,
    onSuccess: () => {
      toast.success('Alert acknowledged');
      queryClient.invalidateQueries({ queryKey: ['alerts'] });
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
    },
  });

  const resolveMutation = useMutation({
    mutationFn: async (id) => (await apiClient.post(`/alerts/${id}/resolve`)).data,
    onSuccess: () => {
      toast.success('Alert resolved');
      queryClient.invalidateQueries({ queryKey: ['alerts'] });
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
    },
  });

  const createRuleMutation = useMutation({
    mutationFn: async (payload) => (await apiClient.post('/alerts/rules', payload)).data,
    onSuccess: () => {
      toast.success('Alert rule created');
      setShowRule(false);
      queryClient.invalidateQueries({ queryKey: ['alert-rules'] });
    },
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title="Alerts & Threshold Rules"
        description="Monitor active threshold violations, acknowledge, and resolve alerts."
        actions={
          <button
            onClick={() => setShowRule(true)}
            className="inline-flex items-center gap-2 rounded-lg bg-[#087F8C] px-4 py-2 text-sm font-medium text-white hover:bg-[#0a96a5]"
          >
            <Plus className="h-4 w-4" /> New Alert Rule
          </button>
        }
      />

      <div className="flex gap-2">
        {['', 'open', 'acknowledged', 'resolved'].map((st) => (
          <button
            key={st || 'all'}
            onClick={() => setStatusFilter(st)}
            className={`rounded-lg px-3 py-1.5 text-xs font-medium capitalize ${
              statusFilter === st ? 'bg-[#087F8C] text-white' : 'bg-[#102A43] text-slate-300 hover:text-white'
            }`}
          >
            {st || 'All Alerts'}
          </button>
        ))}
      </div>

      <div className="space-y-3">
        {alerts.map((a) => (
          <div key={a.id} className="flex flex-col justify-between gap-3 rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-4 sm:flex-row sm:items-center">
            <div>
              <div className="flex items-center gap-2">
                <StatusBadge status={a.severity} />
                <StatusBadge status={a.status} />
                <h3 className="font-semibold text-white">{a.title}</h3>
              </div>
              <p className="mt-1 text-xs text-slate-400">{a.message} • {new Date(a.triggered_at).toLocaleString()}</p>
            </div>
            <div className="flex items-center gap-2">
              {a.status === 'open' && (
                <button
                  onClick={() => ackMutation.mutate(a.id)}
                  className="inline-flex items-center gap-1 rounded-lg border border-[#087F8C]/50 px-3 py-1.5 text-xs font-medium text-[#2dd4bf] hover:bg-[#087F8C]/20"
                >
                  <Check className="h-3.5 w-3.5" /> Acknowledge
                </button>
              )}
              {a.status !== 'resolved' && (
                <button
                  onClick={() => resolveMutation.mutate(a.id)}
                  className="inline-flex items-center gap-1 rounded-lg bg-[#B7D96B]/20 px-3 py-1.5 text-xs font-medium text-[#B7D96B] hover:bg-[#B7D96B]/30"
                >
                  <CheckCircle2 className="h-3.5 w-3.5" /> Resolve
                </button>
              )}
            </div>
          </div>
        ))}
        {alerts.length === 0 && (
          <div className="rounded-xl border border-slate-800 bg-[#102A43]/40 p-8 text-center text-sm text-slate-400">
            No alerts matching filter.
          </div>
        )}
      </div>

      <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-5">
        <h2 className="mb-3 text-base font-semibold text-white">Configured Alert Rules ({rules.length})</h2>
        <div className="grid gap-3 sm:grid-cols-2">
          {rules.map((r) => (
            <div key={r.id} className="flex items-center justify-between rounded-lg border border-slate-800 bg-[#0B1D30]/70 p-3">
              <div>
                <p className="text-sm font-medium text-white">{r.name}</p>
                <p className="font-mono text-xs text-slate-400">{r.metric_type} {r.condition_op} {r.threshold_value}</p>
              </div>
              <StatusBadge status={r.severity} />
            </div>
          ))}
        </div>
      </div>

      {showRule && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4">
          <div className="w-full max-w-md rounded-xl border border-slate-700 bg-[#0B1D30] p-6">
            <h2 className="mb-4 text-lg font-bold text-white">Create Alert Rule</h2>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                createRuleMutation.mutate({ ...ruleForm, threshold_value: Number(ruleForm.threshold_value) });
              }}
              className="space-y-3"
            >
              <input
                required
                placeholder="Rule Name"
                value={ruleForm.name}
                onChange={(e) => setRuleForm({ ...ruleForm, name: e.target.value })}
                className="w-full rounded-lg border border-slate-700 bg-[#102A43] px-3 py-2 text-sm text-white"
              />
              <select
                value={ruleForm.metric_type}
                onChange={(e) => setRuleForm({ ...ruleForm, metric_type: e.target.value })}
                className="w-full rounded-lg border border-slate-700 bg-[#102A43] px-3 py-2 text-sm text-white"
              >
                <option value="cpu_percent">CPU %</option>
                <option value="memory_percent">Memory %</option>
                <option value="latency_ms">Latency ms</option>
                <option value="packet_loss_percent">Packet Loss %</option>
              </select>
              <div className="grid grid-cols-2 gap-2">
                <select
                  value={ruleForm.condition_op}
                  onChange={(e) => setRuleForm({ ...ruleForm, condition_op: e.target.value })}
                  className="rounded-lg border border-slate-700 bg-[#102A43] px-3 py-2 text-sm text-white"
                >
                  <option value=">">&gt;</option>
                  <option value=">=">&gt;=</option>
                  <option value="<">&lt;</option>
                </select>
                <input
                  type="number"
                  required
                  value={ruleForm.threshold_value}
                  onChange={(e) => setRuleForm({ ...ruleForm, threshold_value: e.target.value })}
                  className="rounded-lg border border-slate-700 bg-[#102A43] px-3 py-2 text-sm text-white"
                />
              </div>
              <select
                value={ruleForm.severity}
                onChange={(e) => setRuleForm({ ...ruleForm, severity: e.target.value })}
                className="w-full rounded-lg border border-slate-700 bg-[#102A43] px-3 py-2 text-sm text-white"
              >
                <option value="info">Info</option>
                <option value="warning">Warning</option>
                <option value="critical">Critical</option>
              </select>
              <div className="flex justify-end gap-2 pt-2">
                <button type="button" onClick={() => setShowRule(false)} className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300">Cancel</button>
                <button type="submit" className="rounded-lg bg-[#087F8C] px-4 py-2 text-sm font-medium text-white">Create Rule</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
