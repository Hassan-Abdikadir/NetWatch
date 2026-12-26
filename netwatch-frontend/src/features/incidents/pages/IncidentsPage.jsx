import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Plus } from 'lucide-react';
import { toast } from 'sonner';
import { PageHeader, StatusBadge } from '../../../components/common/PageHeader';
import { apiClient } from '../../../services/api/axios';

export function IncidentsPage() {
  const [showAdd, setShowAdd] = useState(false);
  const [form, setForm] = useState({ title: '', description: '', severity: 'critical' });
  const queryClient = useQueryClient();

  const { data: incidents = [] } = useQuery({
    queryKey: ['incidents'],
    queryFn: async () => (await apiClient.get('/incidents')).data,
  });

  const createMutation = useMutation({
    mutationFn: async (payload) => (await apiClient.post('/incidents', payload)).data,
    onSuccess: () => {
      toast.success('Incident created');
      setShowAdd(false);
      setForm({ title: '', description: '', severity: 'critical' });
      queryClient.invalidateQueries({ queryKey: ['incidents'] });
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
    },
  });

  const updateStatusMutation = useMutation({
    mutationFn: async ({ id, status }) => (await apiClient.patch(`/incidents/${id}`, { status })).data,
    onSuccess: () => {
      toast.success('Incident status updated');
      queryClient.invalidateQueries({ queryKey: ['incidents'] });
      queryClient.invalidateQueries({ queryKey: ['dashboard'] });
    },
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title="Incident Management"
        description="Track network outages, root-cause investigations, and resolution timelines."
        actions={
          <button
            onClick={() => setShowAdd(true)}
            className="inline-flex items-center gap-2 rounded-lg bg-[#087F8C] px-4 py-2 text-sm font-medium text-white hover:bg-[#0a96a5]"
          >
            <Plus className="h-4 w-4" /> Declare Incident
          </button>
        }
      />

      <div className="space-y-4">
        {incidents.map((inc) => (
          <div key={inc.id} className="rounded-xl border border-slate-800/80 bg-[#102A43]/60 p-5">
            <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-mono text-xs font-bold text-[#B7D96B]">{inc.incident_number}</span>
                  <StatusBadge status={inc.severity} />
                  <StatusBadge status={inc.status} />
                </div>
                <h3 className="mt-1 text-base font-semibold text-white">{inc.title}</h3>
                {inc.description && <p className="mt-1 text-xs text-slate-400">{inc.description}</p>}
              </div>
              <div className="flex items-center gap-2">
                {['open', 'investigating', 'resolved', 'closed'].map((st) => (
                  <button
                    key={st}
                    onClick={() => updateStatusMutation.mutate({ id: inc.id, status: st })}
                    className={`rounded-md px-2.5 py-1 text-xs capitalize ${
                      inc.status === st ? 'bg-[#087F8C] text-white' : 'bg-[#0B1D30] text-slate-400 hover:text-white'
                    }`}
                  >
                    {st}
                  </button>
                ))}
              </div>
            </div>
            {inc.timeline?.length > 0 && (
              <div className="mt-3 border-t border-slate-800 pt-3">
                <p className="mb-1.5 text-[11px] font-semibold uppercase text-slate-400">Timeline</p>
                <div className="space-y-1">
                  {inc.timeline.map((t) => (
                    <p key={t.id} className="text-xs text-slate-300">
                      <span className="text-slate-500">{new Date(t.created_at).toLocaleTimeString()}</span> — {t.note}
                    </p>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

      {showAdd && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4">
          <div className="w-full max-w-md rounded-xl border border-slate-700 bg-[#0B1D30] p-6">
            <h2 className="mb-4 text-lg font-bold text-white">Declare Incident</h2>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                createMutation.mutate(form);
              }}
              className="space-y-3"
            >
              <input
                required
                placeholder="Incident Title"
                value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
                className="w-full rounded-lg border border-slate-700 bg-[#102A43] px-3 py-2 text-sm text-white"
              />
              <textarea
                placeholder="Description / Impact"
                rows={3}
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
                className="w-full rounded-lg border border-slate-700 bg-[#102A43] px-3 py-2 text-sm text-white"
              />
              <select
                value={form.severity}
                onChange={(e) => setForm({ ...form, severity: e.target.value })}
                className="w-full rounded-lg border border-slate-700 bg-[#102A43] px-3 py-2 text-sm text-white"
              >
                <option value="warning">Warning</option>
                <option value="critical">Critical</option>
              </select>
              <div className="flex justify-end gap-2 pt-2">
                <button type="button" onClick={() => setShowAdd(false)} className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300">Cancel</button>
                <button type="submit" className="rounded-lg bg-[#087F8C] px-4 py-2 text-sm font-medium text-white">Create</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
