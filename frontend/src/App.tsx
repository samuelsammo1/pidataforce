import React, { useState } from 'react';
import { Dashboard } from './pages/Dashboard';
import { PiService } from './services/pi';
import { logout, verifyPiLogin } from './api/client';
import { PrivacyPolicy } from './pages/PrivacyPolicy';
import { TermsAndConditions } from './pages/TermsAndConditions';

const features = [
  { number: '01', title: 'Human-reviewed data', description: 'Create structured labeling, classification, validation, and transcription tasks for real people to complete.' },
  { number: '02', title: 'Organized workspaces', description: 'Bring organizations, projects, dataset records, and task batches into one coordinated workspace.' },
  { number: '03', title: 'Quality review', description: 'Collect contributor submissions and let authorized organization reviewers approve or request corrections.' },
];

const steps = [
  { title: 'Organizations create work', description: 'Set up a team, create a project, register dataset information, and publish clear task instructions.' },
  { title: 'Pioneers contribute', description: 'Contributors discover eligible public tasks, claim work, and submit their results for review.' },
  { title: 'Teams review results', description: 'Reviewers assess submissions and record approval or rejection to support data quality.' },
];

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

  if (window.location.pathname === '/privacy') return <PrivacyPolicy />;
  if (window.location.pathname === '/terms') return <TermsAndConditions />;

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
    <div className="min-h-screen overflow-hidden bg-[#100b18] text-white">
      <div className="pointer-events-none absolute inset-x-0 top-0 h-[620px] bg-[radial-gradient(ellipse_at_50%_0%,rgba(126,75,180,0.28),transparent_65%)]" />
      <header className="relative mx-auto flex max-w-7xl items-center justify-between px-5 py-5 sm:px-8">
        <a href="#top" className="flex items-center gap-3" aria-label="PiDataForce home">
          <span className="flex h-11 w-11 items-center justify-center rounded-2xl bg-violet-600 text-2xl font-bold shadow-lg shadow-violet-950/40">π</span>
          <span><span className="block text-lg font-bold tracking-tight">PiDataForce</span><span className="block text-[11px] tracking-wide text-violet-200/60">HUMAN INTELLIGENCE FOR AI</span></span>
        </a>
        <nav className="hidden items-center gap-8 text-sm text-violet-100/70 md:flex">
          <a className="transition hover:text-white" href="#platform">Platform</a>
          <a className="transition hover:text-white" href="#how-it-works">How it works</a>
          <a className="transition hover:text-white" href="#for-teams">For teams</a>
        </nav>
        <button type="button" onClick={handlePiLogin} disabled={isSigningIn} className="rounded-xl border border-violet-300/25 bg-violet-500/15 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-violet-500/25 disabled:opacity-60">
          {isSigningIn ? 'Connecting…' : 'Sign in with Pi'}
        </button>
      </header>

      <main id="top" className="relative">
        <section className="mx-auto grid max-w-7xl items-center gap-14 px-5 pb-20 pt-14 sm:px-8 sm:pt-20 lg:grid-cols-[1.08fr_.92fr] lg:pb-28 lg:pt-24">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full border border-violet-300/20 bg-violet-400/10 px-3 py-1.5 text-xs font-medium text-violet-100">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" /> A human-powered data marketplace on Pi
            </div>
            <h1 className="mt-7 max-w-3xl text-4xl font-bold leading-[1.08] tracking-tight sm:text-5xl lg:text-6xl">
              Better AI starts with <span className="bg-gradient-to-r from-violet-300 to-fuchsia-300 bg-clip-text text-transparent">better human data.</span>
            </h1>
            <p className="mt-6 max-w-xl text-base leading-8 text-violet-100/65 sm:text-lg">
              PiDataForce connects organizations that need quality data with Pioneers who can label, classify, validate, and review it—within a coordinated Pi-powered platform.
            </p>
            <div className="mt-9 flex flex-col gap-3 sm:flex-row">
              <button type="button" onClick={handlePiLogin} disabled={isSigningIn} className="rounded-xl bg-violet-600 px-6 py-3.5 text-sm font-bold text-white shadow-xl shadow-violet-950/40 transition hover:-translate-y-0.5 hover:bg-violet-500 disabled:opacity-60">
                {isSigningIn ? 'Connecting to Pi…' : 'Get started with Pi'}
              </button>
              <a href="#how-it-works" className="rounded-xl border border-white/15 px-6 py-3.5 text-center text-sm font-semibold text-violet-100 transition hover:border-violet-200/40 hover:bg-white/5">Explore how it works</a>
            </div>
            {authError && <p role="alert" className="mt-4 max-w-xl rounded-xl border border-red-400/30 bg-red-400/10 p-3 text-sm text-red-200">{authError}</p>}
            <p className="mt-5 text-xs leading-6 text-violet-200/45">Sign in through Pi Browser. Pi payments and contributor payouts are not currently enabled.</p>
          </div>

          <div className="relative mx-auto w-full max-w-xl">
            <div className="absolute -inset-5 rounded-[2rem] bg-violet-500/10 blur-3xl" />
            <div className="relative rounded-[1.8rem] border border-violet-200/15 bg-[#1b1326]/90 p-5 shadow-2xl shadow-black/30 backdrop-blur sm:p-7">
              <div className="flex items-center justify-between border-b border-white/10 pb-5">
                <div><p className="text-sm font-semibold">Data operations workspace</p><p className="mt-1 text-xs text-violet-200/50">One workflow, from task to review</p></div>
                <span className="rounded-lg border border-emerald-300/20 bg-emerald-300/10 px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wider text-emerald-200">Platform preview</span>
              </div>
              <div className="mt-5 grid grid-cols-2 gap-3">
                <div className="rounded-2xl border border-white/10 bg-white/[.035] p-4"><p className="text-xs text-violet-200/50">Workspace</p><p className="mt-2 text-lg font-semibold">Projects</p><p className="mt-1 text-xs text-violet-200/45">Organize data work</p></div>
                <div className="rounded-2xl border border-white/10 bg-white/[.035] p-4"><p className="text-xs text-violet-200/50">Contributor flow</p><p className="mt-2 text-lg font-semibold">Marketplace</p><p className="mt-1 text-xs text-violet-200/45">Discover eligible tasks</p></div>
              </div>
              <div className="mt-3 rounded-2xl border border-violet-300/15 bg-violet-500/[.08] p-4">
                <div className="flex items-center justify-between"><p className="text-sm font-semibold">Task lifecycle</p><span className="text-[10px] uppercase tracking-wider text-violet-200/50">Workflow</span></div>
                <div className="mt-4 flex items-center gap-2">
                  {['Create', 'Publish', 'Submit', 'Review'].map((label, index) => <React.Fragment key={label}><div className="min-w-0 flex-1 text-center"><div className="mx-auto flex h-8 w-8 items-center justify-center rounded-full border border-violet-200/20 bg-violet-300/10 text-xs font-bold text-violet-100">{index + 1}</div><p className="mt-2 text-[10px] text-violet-100/65 sm:text-xs">{label}</p></div>{index < 3 && <span className="mb-5 h-px flex-1 bg-violet-200/20" />}</React.Fragment>)}
                </div>
              </div>
              <div className="mt-3 flex items-center gap-3 rounded-2xl border border-white/10 bg-white/[.035] p-4">
                <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-emerald-400/10 text-emerald-200">✓</span>
                <div><p className="text-sm font-semibold">Review before approval</p><p className="mt-1 text-xs text-violet-200/50">Submission decisions stay with authorized reviewers.</p></div>
              </div>
            </div>
          </div>
        </section>

        <section id="platform" className="border-y border-white/[.07] bg-white/[.025]">
          <div className="mx-auto max-w-7xl px-5 py-16 sm:px-8">
            <div className="max-w-2xl"><p className="text-xs font-bold uppercase tracking-[.2em] text-violet-300">The platform</p><h2 className="mt-3 text-3xl font-bold tracking-tight sm:text-4xl">A clearer path from raw data to reviewed work.</h2><p className="mt-4 leading-7 text-violet-100/55">Coordinate people, projects, and quality checks in one place—so AI data work is easier to organize and track.</p></div>
            <div className="mt-10 grid gap-4 md:grid-cols-3">
              {features.map((feature) => <article key={feature.number} className="rounded-2xl border border-white/10 bg-[#1b1326]/70 p-6"><p className="text-xs font-bold tracking-widest text-violet-300">{feature.number}</p><h3 className="mt-5 text-lg font-semibold">{feature.title}</h3><p className="mt-3 text-sm leading-7 text-violet-100/55">{feature.description}</p></article>)}
            </div>
          </div>
        </section>

        <section id="how-it-works" className="mx-auto max-w-7xl px-5 py-20 sm:px-8">
          <div className="max-w-2xl"><p className="text-xs font-bold uppercase tracking-[.2em] text-violet-300">How it works</p><h2 className="mt-3 text-3xl font-bold tracking-tight sm:text-4xl">A collaborative workflow built around people.</h2></div>
          <div className="mt-10 grid gap-8 md:grid-cols-3">
            {steps.map((step, index) => <div key={step.title} className="relative border-l border-violet-300/25 pl-6"><span className="absolute -left-[17px] top-0 flex h-8 w-8 items-center justify-center rounded-full border border-violet-300/30 bg-[#21172e] text-xs font-bold text-violet-200">{index + 1}</span><h3 className="text-lg font-semibold">{step.title}</h3><p className="mt-3 text-sm leading-7 text-violet-100/55">{step.description}</p></div>)}
          </div>
        </section>

        <section id="for-teams" className="mx-auto max-w-7xl px-5 pb-20 sm:px-8">
          <div className="flex flex-col items-start justify-between gap-7 rounded-3xl border border-violet-300/15 bg-gradient-to-br from-violet-500/15 to-fuchsia-500/[.06] p-7 sm:p-10 lg:flex-row lg:items-center">
            <div className="max-w-2xl"><p className="text-xs font-bold uppercase tracking-[.2em] text-violet-300">Start building</p><h2 className="mt-3 text-2xl font-bold tracking-tight sm:text-3xl">Bring your data workflow into one workspace.</h2><p className="mt-3 text-sm leading-7 text-violet-100/60">Sign in with Pi to create an organization, set up projects, publish tasks, and manage contributor submissions.</p></div>
            <button type="button" onClick={handlePiLogin} disabled={isSigningIn} className="shrink-0 rounded-xl bg-violet-600 px-6 py-3.5 text-sm font-bold text-white transition hover:bg-violet-500 disabled:opacity-60">{isSigningIn ? 'Connecting…' : 'Enter PiDataForce'}</button>
          </div>
        </section>
      </main>

      <footer className="border-t border-white/[.08]">
        <div className="mx-auto flex max-w-7xl flex-col gap-3 px-5 py-7 text-xs text-violet-200/45 sm:px-8 md:flex-row md:items-center md:justify-between">
          <p>© {new Date().getFullYear()} PiDataForce. Human intelligence for better AI data.</p>
          <div className="flex flex-wrap items-center gap-4">
            <a className="transition hover:text-white" href="/privacy">Privacy policy</a>
            <a className="transition hover:text-white" href="/terms">Terms and Conditions</a>
            <p>Pi Network integration · Mainnet experience · Payments and payouts disabled</p>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default App;
