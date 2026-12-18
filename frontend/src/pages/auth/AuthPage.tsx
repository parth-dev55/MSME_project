import { FormEvent, useState } from 'react';
import { Activity } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { useQueryClient } from '@tanstack/react-query';
import { setAuthToken } from '@/services/api/httpClient';
import { httpClient } from '@/services/api/httpClient';
import { postDemoLogin } from '@/services/endpoints/msmeApi';
import { AuthResponse } from '@/types/api';

export function AuthPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const endpoint = mode === 'login' ? '/auth/login' : '/auth/register';
      const payload =
        mode === 'login' ? { email, password } : { fullName, email, password };
      const { data } = await httpClient.post<AuthResponse>(endpoint, payload);
      setAuthToken(data.accessToken);
      await queryClient.invalidateQueries();
      navigate('/dashboard');
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { message?: string } } })
        ?.response?.data?.message;
      setError(msg ?? 'Authentication failed. Check credentials or start backend.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDemoEntry = async () => {
    setError(null);
    setSubmitting(true);
    try {
      const auth = await postDemoLogin();
      setAuthToken(auth.accessToken);
      await queryClient.invalidateQueries();
      navigate('/dashboard');
    } catch {
      navigate('/dashboard');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-50 p-6">
      <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-600 text-white">
            <Activity className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-slate-900">MSME Pulse</h1>
            <p className="text-xs text-slate-500">
              AI-Powered MSME Financial Intelligence
            </p>
          </div>
        </div>

        <div className="mt-6 grid grid-cols-2 rounded-lg border border-slate-200 bg-slate-50 p-1">
          <button
            type="button"
            onClick={() => setMode('login')}
            className={`rounded-md py-1.5 text-xs font-medium ${
              mode === 'login' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'
            }`}
          >
            Sign In
          </button>
          <button
            type="button"
            onClick={() => setMode('register')}
            className={`rounded-md py-1.5 text-xs font-medium ${
              mode === 'register' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'
            }`}
          >
            Create Account
          </button>
        </div>

        <form onSubmit={(e) => void handleSubmit(e)} className="mt-5 space-y-4">
          {mode === 'register' && (
            <label className="block text-xs font-medium text-slate-700">
              Full Name
              <input
                type="text"
                required
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
                placeholder="Rahul Sharma"
              />
            </label>
          )}
          <label className="block text-xs font-medium text-slate-700">
            Email
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
              placeholder="owner@business.in"
            />
          </label>
          <label className="block text-xs font-medium text-slate-700">
            Password
            <input
              type="password"
              required
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
              placeholder="Minimum 8 characters"
            />
          </label>

          {error && (
            <div className="rounded-lg bg-rose-50 px-3 py-2 text-xs text-rose-700">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-lg bg-blue-600 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
          >
            {mode === 'login' ? 'Sign In' : 'Register'}
          </button>
        </form>

        <div className="mt-5 border-t border-slate-100 pt-5 text-center">
          <button
            type="button"
            disabled={submitting}
            onClick={() => void handleDemoEntry()}
            className="w-full rounded-lg border border-slate-200 bg-white py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            Continue in Synthetic Demo Mode
          </button>
          <p className="mt-2 text-[11px] text-slate-400">
            Prototype readiness scores are indicative only, not official credit
            scores.
          </p>
        </div>
      </div>
    </main>
  );
}
