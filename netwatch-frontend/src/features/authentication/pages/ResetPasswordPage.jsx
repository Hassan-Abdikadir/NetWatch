import { useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { toast } from 'sonner';
import { apiClient } from '../../../services/api/axios';

export function ResetPasswordPage() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const [token, setToken] = useState(params.get('token') || '');
  const [newPassword, setNewPassword] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await apiClient.post('/auth/reset-password', { token, new_password: newPassword });
      toast.success('Password reset successfully');
      navigate('/login');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Invalid or expired token');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-[#07111c] via-[#102A43] to-[#083344] p-4">
      <div className="w-full max-w-md rounded-2xl border border-slate-700/60 bg-[#0B1D30]/90 p-8 shadow-2xl">
        <h1 className="mb-4 text-center text-xl font-bold text-white">Set New Password</h1>
        <form onSubmit={handleSubmit} className="space-y-4">
          <input
            required
            placeholder="Reset Token"
            value={token}
            onChange={(e) => setToken(e.target.value)}
            className="w-full rounded-lg border border-slate-700 bg-[#102A43]/70 px-3 py-2.5 font-mono text-sm text-white"
          />
          <input
            type="password"
            required
            minLength={8}
            placeholder="New Password (min 8 chars)"
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            className="w-full rounded-lg border border-slate-700 bg-[#102A43]/70 px-3 py-2.5 text-sm text-white"
          />
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg bg-[#087F8C] py-2.5 text-sm font-semibold text-white hover:bg-[#0a96a5]"
          >
            {loading ? 'Updating...' : 'Update Password'}
          </button>
        </form>
        <p className="mt-4 text-center text-xs text-slate-400">
          <Link to="/login" className="text-[#B7D96B] hover:underline">Back to Sign In</Link>
        </p>
      </div>
    </div>
  );
}
