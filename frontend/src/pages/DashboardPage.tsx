import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Button, Dialog, useToast } from '@/design/primitives';
import { ProjectProgressBadge } from '@/components/problems/ProjectProgressBadge';
import type { ProjectOut, ProjectPatch } from '@/api/client';
import { ApiError } from '@/api/client';
import { useMe } from '@/hooks/useMe';
import { useLogout } from '@/hooks/useLogout';
import {
  useDeleteProject,
  useMyProjects,
  usePatchProject,
} from '@/hooks/useMyProjects';
import { useProjectProgress } from '@/hooks/useProjectProgress';
import { cx } from '@/lib/cx';
import { SOLUTION_SUMMARY_MAX } from '@/lib/limits';
import { track } from '@/lib/analytics';
import {
  EmptyState,
  KineticTextLoader,
  StaggerText,
} from '@/components/vengeance';

const STATUS_TAGS: Record<ProjectOut['verification_status'], { label: string; tone: string }> = {
  verified: { label: 'Verified', tone: 'text-ink' },
  needs_review: { label: 'Pending review', tone: 'text-muted' },
  rejected: { label: 'Rejected', tone: 'text-danger' },
};

function EditProjectDialog({ project }: { project: ProjectOut }) {
  const patch = usePatchProject(project.id);
  const toast = useToast();
  const [open, setOpen] = useState(false);
  const [summary, setSummary] = useState(project.solution_summary ?? '');
  const [demoUrl, setDemoUrl] = useState(project.demo_url ?? '');
  const [openToContributors, setOpenToContributors] = useState(project.open_for_contributors);

  function handleOpenChange(next: boolean) {
    setOpen(next);
    if (next) {
      // Re-sync from the latest server copy every time the dialog opens.
      setSummary(project.solution_summary ?? '');
      setDemoUrl(project.demo_url ?? '');
      setOpenToContributors(project.open_for_contributors);
    }
  }

  function save() {
    const nextSummary = summary.trim();
    const nextDemoUrl = demoUrl.trim();
    const body: ProjectPatch = { open_for_contributors: openToContributors };
    let changed = openToContributors !== project.open_for_contributors;
    // Send only changed fields, and send "" to clear one. An omitted field
    // means "leave it alone", so undefined could never clear a value.
    if (nextSummary !== (project.solution_summary ?? '').trim()) {
      body.solution_summary = nextSummary;
      changed = true;
    }
    if (nextDemoUrl !== (project.demo_url ?? '').trim()) {
      body.demo_url = nextDemoUrl;
      changed = true;
    }
    if (!changed) {
      setOpen(false);
      return;
    }
    patch.mutate(body, {
      onSuccess: () => {
        track('project_updated', {
          project_id: project.id,
          updated_fields: Object.keys(body),
        });
        setOpen(false);
        toast('Project saved.');
      },
      onError: (error) => {
        // The backend commits the edit before re-running the relevance check,
        // so GitHub errors mean saved-but-not-reverified.
        const savedAnyway =
          error instanceof ApiError && error.status === 503;
        if (savedAnyway) {
          track('project_updated', {
            project_id: project.id,
            updated_fields: Object.keys(body),
          });
          setOpen(false);
          toast(`${error.detail} Your changes were saved.`);
          return;
        }
        toast(
          error instanceof ApiError
            ? error.detail
            : 'Could not save the project. Try again.',
          'error',
        );
      },
    });
  }

  return (
    <Dialog
      open={open}
      onOpenChange={handleOpenChange}
      title={`Edit ${project.repo_name}`}
      triggerLabel="Edit"
    >
      <div className="flex flex-col gap-3">
        <label className="block" htmlFor={`summary-${project.id}`}>
          <span className={cx(fieldLabelClasses, 'block')}>
            Description (optional) ({summary.trim().length}/400)
          </span>
          <textarea
            id={`summary-${project.id}`}
            value={summary}
            onChange={(event) => setSummary(event.target.value)}
            rows={5}
            maxLength={SOLUTION_SUMMARY_MAX}
            className="field mt-1 w-full"
          />
          <span className="mt-1 block text-sm text-muted">
            Editing the description re-runs the automatic relevance check
            immediately.
          </span>
        </label>
        <label className="block" htmlFor={`demo-${project.id}`}>
          <span className={fieldLabelClasses}>Demo URL (optional)</span>
          <input
            id={`demo-${project.id}`}
            type="url"
            value={demoUrl}
            onChange={(event) => setDemoUrl(event.target.value)}
            placeholder="https://…"
            className="field mt-1 w-full"
          />
        </label>
        <label className="flex items-center gap-2 text-body">
          <input
            type="checkbox"
            checked={openToContributors}
            onChange={(event) => setOpenToContributors(event.target.checked)}
            className="size-4 accent-[var(--accent)]"
          />
          Open for contributors
        </label>
        <Button onClick={save} disabled={patch.isPending}>
          {patch.isPending ? 'Saving…' : 'Save changes'}
        </Button>
      </div>
    </Dialog>
  );
}

function RemoveProjectDialog({ project }: { project: ProjectOut }) {
  const remove = useDeleteProject();
  const toast = useToast();
  const [open, setOpen] = useState(false);
  const [failure, setFailure] = useState<string | null>(null);

  function handleOpenChange(next: boolean) {
    setOpen(next);
    if (next) setFailure(null);
  }

  return (
    <Dialog
      open={open}
      onOpenChange={handleOpenChange}
      title={`Remove ${project.repo_name}?`}
      triggerLabel="Remove"
    >
      <div className="flex flex-col gap-3">
        <p className="text-body leading-snug">
          This removes the submission from the board completely. Your GitHub
          repository itself is untouched.
        </p>
        {failure ? (
          <p role="alert" className="text-sm font-medium text-danger">
            {failure}
          </p>
        ) : null}
        <Button
          onClick={() =>
            remove.mutate(project.id, {
              onSuccess: () => {
                track('project_deleted', { project_id: project.id });
                setOpen(false);
                toast(`${project.repo_name} removed.`);
              },
              onError: () =>
                setFailure('Could not remove the project. Try again.'),
            })
          }
          disabled={remove.isPending}
        >
          {remove.isPending ? 'Removing…' : 'Yes, remove it'}
        </Button>
      </div>
    </Dialog>
  );
}

/** Mirrors the backend's progress cache TTL: a fresher copy is already in the
 * list payload, so asking GitHub again would only add a round trip. */
const PROGRESS_TTL_MS = 10 * 60 * 1000;

function progressIsStale(updatedAt: string | null) {
  if (!updatedAt) return true;
  // The API stores UTC; a timestamp without a zone is UTC, not local time.
  const iso = /([zZ]|[+-]\d{2}:?\d{2})$/.test(updatedAt) ? updatedAt : `${updatedAt}Z`;
  const stamp = Date.parse(iso);
  return !Number.isFinite(stamp) || Date.now() - stamp > PROGRESS_TTL_MS;
}

function MyProjectRow({ project }: { project: ProjectOut }) {
  // `my_projects` already returns the cached GitHub progress, so the badge can
  // paint immediately. Only a stale or missing copy triggers a background
  // refresh, and the row never waits on it.
  const progress = useProjectProgress(project.id, {
    enabled: progressIsStale(project.progress_updated_at),
  });
  const shown = progress.data ?? project.progress;
  const statusTag = STATUS_TAGS[project.verification_status] ?? null;

  return (
    <li className="flex flex-col gap-3 py-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="min-w-0">
          <Link
            to={`/projects/${project.id}`}
            className="font-display text-[1.0625rem] leading-snug text-ink underline-offset-4 hover:underline"
          >
            {project.repo_name}
          </Link>
          <p className="mt-1 truncate text-sm text-muted">
            {project.problem_title}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          {statusTag ? (
            <span className={cx('text-sm font-medium', statusTag.tone)}>
              {statusTag.label}
            </span>
          ) : null}
          {shown ? (
            <ProjectProgressBadge progress={shown} />
          ) : progress.isLoading ? (
            <span className="text-sm text-muted">Checking GitHub…</span>
          ) : (
            <ProjectProgressBadge progress={null} />
          )}
        </div>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        <EditProjectDialog project={project} />
        <RemoveProjectDialog project={project} />
      </div>
    </li>
  );
}

const fieldLabelClasses = 'text-sm font-medium text-muted';

export function DashboardPage() {
  const me = useMe();
  const logout = useLogout();
  const projects = useMyProjects();

  const displayName = me.data?.name || me.data?.username;
  const rows = projects.data ?? [];
  const inReview = rows.filter((p) => p.verification_status === 'needs_review').length;
  const buildingCount = rows.filter(
    (p) => p.verification_status !== 'needs_review',
  ).length;

  return (
    <main className="mx-auto w-full max-w-[1040px] flex-1 px-5 py-12 sm:px-6 md:py-16">
      <div className="flex flex-wrap items-start justify-between gap-4 border-b border-line pb-6">
        <div>
          <StaggerText
            as="h1"
            text="Dashboard"
            className="font-display text-display leading-[1.02] tracking-[-0.03em]"
          />
          <p className="mt-2 text-body text-muted">
            {displayName ? `Logged in as ${displayName}` : 'Loading…'}
          </p>
        </div>
        {me.data ? (
          <Button
            variant="secondary"
            size="small"
            onClick={() => logout.mutate()}
            disabled={logout.isPending}
          >
            {logout.isPending ? 'Signing out…' : 'Log out'}
          </Button>
        ) : null}
      </div>

      <section aria-label="Your projects" className="mt-10">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <StaggerText
            as="h2"
            text="Your projects"
            className="font-display text-[1.25rem] tracking-[-0.015em] text-ink"
          />
          {rows.length > 0 ? (
            <p className="text-sm text-muted">
              {rows.length} total · {buildingCount} building · {inReview} in
              review
            </p>
          ) : null}
        </div>
        {projects.isLoading ? (
          <div className="mt-4">
            <KineticTextLoader text="Loading projects" />
          </div>
        ) : projects.data && projects.data.length > 0 ? (
          <ul className="mt-4 divide-y divide-line border-y border-line">
            {projects.data.map((project) => (
              <MyProjectRow key={project.id} project={project} />
            ))}
          </ul>
        ) : (
          <EmptyState
            role="note"
            className="mt-4"
            title="No projects yet."
            description={
              <>
                <Link
                  to="/problems"
                  className="font-semibold text-ink underline underline-offset-4"
                >
                  Pick a problem
                </Link>{' '}
                and submit your repo against it.
              </>
            }
          />
        )}
        {projects.error ? (
          <p className="mt-3 text-sm text-danger">
            {projects.error.detail}
          </p>
        ) : null}
      </section>

    </main>
  );
}
