import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Mail } from 'lucide-react';
import { toast } from 'sonner';
import { apiClient } from '../../../services/api/axios';

export function ForgotPasswordPage() {
  const [email, setEmail] = useState('');
  const [devToken, setDevToken] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await apiClient.post('/auth/forgot-password', { email });
      toast.success(res.data.message);
      if (res.data?.data?.dev_reset_token) {
        setDevToken(res.data.data.dev_reset_token);
      }
    } catch {
      toast.error('Request failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-[#07111c] via-[#102A43] to-[#083344] p-4">
      <div className="w-full max-w-md rounded-2xl border border-slate-700/60 bg-[#0B1D30]/90 p-8 shadow-2xl">
        <div className="mb-6 flex flex-col items-center text-center">
          <img src="/logo.png" alt="NetWatch" className="mb-3 h-16 w-auto rounded-xl bg-white/95 p-2" />
          <h1 className="text-xl font-bold text-white">Reset Your Password</h1>
          <p className="mt-1 text-xs text-slate-400">Enter your work email to receive a reset token.</p>
        </div>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="relative">
            <Mail className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <input
              type="email"
              required
              placeholder="Work Email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-lg border border-slate-700 bg-[#102A43]/70 py-2.5 pl-10 pr-3 text-sm text-white"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg bg-[#087F8C] py-2.5 text-sm font-semibold text-white hover:bg-[#0a96a5]"
          >
            {loading ? 'Sending...' : 'Request Reset Link'}
          </button>
        </form>
        {devToken && (
          <div className="mt-4 rounded-lg border border-[#087F8C]/50 bg-[#102A43] p-3 text-xs text-slate-300">
            <p className="font-semibold text-[#B7D96B]">Dev Reset Token:</p>
            <p className="mt-1 break-all font-mono">{devToken}</p>
            <Link to={`/reset-password?token=${devToken}`} className="mt-2 inline-block text-[#2dd4bf] underline">
              Proceed to Reset Password →
            </Link>
          </div>
        )}
        <p className="mt-4 text-center text-xs text-slate-400">
          <Link to="/login" className="text-[#B7D96B] hover:underline">Back to Sign In</Link>
        </p>
      </div>
    </div>
  );
}
