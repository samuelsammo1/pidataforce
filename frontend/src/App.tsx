import React, { useState } from 'react';
import { Rewards } from './pages/Rewards';
import { PiService } from './services/pi';
import { logout, verifyPiLogin } from './api/client';

export const App: React.FC = () => {
  const [rewards] = useState([
    {
      id: 'reward-1',
      title: 'Data Labeling Reward',
      description: 'Complete data labeling tasks to earn Pi Network rewards.',
      amount: 3.14,
      status: 'pending' as const,
      created_at: new Date().toISOString(),
    },
    {
      id: 'reward-2',
      title: 'Data Validation Task',
      description: 'Validate dataset entries for high quality machine learning models.',
      amount: 5.0,
      status: 'pending' as const,
      created_at: new Date().toISOString(),
    },
  ]);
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

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <header className="max-w-7xl mx-auto mb-8">
        <h1 className="text-3xl font-bold text-gray-900">PiDataForce Marketplace</h1>
        <p className="text-gray-600">Earn Pi Network tokens by completing data engineering tasks</p>
        <div className="mt-5">
          {authenticated ? (
            <div className="flex flex-wrap items-center gap-3">
              <span className="text-sm text-green-700">
                Pi account authenticated{username ? ` as @${username}` : ''}.
              </span>
              <button type="button" onClick={handleLogout} className="rounded bg-gray-200 px-4 py-2 text-sm">
                Sign out
              </button>
            </div>
          ) : (
            <button
              type="button"
              onClick={handlePiLogin}
              disabled={isSigningIn}
              className="rounded bg-[#6b4eff] px-5 py-3 font-semibold text-white disabled:cursor-not-allowed disabled:opacity-60"
            >
              {isSigningIn ? 'Connecting to Pi...' : 'Sign in with Pi'}
            </button>
          )}
          {authError && (
            <p role="alert" className="mt-3 max-w-2xl text-sm text-red-700">
              {authError}
            </p>
          )}
          {!authenticated && (
            <p className="mt-2 text-xs text-gray-500">
              Pi Browser required. Authentication verifies your Pi account with the PiDataForce server.
            </p>
          )}
        </div>
      </header>
      <main className="max-w-7xl mx-auto">
        <Rewards rewards={rewards} onRefresh={() => console.log('Rewards refresh requested')} />
      </main>
    </div>
  );
};

export default App;
