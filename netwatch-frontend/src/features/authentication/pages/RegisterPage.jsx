import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { toast } from 'sonner';
import { apiClient } from '../../../services/api/axios';
import { useAuthStore } from '../../../stores/authStore';

export function RegisterPage() {
  const navigate = useNavigate();
  const setAuth = useAuthStore((s) => s.setAuth);
  const [form, setForm] = useState({
    full_name: '',
    organization_name: '',
    email: '',
    password: '',
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await apiClient.post('/auth/register', form);
      setAuth(res.data);
      toast.success('Organization workspace created!');
      navigate('/dashboard');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-[#07111c] via-[#102A43] to-[#083344] p-4">
      <div className="w-full max-w-md rounded-2xl border border-slate-700/60 bg-[#0B1D30]/90 p-8 shadow-2xl">
        <div className="mb-6 flex flex-col items-center text-center">
          <img src="/logo.png" alt="NetWatch" className="mb-3 h-16 w-auto rounded-xl bg-white/95 p-2" />
          <h1 className="text-xl font-bold text-white">Create NetWatch Workspace</h1>
        </div>
        <form onSubmit={handleSubmit} className="space-y-3.5">
          <input
            type="text"
            required
            placeholder="Full Name"
            value={form.full_name}
            onChange={(e) => setForm({ ...form, full_name: e.target.value })}
            className="w-full rounded-lg border border-slate-700 bg-[#102A43]/70 px-3 py-2.5 text-sm text-white focus:border-[#087F8C] focus:outline-none"
          />
          <input
            type="text"
            required
            placeholder="Organization Name"
            value={form.organization_name}
            onChange={(e) => setForm({ ...form, organization_name: e.target.value })}
            className="w-full rounded-lg border border-slate-700 bg-[#102A43]/70 px-3 py-2.5 text-sm text-white focus:border-[#087F8C] focus:outline-none"
          />
          <input
            type="email"
            required
            placeholder="Work Email"
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
            className="w-full rounded-lg border border-slate-700 bg-[#102A43]/70 px-3 py-2.5 text-sm text-white focus:border-[#087F8C] focus:outline-none"
          />
          <input
            type="password"
            required
            minLength={8}
            placeholder="Password (min 8 chars)"
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
            className="w-full rounded-lg border border-slate-700 bg-[#102A43]/70 px-3 py-2.5 text-sm text-white focus:border-[#087F8C] focus:outline-none"
          />
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg bg-[#087F8C] py-2.5 text-sm font-semibold text-white hover:bg-[#0a96a5] disabled:opacity-60"
          >
            {loading ? 'Creating...' : 'Create Workspace'}
          </button>
        </form>
        <p className="mt-4 text-center text-xs text-slate-400">
          Already have an account?{' '}
          <Link to="/login" className="text-[#B7D96B] hover:underline">Sign In</Link>
        </p>
      </div>
    </div>
  );
}
