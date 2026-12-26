import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Lock, Mail, Shield } from 'lucide-react';
import { toast } from 'sonner';
import { apiClient } from '../../../services/api/axios';
import { useAuthStore } from '../../../stores/authStore';

export function LoginPage() {
  const navigate = useNavigate();
  const setAuth = useAuthStore((s) => s.setAuth);
  const [email, setEmail] = useState('admin@netwatch.io');
  const [password, setPassword] = useState('NetWatch@2026');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await apiClient.post('/auth/login', { email, password });
      setAuth(res.data);
      toast.success(`Welcome back, ${res.data.user.full_name}`);
      navigate('/dashboard');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-[#07111c] via-[#102A43] to-[#083344] p-4">
      <div className="w-full max-w-md rounded-2xl border border-slate-700/60 bg-[#0B1D30]/90 p-8 shadow-2xl backdrop-blur-xl">
        <div className="mb-6 flex flex-col items-center text-center">
          <img
            src="/logo.png"
            alt="NetWatch Global Security"
            className="mb-3 h-20 w-auto rounded-xl bg-white/95 p-2 shadow-md"
          />
          <h1 className="text-xl font-bold text-white">Sign in to NetWatch</h1>
          <p className="mt-1 text-xs text-slate-400">
            Enterprise Network Monitoring & Infrastructure Management
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="mb-1.5 block text-xs font-medium text-slate-300">Work Email</label>
            <div className="relative">
              <Mail className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full rounded-lg border border-slate-700 bg-[#102A43]/70 py-2.5 pl-10 pr-3 text-sm text-white focus:border-[#087F8C] focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-medium text-slate-300">Password</label>
            <div className="relative">
              <Lock className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full rounded-lg border border-slate-700 bg-[#102A43]/70 py-2.5 pl-10 pr-3 text-sm text-white focus:border-[#087F8C] focus:outline-none"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="flex w-full items-center justify-center gap-2 rounded-lg bg-[#087F8C] py-2.5 text-sm font-semibold text-white transition hover:bg-[#0a96a5] disabled:opacity-60"
          >
            <Shield className="h-4 w-4" />
            {loading ? 'Authenticating...' : 'Sign In'}
          </button>
        </form>

        <div className="mt-3 flex justify-end">
          <Link to="/forgot-password" className="text-xs text-[#2dd4bf] hover:underline">
            Forgot password?
          </Link>
        </div>

        <div className="mt-4 rounded-lg border border-slate-800 bg-[#102A43]/40 p-3 text-xs text-slate-400">
          <p className="font-semibold text-slate-300">Demo Accounts:</p>
          <p>Org Admin: <span className="text-[#B7D96B]">admin@netwatch.io</span> / NetWatch@2026</p>
          <p>Super Admin: <span className="text-[#B7D96B]">superadmin@netwatch.io</span> / NetWatch@2026</p>
        </div>

        <p className="mt-5 text-center text-xs text-slate-400">
          New organization?{' '}
          <Link to="/register" className="font-medium text-[#B7D96B] hover:underline">
            Create Enterprise Workspace
          </Link>
        </p>
      </div>
    </div>
  );
}
