export function StatusBadge({ status }) {
  const map = {
    online: 'bg-[#B7D96B]/15 text-[#B7D96B] border-[#B7D96B]/30',
    active: 'bg-[#B7D96B]/15 text-[#B7D96B] border-[#B7D96B]/30',
    resolved: 'bg-[#B7D96B]/15 text-[#B7D96B] border-[#B7D96B]/30',
    closed: 'bg-slate-500/15 text-slate-400 border-slate-500/30',
    warning: 'bg-[#E7A23B]/15 text-[#E7A23B] border-[#E7A23B]/30',
    investigating: 'bg-[#E7A23B]/15 text-[#E7A23B] border-[#E7A23B]/30',
    acknowledged: 'bg-[#087F8C]/20 text-[#2dd4bf] border-[#087F8C]/40',
    critical: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
    open: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
    offline: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
    maintenance: 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30',
    unknown: 'bg-slate-500/15 text-slate-400 border-slate-500/30',
  };
  const key = (status || 'unknown').toLowerCase();
  const style = map[key] || map.unknown;
  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium capitalize ${style}`}>
      <span className="h-1.5 w-1.5 rounded-full bg-current" />
      {status || 'unknown'}
    </span>
  );
}

export function KpiCard({ title, value, subtitle, icon: Icon, accent = 'teal' }) {
  const accents = {
    teal: 'text-[#087F8C] bg-[#087F8C]/15 border-[#087F8C]/30',
    lime: 'text-[#B7D96B] bg-[#B7D96B]/15 border-[#B7D96B]/30',
    amber: 'text-[#E7A23B] bg-[#E7A23B]/15 border-[#E7A23B]/30',
    rose: 'text-rose-400 bg-rose-500/15 border-rose-500/30',
  };
  return (
    <div className="rounded-xl border border-slate-800/80 bg-[#102A43]/70 p-4 shadow-sm backdrop-blur-sm transition hover:border-[#087F8C]/50">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs font-medium uppercase tracking-wider text-slate-400">{title}</p>
          <p className="mt-1.5 text-2xl font-bold text-white">{value}</p>
          {subtitle && <p className="mt-1 text-xs text-slate-400">{subtitle}</p>}
        </div>
        {Icon && (
          <div className={`rounded-lg border p-2.5 ${accents[accent] || accents.teal}`}>
            <Icon className="h-5 w-5" />
          </div>
        )}
      </div>
    </div>
  );
}

export function PageHeader({ title, description, actions }) {
  return (
    <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-white">{title}</h1>
        {description && <p className="mt-1 text-sm text-slate-400">{description}</p>}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2">{actions}</div>}
    </div>
  );
}
