import React, { FormEvent, useCallback, useEffect, useMemo, useState } from 'react';
import { apiClient } from '../api/client';

type Section = 'Overview' | 'Organizations' | 'Projects' | 'Tasks' | 'Datasets' | 'Submissions' | 'Marketplace' | 'My Submissions' | 'Contributors' | 'Earnings' | 'Settings' | 'Admin Approvals';
type Application = { id: string; name: string; slug: string; description: string | null; owner_id: string; owner_username: string | null; approval_status: 'pending' | 'approved' | 'rejected'; review_note: string | null; created_at: string; reviewed_at: string | null };
type WorkspaceContext = { user_id: string; username: string | null; is_pioneer: boolean; is_platform_admin: boolean; organizations: { id: string; name: string; slug: string; role: string; approval_status: string; review_note: string | null }[]; organization_applications: { id: string; name: string; slug: string; role: string; approval_status: string; review_note: string | null }[] };
type Organization = { id: string; name: string; slug: string; description: string | null; owner_id: string; created_at: string };
type Project = { id: string; organization_id: string; name: string; description: string | null; status: string; created_by_id: string; created_at: string };
type Dataset = { id: string; project_id: string; name: string; description: string | null; status: string; created_by_id: string; created_at: string };
type Task = { id: string; project_id: string; title: string; instructions: string; task_type: string; status: string; reward_amount: string | null; created_by_id: string; created_at: string };
type Submission = { id: string; claim_id: string; contributor_id: string; content: string; status: string; reviewer_id: string | null; review_note: string | null; submitted_at: string; reviewed_at: string | null };
type TaskClaim = { id: string; task_id: string; status: string; claimed_at: string };
type OrganizationMember = { user_id: string; username: string | null; role: 'owner' | 'admin' | 'reviewer' | 'member'; created_at: string };

const navigation: { label: Section; icon: string; group: string }[] = [
  { label: 'Admin Approvals', icon: '⚑', group: 'WORKSPACE' }, { label: 'Overview', icon: '▦', group: 'WORKSPACE' }, { label: 'Organizations', icon: '▣', group: 'WORKSPACE' },
  { label: 'Projects', icon: '◫', group: 'WORKSPACE' }, { label: 'Tasks', icon: '☷', group: 'WORKSPACE' },
  { label: 'Datasets', icon: '▤', group: 'WORKSPACE' }, { label: 'Submissions', icon: '✓', group: 'WORKSPACE' },
  { label: 'Marketplace', icon: '◇', group: 'CONTRIBUTIONS' }, { label: 'My Submissions', icon: '✓', group: 'CONTRIBUTIONS' }, { label: 'Contributors', icon: '♙', group: 'CONTRIBUTIONS' },
  { label: 'Earnings', icon: '◉', group: 'CONTRIBUTIONS' }, { label: 'Settings', icon: '⚙', group: 'ACCOUNT' },
];
const descriptions: Record<Section, string> = {
  Overview: 'Your AI data operations at a glance.', Organizations: 'Create and manage the teams that own your data projects.',
  Projects: 'Organize datasets, instructions, budgets, and task batches.', Tasks: 'Create and publish labeling, classification, and validation work.',
  Datasets: 'Register source datasets and organize task-ready data.', Submissions: 'Review contributor work and record quality decisions.',
  Marketplace: 'Discover available data work and contribution opportunities.', 'My Submissions': 'Track the work you have submitted and its review status.', Contributors: 'Contributor participation and quality performance.',
  Earnings: 'Track approved rewards. Pi payouts are currently disabled.', Settings: 'Manage your profile and workspace preferences.',
};
const inputClass = 'w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm outline-none focus:border-violet-500 focus:ring-2 focus:ring-violet-100';
const buttonClass = 'rounded-xl bg-violet-700 px-4 py-2.5 text-sm font-semibold text-white hover:bg-violet-800 disabled:cursor-not-allowed disabled:opacity-50';
const panelClass = 'rounded-2xl border border-slate-200 bg-white p-5 sm:p-6';
const formatDate = (value: string) => new Date(value).toLocaleDateString();

export const Dashboard: React.FC<{ username: string | null }> = ({ username }) => {
  const [active, setActive] = useState<Section>('Marketplace');
  const [workspaceMode, setWorkspaceMode] = useState<'pioneer' | 'organization'>('pioneer');
  const [workspaceContext, setWorkspaceContext] = useState<WorkspaceContext | null>(null);
  const [mySubmissions, setMySubmissions] = useState<Submission[]>([]);
  const [organizationMembers, setOrganizationMembers] = useState<OrganizationMember[]>([]);
  const [memberForm, setMemberForm] = useState({ username: '', role: 'reviewer' as 'admin' | 'reviewer' | 'member' });
  const [organizations, setOrganizations] = useState<Organization[]>([]);
  const [applications, setApplications] = useState<Application[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [submissions, setSubmissions] = useState<Submission[]>([]);
  const [marketplace, setMarketplace] = useState<Task[]>([]);
  const [activeClaim, setActiveClaim] = useState<TaskClaim | null>(null);
  const [submissionContent, setSubmissionContent] = useState('');
  const [organizationId, setOrganizationId] = useState('');
  const [projectId, setProjectId] = useState('');
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [orgForm, setOrgForm] = useState({ name: '', slug: '', description: '' });
  const [resubmittingApplicationId, setResubmittingApplicationId] = useState<string | null>(null);
  const [projectForm, setProjectForm] = useState({ name: '', description: '' });
  const [datasetForm, setDatasetForm] = useState({ name: '', description: '' });
  const [taskForm, setTaskForm] = useState({ title: '', instructions: '', task_type: 'labeling', reward_amount: '' });

  const selectedOrganization = organizations.find((item) => item.id === organizationId);
  const selectedProject = projects.find((item) => item.id === projectId);

  const loadContext = useCallback(async () => {
    const response = await apiClient.get<WorkspaceContext>('/v1/workspace/me/context');
    setWorkspaceContext(response.data);
    return response.data;
  }, []);

  const loadApplications = useCallback(async () => {
    const response = await apiClient.get<Application[]>('/v1/workspace/admin/organization-applications');
    setApplications(response.data);
  }, []);

  const decideApplication = (id: string, decision: 'approved' | 'rejected') => void runAction(async () => {
    await apiClient.post(`/v1/workspace/admin/organization-applications/${id}/decision`, { decision, review_note: decision === 'rejected' ? 'Please contact support for details and submit a corrected application.' : null });
    await loadApplications();
    await loadContext();
    await loadOrganizations();
  }, `Organization application ${decision}.`);

  const loadMySubmissions = useCallback(async () => {
    const response = await apiClient.get<Submission[]>('/v1/workspace/me/submissions');
    setMySubmissions(response.data);
  }, []);

  const loadOrganizations = useCallback(async () => {
    const response = await apiClient.get<Organization[]>('/v1/workspace/organizations');
    setOrganizations(response.data);
    setOrganizationId((current) => response.data.some((item) => item.id === current) ? current : response.data[0]?.id || '');
  }, []);

  const loadOrganizationMembers = useCallback(async (orgId: string) => {
    if (!orgId) { setOrganizationMembers([]); return; }
    const response = await apiClient.get<OrganizationMember[]>(`/v1/workspace/organizations/${orgId}/members`);
    setOrganizationMembers(response.data);
  }, []);

  const loadProjects = useCallback(async (orgId: string) => {
    if (!orgId) { setProjects([]); setProjectId(''); return; }
    const response = await apiClient.get<Project[]>(`/v1/workspace/organizations/${orgId}/projects`);
    setProjects(response.data);
    setProjectId((current) => response.data.some((item) => item.id === current) ? current : response.data[0]?.id || '');
  }, []);

  const loadProjectResources = useCallback(async (id: string) => {
    if (!id) { setDatasets([]); setTasks([]); return; }
    const [datasetResponse, taskResponse] = await Promise.all([
      apiClient.get<Dataset[]>(`/v1/workspace/projects/${id}/datasets`),
      apiClient.get<Task[]>(`/v1/workspace/projects/${id}/tasks`),
    ]);
    setDatasets(datasetResponse.data);
    setTasks(taskResponse.data);
  }, []);

  const loadSubmissions = useCallback(async (orgId: string) => {
    if (!orgId) { setSubmissions([]); return; }
    const response = await apiClient.get<Submission[]>(`/v1/workspace/organizations/${orgId}/submissions`);
    setSubmissions(response.data);
  }, []);

  const loadMarketplace = useCallback(async () => {
    const response = await apiClient.get<Task[]>('/v1/workspace/marketplace/tasks');
    setMarketplace(response.data);
  }, []);

  const refresh = useCallback(async () => {
    setLoading(true); setError('');
    try {
      const context = await loadContext();
      await loadOrganizations();
      await loadMarketplace();
      if (context.is_platform_admin) await loadApplications();
      else setApplications([]);
      // Pioneer remains the default workspace; organization access is an explicit switch.
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not load workspace data. Please sign in again if your session has expired.');
    } finally { setLoading(false); }
  }, [loadContext, loadOrganizations, loadMarketplace, loadApplications]);

  useEffect(() => { void refresh(); }, [refresh]);
  useEffect(() => { void loadProjects(organizationId).catch((err: any) => setError(err?.response?.data?.detail || 'Could not load projects.')); }, [organizationId, loadProjects]);
  useEffect(() => { if (workspaceMode === 'organization' && active === 'Organizations' && organizationId) void loadOrganizationMembers(organizationId).catch((err: any) => { setOrganizationMembers([]); setError(err?.response?.data?.detail || 'Could not load organization members.'); }); }, [workspaceMode, active, organizationId, loadOrganizationMembers]);
  useEffect(() => { void loadProjectResources(projectId).catch((err: any) => setError(err?.response?.data?.detail || 'Could not load project data.')); }, [projectId, loadProjectResources]);
  useEffect(() => { if (active === 'Submissions' && organizationId) void loadSubmissions(organizationId).catch((err: any) => setError(err?.response?.data?.detail || 'You do not have permission to review this organization.')); }, [active, organizationId, loadSubmissions]);
  useEffect(() => { if (active === 'My Submissions') void loadMySubmissions().catch((err: any) => setError(err?.response?.data?.detail || 'Could not load your submissions.')); }, [active, loadMySubmissions]);

  const runAction = async (action: () => Promise<void>, success: string) => {
    setSaving(true); setError(''); setNotice('');
    try { await action(); setNotice(success); }
    catch (err: any) { setError(err?.response?.data?.detail || 'The request could not be completed.'); }
    finally { setSaving(false); }
  };

  const createOrganization = (event: FormEvent) => {
    event.preventDefault();
    void runAction(async () => {
      if (resubmittingApplicationId) {
        await apiClient.post(`/v1/workspace/organizations/${resubmittingApplicationId}/resubmit`, orgForm);
        setResubmittingApplicationId(null);
      } else {
        await apiClient.post('/v1/workspace/organizations', orgForm);
      }
      setOrgForm({ name: '', slug: '', description: '' });
      await loadContext();
      await loadOrganizations();
    }, resubmittingApplicationId ? 'Application resubmitted for review.' : 'Application submitted. Your organization workspace will unlock after platform admin approval.');
  };
  const saveOrganizationMember = (event: FormEvent) => {
    event.preventDefault();
    if (!organizationId || !memberForm.username.trim()) return;
    void runAction(async () => {
      await apiClient.post(`/v1/workspace/organizations/${organizationId}/members`, memberForm);
      setMemberForm({ username: '', role: 'reviewer' });
      await loadOrganizationMembers(organizationId);
    }, 'Organization member role saved.');
  };
  const createProject = (event: FormEvent) => {
    event.preventDefault();
    if (!organizationId) return;
    void runAction(async () => {
      await apiClient.post(`/v1/workspace/organizations/${organizationId}/projects`, projectForm);
      setProjectForm({ name: '', description: '' });
      await loadProjects(organizationId);
    }, 'Project created successfully.');
  };
  const createDataset = (event: FormEvent) => {
    event.preventDefault();
    if (!projectId) return;
    void runAction(async () => {
      await apiClient.post(`/v1/workspace/projects/${projectId}/datasets`, datasetForm);
      setDatasetForm({ name: '', description: '' });
      await loadProjectResources(projectId);
    }, 'Dataset metadata saved. File upload is not enabled yet.');
  };
  const createTask = (event: FormEvent) => {
    event.preventDefault();
    if (!projectId) return;
    void runAction(async () => {
      const payload = { ...taskForm, reward_amount: taskForm.reward_amount ? taskForm.reward_amount : null };
      await apiClient.post(`/v1/workspace/projects/${projectId}/tasks`, payload);
      setTaskForm({ title: '', instructions: '', task_type: 'labeling', reward_amount: '' });
      await loadProjectResources(projectId);
    }, 'Task draft created.');
  };
  const publishTask = (taskId: string) => void runAction(async () => {
    await apiClient.post(`/v1/workspace/tasks/${taskId}/publish`, { status: 'published' });
    await loadProjectResources(projectId); await loadMarketplace();
  }, 'Task published to the contributor marketplace.');
  const claimMarketplaceTask = (taskId: string) => void runAction(async () => {
    const response = await apiClient.post<TaskClaim>(`/v1/workspace/tasks/${taskId}/claim`);
    setActiveClaim(response.data);
    setSubmissionContent('');
  }, 'Task claimed. Complete the work and submit it for review.');
  const submitClaimWork = () => {
    if (!activeClaim || !submissionContent.trim()) return;
    void runAction(async () => {
      await apiClient.post(`/v1/workspace/claims/${activeClaim.id}/submissions`, { content: submissionContent });
      setActiveClaim(null);
      setSubmissionContent('');
      await loadMarketplace();
    }, 'Your work has been submitted for review.');
  };
  const reviewSubmission = (submissionId: string, decision: 'approved' | 'rejected') => void runAction(async () => {
    await apiClient.post(`/v1/workspace/submissions/${submissionId}/review`, { decision });
    await loadSubmissions(organizationId); await loadProjectResources(projectId);
  }, `Submission ${decision}.`);

  const counts = useMemo(() => ({
    projects: projects.length,
    open: tasks.filter((task) => task.status === 'published').length,
    pending: submissions.filter((submission) => submission.status === 'pending').length,
  }), [projects, tasks, submissions]);

  const heading = (title: string, detail: string) => <div className="mb-5"><h3 className="text-lg font-semibold text-slate-900">{title}</h3><p className="mt-1 text-sm text-slate-500">{detail}</p></div>;
  const orgPicker = <label className="block text-sm font-medium text-slate-700">Organization<select className={inputClass + ' mt-1'} value={organizationId} onChange={(e) => setOrganizationId(e.target.value)}><option value="">Select organization</option>{organizations.map((org) => <option key={org.id} value={org.id}>{org.name}</option>)}</select></label>;
  const projectPicker = <label className="block text-sm font-medium text-slate-700">Project<select className={inputClass + ' mt-1'} value={projectId} onChange={(e) => setProjectId(e.target.value)}><option value="">Select project</option>{projects.map((project) => <option key={project.id} value={project.id}>{project.name}</option>)}</select></label>;

  const renderContent = () => {
    if (active === 'Admin Approvals') return <div className={panelClass}>{heading('Organization applications', 'Review applications before granting access to organization workspaces.')}{applications.filter((app) => app.approval_status === 'pending').length ? <div className="space-y-4">{applications.filter((app) => app.approval_status === 'pending').map((app) => <article key={app.id} className="rounded-xl border border-slate-200 p-4"><div className="flex flex-wrap items-start justify-between gap-3"><div><h3 className="font-semibold">{app.name}</h3><p className="text-xs text-slate-500">/{app.slug} · Applicant @{app.owner_username || 'unknown'} · {formatDate(app.created_at)}</p>{app.description && <p className="mt-2 text-sm text-slate-600">{app.description}</p>}</div><span className="rounded-full bg-amber-50 px-3 py-1 text-xs font-medium text-amber-800">Pending</span></div><div className="mt-4 flex gap-2"><button className={buttonClass} disabled={saving} onClick={() => decideApplication(app.id, 'approved')}>Approve</button><button className="rounded-xl border border-rose-200 px-4 py-2.5 text-sm font-semibold text-rose-700" disabled={saving} onClick={() => decideApplication(app.id, 'rejected')}>Reject</button></div></article>)}</div> : <p className="text-sm text-slate-500">There are no pending applications.</p>}</div>;
    if (active === 'Overview') return <>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[[ 'Organizations', organizations.length ], [ 'Active projects', counts.projects ], [ 'Open tasks', counts.open ], [ 'Pending reviews', counts.pending ]] .map(([label, value]) => <div key={label} className={panelClass}><p className="text-sm font-medium text-slate-500">{label}</p><p className="mt-3 text-3xl font-semibold">{value}</p><p className="mt-2 text-xs text-slate-400">Live data from your workspace</p></div>)}
      </div>
      <div className="mt-6 grid gap-5 xl:grid-cols-3">
        <div className={panelClass + ' xl:col-span-2'}><h3 className="font-semibold">Getting started</h3><ol className="mt-4 space-y-3 text-sm text-slate-600"><li>1. Create an organization and invite your team.</li><li>2. Create a project and register dataset metadata.</li><li>3. Create tasks, then publish them to the marketplace.</li><li>4. Review contributor submissions before approving work.</li></ol></div>
        <div className={panelClass}><h3 className="font-semibold">Platform status</h3><div className="mt-4 space-y-3 text-sm"><p className="flex justify-between"><span>Workspace API</span><span className="font-medium text-emerald-700">Connected</span></p><p className="flex justify-between"><span>Pi authentication</span><span className="font-medium text-emerald-700">Connected</span></p><p className="flex justify-between"><span>Pi payouts</span><span className="font-medium text-slate-500">Disabled</span></p></div></div>
      </div>
    </>;
    if (active === 'Organizations') return <div className="grid gap-5 xl:grid-cols-2">
      <section className={panelClass}>{heading('Apply for an organization', 'Submit your organization for review. Workspace access is granted only after approval.')}<form onSubmit={createOrganization} className="space-y-3"><input required minLength={2} className={inputClass} placeholder="Organization name" value={orgForm.name} onChange={(e) => setOrgForm({ ...orgForm, name: e.target.value })}/><input required minLength={2} pattern="[a-z0-9]+(-[a-z0-9]+)*" className={inputClass} placeholder="unique-url-slug" value={orgForm.slug} onChange={(e) => setOrgForm({ ...orgForm, slug: e.target.value })}/><textarea className={inputClass} placeholder="Description (optional)" value={orgForm.description} onChange={(e) => setOrgForm({ ...orgForm, description: e.target.value })}/><button className={buttonClass} disabled={saving}>{resubmittingApplicationId ? 'Resubmit application' : 'Submit application'}</button></form></section>
      {workspaceContext?.organization_applications.filter((app) => app.approval_status !== 'approved').map((app) => <div key={app.id} className={panelClass + ' xl:col-span-2'}><div className="flex flex-wrap items-center justify-between gap-2"><h3 className="font-semibold">{app.name}</h3><span className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${app.approval_status === 'pending' ? 'bg-amber-50 text-amber-800' : 'bg-rose-50 text-rose-700'}`}>{app.approval_status}</span></div><p className="mt-2 text-sm text-slate-600">{app.approval_status === 'pending' ? 'Your application is awaiting platform administrator review. Organization tools remain locked until approval.' : 'Your application was rejected. Review the administrator note below and contact support if you need clarification.'}</p>{app.review_note && <p className="mt-2 text-sm text-slate-500">Review note: {app.review_note}</p>}{app.approval_status === 'rejected' && <button type="button" className="mt-3 rounded-xl bg-violet-700 px-4 py-2 text-sm font-semibold text-white" onClick={() => { setOrgForm({ name: app.name, slug: app.slug, description: '' }); setResubmittingApplicationId(app.id); setNotice('Edit the application details above, then submit the resubmission.'); }}>Prepare resubmission</button>}</div>)}
      <section className={panelClass}>{heading('Your organizations', 'Approved organizations you own or have joined.')}{organizations.length ? <div className="space-y-3">{organizations.map((org) => { const role = workspaceContext?.organizations.find((item) => item.id === org.id)?.role || (org.owner_id === workspaceContext?.user_id ? 'owner' : 'member'); return <button type="button" key={org.id} onClick={() => setOrganizationId(org.id)} className={`block w-full rounded-xl border p-4 text-left ${organizationId === org.id ? 'border-violet-300 bg-violet-50' : 'border-slate-100'}`}><div className="flex items-center justify-between gap-2"><p className="font-semibold">{org.name}</p><span className="rounded-full bg-slate-100 px-2 py-1 text-xs capitalize text-slate-600">{role}</span></div><p className="text-xs text-slate-500">/{org.slug} · Created {formatDate(org.created_at)}</p>{org.description && <p className="mt-2 text-sm text-slate-600">{org.description}</p>}</button>;})}</div> : <p className="text-sm text-slate-500">No organizations yet. Create your first one.</p>}</section>
      <section className={panelClass + ' xl:col-span-2'}>{heading('Organization members', selectedOrganization ? `Manage roles for ${selectedOrganization.name}.` : 'Select an organization first.')}{selectedOrganization && (selectedOrganization.owner_id === workspaceContext?.user_id || ['owner', 'admin'].includes(workspaceContext?.organizations.find((item) => item.id === organizationId)?.role || '')) ? <form onSubmit={saveOrganizationMember} className="mb-5 grid gap-3 sm:grid-cols-[1fr_180px_auto]"><input required className={inputClass} placeholder="Existing PiDataForce username" value={memberForm.username} onChange={(e) => setMemberForm({ ...memberForm, username: e.target.value })}/><select className={inputClass} value={memberForm.role} onChange={(e) => setMemberForm({ ...memberForm, role: e.target.value as 'admin' | 'reviewer' | 'member' })}><option value="reviewer">Reviewer</option><option value="member">Member</option><option value="admin">Admin</option></select><button className={buttonClass} disabled={saving || !organizationId}>Add / update role</button></form> : <p className="mb-4 text-sm text-slate-500">Only organization owners and admins can manage member roles.</p>}{organizationMembers.length ? <div className="divide-y divide-slate-100">{organizationMembers.map((member) => <div key={member.user_id} className="flex items-center justify-between gap-3 py-3"><div><p className="text-sm font-medium">{member.username ? '@' + member.username : member.user_id}</p><p className="text-xs text-slate-500">Joined {formatDate(member.created_at)}</p></div><span className="rounded-full bg-slate-100 px-3 py-1 text-xs capitalize text-slate-600">{member.role}</span></div>)}</div> : <p className="text-sm text-slate-500">No member records found for this organization.</p>}<p className="mt-4 text-xs text-slate-400">Add an existing PiDataForce username. The user can continue using Pioneer features independently of this organization role.</p></section>
    </div>;
    if (active === 'Projects') return <div className="space-y-5"><section className={panelClass}>{heading('Create project', 'Projects are managed by organization owners and admins.')}<form onSubmit={createProject} className="grid gap-3 md:grid-cols-2">{orgPicker}<div className="space-y-3"><input required minLength={2} className={inputClass} placeholder="Project name" value={projectForm.name} onChange={(e) => setProjectForm({ ...projectForm, name: e.target.value })}/><input className={inputClass} placeholder="Description (optional)" value={projectForm.description} onChange={(e) => setProjectForm({ ...projectForm, description: e.target.value })}/><button className={buttonClass} disabled={saving || !organizationId}>Create project</button></div></form></section><section className={panelClass}>{heading('Projects', selectedOrganization?.name || 'Select an organization to view projects.')}{projects.length ? <div className="grid gap-3 md:grid-cols-2">{projects.map((p) => <div key={p.id} className="rounded-xl border border-slate-100 p-4"><p className="font-semibold">{p.name}</p><p className="mt-1 text-xs text-slate-500">{p.status} · {formatDate(p.created_at)}</p>{p.description && <p className="mt-2 text-sm text-slate-600">{p.description}</p>}</div>)}</div> : <p className="text-sm text-slate-500">No projects for this organization yet.</p>}</section></div>;
    if (active === 'Datasets') return <div className="space-y-5"><section className={panelClass}>{heading('Register dataset', 'This saves dataset metadata only. Secure file upload and processing are not enabled yet.')}<form onSubmit={createDataset} className="grid gap-3 md:grid-cols-2">{projectPicker}<div className="space-y-3"><input required minLength={2} className={inputClass} placeholder="Dataset name" value={datasetForm.name} onChange={(e) => setDatasetForm({ ...datasetForm, name: e.target.value })}/><input className={inputClass} placeholder="Description (optional)" value={datasetForm.description} onChange={(e) => setDatasetForm({ ...datasetForm, description: e.target.value })}/><button className={buttonClass} disabled={saving || !projectId}>Save dataset metadata</button></div></form></section><section className={panelClass}>{heading('Datasets', selectedProject?.name || 'Select a project.')}{datasets.length ? datasets.map((d) => <div key={d.id} className="border-b border-slate-100 py-3 last:border-0"><p className="font-medium">{d.name}</p><p className="text-xs text-slate-500">{d.status} · {formatDate(d.created_at)}</p>{d.description && <p className="text-sm text-slate-600">{d.description}</p>}</div>) : <p className="text-sm text-slate-500">No dataset metadata registered.</p>}</section></div>;
    if (active === 'Tasks') return <div className="space-y-5"><section className={panelClass}>{heading('Create task', 'Create a draft, review its instructions, then publish it.')}<form onSubmit={createTask} className="space-y-3">{projectPicker}<input required minLength={3} className={inputClass} placeholder="Task title" value={taskForm.title} onChange={(e) => setTaskForm({ ...taskForm, title: e.target.value })}/><textarea required minLength={10} rows={4} className={inputClass} placeholder="Detailed contributor instructions" value={taskForm.instructions} onChange={(e) => setTaskForm({ ...taskForm, instructions: e.target.value })}/><div className="grid gap-3 sm:grid-cols-2"><select className={inputClass} value={taskForm.task_type} onChange={(e) => setTaskForm({ ...taskForm, task_type: e.target.value })}><option value="labeling">Labeling</option><option value="classification">Classification</option><option value="validation">Validation</option><option value="transcription">Transcription</option></select><input type="number" min="0" step="0.000001" className={inputClass} placeholder="Reward amount (optional)" value={taskForm.reward_amount} onChange={(e) => setTaskForm({ ...taskForm, reward_amount: e.target.value })}/></div><button className={buttonClass} disabled={saving || !projectId}>Create task draft</button></form></section><section className={panelClass}>{heading('Project tasks', selectedProject?.name || 'Select a project.')}{tasks.length ? <div className="space-y-3">{tasks.map((task) => <div key={task.id} className="flex flex-wrap items-start justify-between gap-3 rounded-xl border border-slate-100 p-4"><div className="min-w-0 flex-1"><p className="font-semibold">{task.title}</p><p className="mt-1 text-xs text-slate-500">{task.task_type} · {task.status} · {task.reward_amount ? task.reward_amount + ' Pi (not payable yet)' : 'No reward set'}</p><p className="mt-2 whitespace-pre-wrap text-sm text-slate-600">{task.instructions}</p></div>{task.status === 'draft' && <button className={buttonClass} disabled={saving} onClick={() => publishTask(task.id)}>Publish</button>}</div>)}</div> : <p className="text-sm text-slate-500">No tasks created yet.</p>}</section></div>;
    if (active === 'Submissions') return <section className={panelClass}>{heading('Submission review queue', 'Organization owners, admins, and assigned reviewers can access this queue.')}{orgPicker}<div className="mt-4 space-y-3">{submissions.length ? submissions.map((submission) => <div key={submission.id} className="rounded-xl border border-slate-100 p-4"><p className="text-xs text-slate-500">Contributor {submission.contributor_id} · {formatDate(submission.submitted_at)}</p><p className="my-3 whitespace-pre-wrap text-sm text-slate-800">{submission.content}</p><p className="text-xs font-semibold uppercase text-amber-700">{submission.status}</p>{submission.status === 'pending' && <div className="mt-3 flex gap-2"><button className={buttonClass} disabled={saving} onClick={() => reviewSubmission(submission.id, 'approved')}>Approve</button><button className="rounded-xl border border-rose-200 px-4 py-2 text-sm font-semibold text-rose-700" disabled={saving} onClick={() => reviewSubmission(submission.id, 'rejected')}>Reject</button></div>}</div>) : <p className="text-sm text-slate-500">No submissions to review, or you do not have reviewer access.</p>}</div></section>;
    if (active === 'My Submissions') return <section className={panelClass}>{heading('Your submissions', 'Only you can see your personal contribution history.')}{mySubmissions.length ? <div className="space-y-3">{mySubmissions.map((submission) => <div key={submission.id} className="rounded-xl border border-slate-100 p-4"><div className="flex flex-wrap items-center justify-between gap-2"><p className="text-xs text-slate-500">Submitted {formatDate(submission.submitted_at)}</p><span className={`rounded-full px-3 py-1 text-xs font-semibold ${submission.status === 'approved' ? 'bg-emerald-50 text-emerald-700' : submission.status === 'rejected' ? 'bg-rose-50 text-rose-700' : 'bg-amber-50 text-amber-700'}`}>{submission.status}</span></div><p className="mt-3 whitespace-pre-wrap text-sm text-slate-800">{submission.content}</p>{submission.review_note && <p className="mt-2 text-sm text-slate-500">Reviewer note: {submission.review_note}</p>}</div>)}</div> : <p className="text-sm text-slate-500">You have not submitted any work yet. Browse the marketplace to find a task.</p>}</section>;
    if (active === 'Marketplace') return <div className={panelClass}><div>{heading('Published task opportunities', 'Listings are visible only to contributors outside the owning organization.')}{marketplace.length ? marketplace.map((task) => <div key={task.id} className="border-t border-slate-100 py-4"><div className="flex flex-wrap items-start justify-between gap-3"><div><p className="font-semibold">{task.title}</p><p className="mt-1 text-xs text-slate-500">{task.task_type} · {task.reward_amount ? task.reward_amount + ' Pi reward (settlement disabled)' : 'No reward set'} · Published</p></div><button className={buttonClass} disabled={saving || Boolean(activeClaim)} onClick={() => claimMarketplaceTask(task.id)}>Claim task</button></div><p className="mt-2 whitespace-pre-wrap text-sm text-slate-600">{task.instructions}</p>{activeClaim?.task_id === task.id && <div className="mt-4 space-y-3 rounded-xl bg-violet-50 p-4"><p className="text-sm font-semibold text-violet-900">Submit your completed work</p><textarea rows={5} className={inputClass} placeholder="Enter your completed task output…" value={submissionContent} onChange={(e) => setSubmissionContent(e.target.value)}/><button className={buttonClass} disabled={saving || !submissionContent.trim()} onClick={submitClaimWork}>Submit for review</button></div>}</div>) : <p className="text-sm text-slate-500">No published tasks are currently available.</p>}</div></div>;
    if (active === 'Contributors') return <div className={panelClass}><h3 className="font-semibold">Contributor directory</h3><p className="mt-2 text-sm text-slate-500">Contributor profiles and quality analytics are not exposed by the current backend API.</p></div>;
    if (active === 'Earnings') return <div className={panelClass}><h3 className="font-semibold">Rewards and earnings</h3><p className="mt-2 text-sm text-slate-500">Pi payments, reward settlement, and payouts remain disabled. No funds should be sent through this development interface.</p></div>;
    return <div className={panelClass}><h3 className="font-semibold">Account settings</h3><p className="mt-2 text-sm text-slate-500">Signed in as {username ? '@' + username : 'Pi user'}. Profile and notification preferences are not yet configurable.</p></div>;
  };

  const visibleNavigation = navigation.filter((item) => item.label === 'Admin Approvals' ? Boolean(workspaceContext?.is_platform_admin) : workspaceMode === 'pioneer' ? ['Marketplace', 'My Submissions', 'Earnings', 'Settings'].includes(item.label) : !['Marketplace', 'My Submissions', 'Admin Approvals'].includes(item.label));

  return <div className="pidataforce-dashboard min-h-screen bg-slate-50 text-slate-900 md:flex">
    <aside className="w-full border-b border-slate-200 bg-white md:min-h-screen md:w-64 md:border-b-0 md:border-r"><div className="flex items-center gap-3 border-b border-slate-100 px-5 py-5"><div className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-700 text-lg font-bold text-white">π</div><div><p className="font-bold tracking-tight">PiDataForce</p><p className="text-xs text-slate-500">Human-powered AI data</p></div></div><nav className="flex gap-1 overflow-x-auto p-3 md:block md:space-y-5">{['WORKSPACE', 'CONTRIBUTIONS', 'ACCOUNT'].map((group) => <div key={group} className="shrink-0"><p className="hidden px-3 pb-2 text-[10px] font-bold tracking-[0.16em] text-slate-400 md:block">{group}</p><div className="flex gap-1 md:block md:space-y-1">{visibleNavigation.filter((item) => item.group === group).map((item) => <button key={item.label} type="button" onClick={() => { setActive(item.label); setError(''); setNotice(''); }} className={`flex shrink-0 items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm font-medium transition md:w-full ${active === item.label ? 'bg-violet-50 text-violet-800' : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'}`}><span className="w-5 text-center text-base">{item.icon}</span><span>{item.label}</span></button>)}</div></div>)}</nav><div className="hidden border-t border-slate-100 p-4 md:block"><p className="text-xs text-slate-400">Sandbox / Testnet experience</p><p className="mt-1 text-xs text-slate-500">Payments are disabled during development.</p></div></aside>
    <div className="min-w-0 flex-1"><header className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 bg-white px-5 py-4 sm:px-8"><div><p className="text-xs font-medium text-slate-400">{workspaceMode.toUpperCase()} WORKSPACE / {active.toUpperCase()}</p><h1 className="mt-1 text-xl font-semibold tracking-tight">{active}</h1></div><div className="flex items-center gap-2"><button type="button" onClick={() => { setWorkspaceMode('pioneer'); setActive('Marketplace'); setError(''); }} className={`rounded-lg px-3 py-2 text-xs font-semibold ${workspaceMode === 'pioneer' ? 'bg-violet-100 text-violet-800' : 'border border-slate-200 text-slate-600'}`}>Pioneer</button>{workspaceContext ? <button type="button" onClick={() => { setWorkspaceMode('organization'); setActive('Organizations'); setError(''); }} className={`rounded-lg px-3 py-2 text-xs font-semibold ${workspaceMode === 'organization' ? 'bg-violet-100 text-violet-800' : 'border border-slate-200 text-slate-600'}`}>Organization</button> : null}<span className="hidden text-sm text-slate-500 sm:inline">Signed in with Pi</span><div className="flex h-9 w-9 items-center justify-center rounded-full bg-violet-100 text-sm font-semibold text-violet-800">{(username || 'P').slice(0, 1).toUpperCase()}</div><span className="text-sm font-medium text-slate-700">{username ? '@' + username : 'Pi user'}</span></div></header><main className="p-5 sm:p-8"><div className="mb-6 flex flex-wrap items-end justify-between gap-3"><div><h2 className="text-2xl font-semibold tracking-tight">{active === 'Overview' ? 'Welcome to your organization workspace' : active}</h2><p className="mt-1 text-sm text-slate-500">{descriptions[active]}</p></div><button type="button" onClick={() => void refresh()} disabled={loading} className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-700 disabled:opacity-50">{loading ? 'Refreshing…' : 'Refresh data'}</button></div>{error && <div role="alert" className="mb-4 rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">{error}</div>}{notice && <div role="status" className="mb-4 rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-700">{notice}</div>}{loading && !organizations.length ? <div className={panelClass}>Loading your workspace…</div> : renderContent()}</main></div>
  </div>;
};

export default Dashboard;
