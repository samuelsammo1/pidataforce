import React, { useState } from 'react';
import { Rewards } from './Rewards';

type Section =
  | 'Overview'
  | 'Organizations'
  | 'Projects'
  | 'Tasks'
  | 'Datasets'
  | 'Submissions'
  | 'Marketplace'
  | 'Contributors'
  | 'Earnings'
  | 'Settings';

const navigation: { label: Section; icon: string; group: string }[] = [
  { label: 'Overview', icon: '▦', group: 'WORKSPACE' },
  { label: 'Organizations', icon: '▣', group: 'WORKSPACE' },
  { label: 'Projects', icon: '◫', group: 'WORKSPACE' },
  { label: 'Tasks', icon: '☷', group: 'WORKSPACE' },
  { label: 'Datasets', icon: '▤', group: 'WORKSPACE' },
  { label: 'Submissions', icon: '✓', group: 'WORKSPACE' },
  { label: 'Marketplace', icon: '◇', group: 'CONTRIBUTIONS' },
  { label: 'Contributors', icon: '♙', group: 'CONTRIBUTIONS' },
  { label: 'Earnings', icon: '◉', group: 'CONTRIBUTIONS' },
  { label: 'Settings', icon: '⚙', group: 'ACCOUNT' },
];

const descriptions: Record<Section, string> = {
  Overview: 'Your AI data operations at a glance.',
  Organizations: 'Create and manage the teams that own your data projects.',
  Projects: 'Organize datasets, instructions, budgets, and task batches.',
  Tasks: 'Create labeling, classification, and validation work.',
  Datasets: 'Keep source data and task-ready dataset versions organized.',
  Submissions: 'Review contributor work and track quality decisions.',
  Marketplace: 'Discover available data work and contribution opportunities.',
  Contributors: 'Review contributor participation and quality performance.',
  Earnings: 'Track approved rewards and Pi payout activity.',
  Settings: 'Manage your profile and workspace preferences.',
};

const EmptyState: React.FC<{ title: string; detail: string }> = ({ title, detail }) => (
  <div className="rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-12 text-center">
    <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-2xl bg-violet-50 text-2xl text-violet-700">＋</div>
    <h3 className="text-base font-semibold text-slate-900">{title}</h3>
    <p className="mx-auto mt-2 max-w-lg text-sm leading-6 text-slate-500">{detail}</p>
    <p className="mt-4 text-xs font-medium uppercase tracking-wide text-amber-700">Backend workflow not connected yet</p>
  </div>
);

const Metric: React.FC<{ label: string; hint: string }> = ({ label, hint }) => (
  <div className="rounded-2xl border border-slate-200 bg-white p-5">
    <p className="text-sm font-medium text-slate-500">{label}</p>
    <p className="mt-3 text-3xl font-semibold tracking-tight text-slate-400">—</p>
    <p className="mt-2 text-xs text-slate-400">{hint}</p>
  </div>
);

export const Dashboard: React.FC<{ username: string | null }> = ({ username }) => {
  const [active, setActive] = useState<Section>('Overview');
  const groups = ['WORKSPACE', 'CONTRIBUTIONS', 'ACCOUNT'];

  const renderContent = () => {
    if (active === 'Marketplace') {
      return (
        <div className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-7">
          <Rewards rewards={[]} onRefresh={() => undefined} />
          <p className="mt-5 rounded-xl bg-amber-50 p-4 text-sm text-amber-800">
            Marketplace listings will appear here when the authenticated marketplace API is connected.
            Pi claiming and payouts remain disabled.
          </p>
        </div>
      );
    }

    if (active === 'Overview') {
      return (
        <>
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <Metric label="Organizations" hint="Organizations you belong to" />
            <Metric label="Active projects" hint="Projects in progress" />
            <Metric label="Open tasks" hint="Tasks available to contributors" />
            <Metric label="Pending reviews" hint="Submissions awaiting review" />
          </div>
          <div className="mt-6 grid gap-5 xl:grid-cols-3">
            <div className="rounded-2xl border border-slate-200 bg-white p-6 xl:col-span-2">
              <h3 className="font-semibold text-slate-900">Getting started</h3>
              <ol className="mt-4 space-y-4 text-sm text-slate-600">
                <li className="flex gap-3"><span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-emerald-50 font-semibold text-emerald-700">1</span><span><strong className="text-slate-800">Pi account connected</strong><br />Your Pi identity is authenticated for this session.</span></li>
                <li className="flex gap-3"><span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-violet-50 font-semibold text-violet-700">2</span><span><strong className="text-slate-800">Create an organization</strong><br />Organization creation and membership management are the next backend milestone.</span></li>
                <li className="flex gap-3"><span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-slate-100 font-semibold text-slate-500">3</span><span><strong className="text-slate-800">Launch a data project</strong><br />Add datasets, define task instructions, and configure review rules.</span></li>
                <li className="flex gap-3"><span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-slate-100 font-semibold text-slate-500">4</span><span><strong className="text-slate-800">Review work and rewards</strong><br />Approve submissions before any reward or payout workflow is enabled.</span></li>
              </ol>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-6">
              <h3 className="font-semibold text-slate-900">Platform status</h3>
              <div className="mt-4 space-y-4 text-sm">
                <div className="flex items-center justify-between gap-3"><span className="text-slate-600">Pi authentication</span><span className="rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-700">Connected</span></div>
                <div className="flex items-center justify-between gap-3"><span className="text-slate-600">Organizations API</span><span className="text-xs font-medium text-amber-700">Pending</span></div>
                <div className="flex items-center justify-between gap-3"><span className="text-slate-600">Task workflows</span><span className="text-xs font-medium text-amber-700">Pending</span></div>
                <div className="flex items-center justify-between gap-3"><span className="text-slate-600">Pi payouts</span><span className="text-xs font-medium text-slate-500">Disabled</span></div>
              </div>
            </div>
          </div>
        </>
      );
    }

    const copy: Record<Exclude<Section, 'Overview' | 'Marketplace'>, [string, string]> = {
      Organizations: ['No organizations yet', 'Organization creation, invitations, roles, and membership will be available after the organization API is implemented.'],
      Projects: ['No projects yet', 'Projects will belong to an organization and contain datasets, task batches, instructions, and review settings.'],
      Tasks: ['No tasks available yet', 'Task creation, assignment, claiming, deadlines, and completion tracking are not connected yet.'],
      Datasets: ['No datasets uploaded', 'Dataset upload, file validation, versioning, and secure access controls are planned for this workspace.'],
      Submissions: ['No submissions yet', 'Contributor submissions and reviewer decisions will appear here once task workflows are connected.'],
      Contributors: ['Contributor directory is not available yet', 'Organization owners will be able to view members, contribution history, and quality metrics here.'],
      Earnings: ['No earnings to display', 'Approved reward balances and transaction history will appear here. Pi payouts are intentionally disabled.'],
      Settings: ['Workspace settings are coming next', 'Profile, organization preferences, member roles, and notification settings will be managed here.'],
    };
    const [title, detail] = copy[active];
    return <EmptyState title={title} detail={detail} />;
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 md:flex">
      <aside className="w-full border-b border-slate-200 bg-white md:min-h-screen md:w-64 md:border-b-0 md:border-r">
        <div className="flex items-center gap-3 border-b border-slate-100 px-5 py-5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-700 text-lg font-bold text-white">π</div>
          <div><p className="font-bold tracking-tight">PiDataForce</p><p className="text-xs text-slate-500">Human-powered AI data</p></div>
        </div>
        <nav className="flex gap-1 overflow-x-auto p-3 md:block md:space-y-5">
          {groups.map((group) => (
            <div key={group} className="shrink-0">
              <p className="hidden px-3 pb-2 text-[10px] font-bold tracking-[0.16em] text-slate-400 md:block">{group}</p>
              <div className="flex gap-1 md:block md:space-y-1">
                {navigation.filter((item) => item.group === group).map((item) => (
                  <button key={item.label} type="button" onClick={() => setActive(item.label)}
                    className={`flex shrink-0 items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm font-medium transition md:w-full ${active === item.label ? 'bg-violet-50 text-violet-800' : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'}`}>
                    <span className="w-5 text-center text-base">{item.icon}</span><span>{item.label}</span>
                  </button>
                ))}
              </div>
            </div>
          ))}
        </nav>
        <div className="hidden border-t border-slate-100 p-4 md:block">
          <p className="text-xs text-slate-400">Sandbox / Testnet experience</p>
          <p className="mt-1 text-xs text-slate-500">Payments are disabled during development.</p>
        </div>
      </aside>

      <div className="min-w-0 flex-1">
        <header className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 bg-white px-5 py-4 sm:px-8">
          <div><p className="text-xs font-medium text-slate-400">WORKSPACE / {active.toUpperCase()}</p><h1 className="mt-1 text-xl font-semibold tracking-tight">{active}</h1></div>
          <div className="flex items-center gap-3">
            <span className="hidden text-sm text-slate-500 sm:inline">Signed in with Pi</span>
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-violet-100 text-sm font-semibold text-violet-800">{(username || 'P').slice(0, 1).toUpperCase()}</div>
            <span className="text-sm font-medium text-slate-700">{username ? `@${username}` : 'Pi user'}</span>
          </div>
        </header>
        <main className="p-5 sm:p-8">
          <div className="mb-6"><h2 className="text-2xl font-semibold tracking-tight">{active === 'Overview' ? 'Welcome to your workspace' : active}</h2><p className="mt-1 text-sm text-slate-500">{descriptions[active]}</p></div>
          {renderContent()}
        </main>
      </div>
    </div>
  );
};

export default Dashboard;
