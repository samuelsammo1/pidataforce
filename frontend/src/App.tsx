import React, { useState } from 'react';
import { Dashboard } from './pages/Dashboard';
import { PiService } from './services/pi';
import { logout, verifyPiLogin } from './api/client';

export const App: React.FC = () => {
  const [piService] = useState(() => new PiService());
  const [username, setUsername] = useState<string | null>(null);
  const [authenticated, setAuthenticated] = useState(
    () => Boolean(localStorage.getItem('access_token'))
  );
  const [isSigningIn, setIsSigningIn] = useState(false);
  const [authError, setAuthError] = useState<string | null>(null);

  const handlePiLogin = async () => {
    setIsSigningIn(true);
    setAuthError(null);
    try {
      const piAuth = await piService.authenticate(['username']);
      const backendUser = await verifyPiLogin(piAuth.accessToken);
      setUsername(backendUser.username || piAuth.user.username);
      setAuthenticated(true);
    } catch (error) {
      console.error('Pi authentication failed:', error);
      setAuthError(
        error instanceof Error
          ? error.message
          : 'Pi authentication failed. Open this app in Pi Browser and try again.'
      );
    } finally {
      setIsSigningIn(false);
    }
  };

  const handleLogout = () => {
    logout();
    setAuthenticated(false);
    setUsername(null);
    setAuthError(null);
  };

  if (authenticated) {
    return (
      <div>
        <div className="flex items-center justify-end border-b border-violet-200/10 bg-[#170f21] px-5 py-2">
          <button type="button" onClick={handleLogout} className="rounded-lg px-3 py-2 text-sm font-medium text-violet-100 hover:bg-violet-900/40">
            Sign out
          </button>
        </div>
        <Dashboard username={username} />
      </div>
    );
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-950 px-5 py-10">
      <div className="w-full max-w-md rounded-3xl bg-white p-8 shadow-2xl">
        <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-violet-700 text-2xl font-bold text-white">π</div>
        <h1 className="mt-6 text-center text-2xl font-bold tracking-tight text-slate-900">Welcome to PiDataForce</h1>
        <p className="mt-2 text-center text-sm leading-6 text-slate-500">A human-powered data marketplace for AI training, labeling, and validation.</p>
        <button type="button" onClick={handlePiLogin} disabled={isSigningIn}
          className="mt-7 w-full rounded-xl bg-violet-700 px-5 py-3.5 font-semibold text-white transition hover:bg-violet-800 disabled:cursor-not-allowed disabled:opacity-60">
          {isSigningIn ? 'Connecting to Pi...' : 'Sign in with Pi'}
        </button>
        {authError && <p role="alert" className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{authError}</p>}
        <p className="mt-4 text-center text-xs text-slate-400">Open in Pi Browser. Pi payments and payouts are currently disabled.</p>
      </div>
    </div>
  );
};

export default App;
