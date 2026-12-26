import { NavLink } from 'react-router-dom';
import { ChevronLeft, ChevronRight, X } from 'lucide-react';
import { navigationSections } from './navigationConfig';
import { useSidebarStore } from '../stores/sidebarStore';
import { useAuthStore } from '../stores/authStore';

export function Sidebar({ activeAlertsCount = 0 }) {
  const { collapsed, toggleCollapsed, mobileOpen, setMobileOpen } = useSidebarStore();
  const hasPermission = useAuthStore((s) => s.hasPermission);

  const navContent = (
    <div className="flex h-full flex-col border-r border-slate-800/80 bg-[#0B1D30]">
      <div className="flex h-16 items-center justify-between border-b border-slate-800/80 px-4">
        <div className="flex items-center gap-2.5 overflow-hidden">
          <img
            src="/logo.png"
            alt="NetWatch"
            className="h-9 w-9 shrink-0 rounded-lg bg-white/95 object-contain p-0.5"
          />
          {!collapsed && (
            <div className="leading-tight">
              <span className="block text-base font-bold tracking-wide text-white">NETWATCH</span>
              <span className="block text-[10px] font-medium uppercase tracking-widest text-[#B7D96B]">
                Enterprise NOC
              </span>
            </div>
          )}
        </div>
        <button
          onClick={toggleCollapsed}
          className="hidden rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white lg:block"
          title="Toggle Sidebar"
        >
          {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
        </button>
        <button
          onClick={() => setMobileOpen(false)}
          className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white lg:hidden"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      <nav className="flex-1 space-y-5 overflow-y-auto px-3 py-4">
        {navigationSections.map((section) => {
          const visibleItems = section.items.filter((i) => hasPermission(i.perm));
          if (visibleItems.length === 0) return null;
          return (
            <div key={section.title}>
              {!collapsed && (
                <p className="mb-2 px-2.5 text-[11px] font-semibold tracking-wider text-slate-500">
                  {section.title}
                </p>
              )}
              <div className="space-y-1">
                {visibleItems.map((item) => {
                  const Icon = item.icon;
                  return (
                    <NavLink
                      key={item.path}
                      to={item.path}
                      onClick={() => setMobileOpen(false)}
                      className={({ isActive }) =>
                        `flex items-center justify-between rounded-lg px-2.5 py-2 text-sm font-medium transition ${
                          isActive
                            ? 'bg-[#087F8C] text-white shadow-sm'
                            : 'text-slate-300 hover:bg-[#102A43] hover:text-white'
                        }`
                      }
                      title={collapsed ? item.label : undefined}
                    >
                      <div className="flex items-center gap-3">
                        <Icon className="h-4 w-4 shrink-0" />
                        {!collapsed && <span>{item.label}</span>}
                      </div>
                      {!collapsed && item.label === 'Alerts' && activeAlertsCount > 0 && (
                        <span className="rounded-full bg-[#E7A23B] px-2 py-0.5 text-[10px] font-bold text-slate-950">
                          {activeAlertsCount}
                        </span>
                      )}
                    </NavLink>
                  );
                })}
              </div>
            </div>
          );
        })}
      </nav>
    </div>
  );

  return (
    <>
      <aside
        className={`hidden shrink-0 transition-all duration-200 lg:block ${
          collapsed ? 'w-20' : 'w-64'
        }`}
      >
        {navContent}
      </aside>

      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="fixed inset-0 bg-black/60" onClick={() => setMobileOpen(false)} />
          <div className="relative z-10 w-64">{navContent}</div>
        </div>
      )}
    </>
  );
}
