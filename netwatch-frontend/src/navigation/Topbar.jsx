import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Bell, LogOut, Menu, Moon, Search, Sun, User as UserIcon } from 'lucide-react';
import { useSidebarStore } from '../stores/sidebarStore';
import { useThemeStore } from '../stores/themeStore';
import { useAuthStore } from '../stores/authStore';

export function Topbar({ activeAlertsCount = 0 }) {
  const navigate = useNavigate();
  const setMobileOpen = useSidebarStore((s) => s.setMobileOpen);
  const { theme, toggleTheme } = useThemeStore();
  const { user, logout } = useAuthStore();
  const [search, setSearch] = useState('');

  const handleSearch = (e) => {
    e.preventDefault();
    if (search.trim()) {
      navigate(`/devices?search=${encodeURIComponent(search.trim())}`);
    }
  };

  return (
    <header className="flex h-16 shrink-0 items-center justify-between border-b border-slate-800/80 bg-[#0B1D30]/90 px-4 backdrop-blur-md sm:px-6">
      <div className="flex items-center gap-3">
        <button
          onClick={() => setMobileOpen(true)}
          className="rounded-lg p-2 text-slate-400 hover:bg-slate-800 hover:text-white lg:hidden"
        >
          <Menu className="h-5 w-5" />
        </button>

        <form onSubmit={handleSearch} className="relative hidden sm:block">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search devices, IPs, hostnames..."
            className="w-64 rounded-lg border border-slate-700/80 bg-[#102A43]/70 py-1.5 pl-9 pr-3 text-sm text-slate-100 placeholder-slate-400 focus:border-[#087F8C] focus:outline-none md:w-80"
          />
        </form>
      </div>

      <div className="flex items-center gap-2 sm:gap-3">
        <button
          onClick={toggleTheme}
          className="rounded-lg border border-slate-700/80 bg-[#102A43]/60 p-2 text-slate-300 hover:border-[#087F8C] hover:text-white"
          title="Toggle Theme"
        >
          {theme === 'dark' ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
        </button>

        <button
          onClick={() => navigate('/alerts')}
          className="relative rounded-lg border border-slate-700/80 bg-[#102A43]/60 p-2 text-slate-300 hover:border-[#087F8C] hover:text-white"
          title="Alerts"
        >
          <Bell className="h-4 w-4" />
          {activeAlertsCount > 0 && (
            <span className="absolute -right-1 -top-1 flex h-4 min-w-4 items-center justify-center rounded-full bg-[#E7A23B] px-1 text-[10px] font-bold text-slate-950">
              {activeAlertsCount}
            </span>
          )}
        </button>

        <div className="flex items-center gap-2.5 rounded-lg border border-slate-800 bg-[#102A43]/50 px-3 py-1.5">
          <div className="flex h-7 w-7 items-center justify-center rounded-full bg-[#087F8C] text-xs font-bold text-white">
            <UserIcon className="h-4 w-4" />
          </div>
          <div className="hidden text-left sm:block">
            <p className="text-xs font-semibold text-white">{user?.full_name || 'User'}</p>
            <p className="text-[10px] text-[#B7D96B]">{user?.role?.name || 'Member'}</p>
          </div>
        </div>

        <button
          onClick={() => {
            logout();
            navigate('/login');
          }}
          className="rounded-lg border border-slate-700/80 bg-[#102A43]/60 p-2 text-slate-300 hover:border-rose-500/60 hover:text-rose-400"
          title="Sign Out"
        >
          <LogOut className="h-4 w-4" />
        </button>
      </div>
    </header>
  );
}
