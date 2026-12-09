import { useEffect, useRef, useState } from 'react';
import { useParams } from 'react-router-dom';
import type { ReactNode } from 'react';
import { cx } from '@/lib/cx';
import { safeExternalUrl } from '@/lib/url';
import { buttonClasses, Button, Stamp, Tag, useToast } from '@/design/primitives';
import { LoadErrorPanel, PageSkeleton } from '@/pages/detailStates';
import { NotFoundPage } from '@/pages/NotFoundPage';
import { ProjectProgressBadge } from '@/components/problems/ProjectProgressBadge';
import { LikeHeart } from '@/components/common/LikeHeart';
import {
  CopyButton,
  GlowBorderCard,
  LineHoverLink,
  StaggerText,
} from '@/components/vengeance';
import { useProject } from '@/hooks/useProject';
import { useRefreshProgress } from '@/hooks/useRefreshProgress';
import { useMe } from '@/hooks/useMe';
import { useReportProject } from '@/hooks/useMyProjects';
import { useStarToggle } from '@/hooks/useStarToggle';
import { track } from '@/lib/analytics';
import {
  asCommitSummary,
  asIssueSummary,
  ApiError,
  loginUrl,
  projectOwnerUsername,
} from '@/api/client';

const panelHeading = 'font-mono text-label font-bold uppercase tracking-widest';
const smallMono = 'font-mono text-label font-bold uppercase tracking-widest';

function StarButton({
  projectId,
  starCount,
  starredByMe,
}: {
  projectId: number;
  starCount: number;
  starredByMe: boolean;
}) {
  const { loggedIn, pending, toggle } = useStarToggle(
    'project',
    projectId,
    starredByMe,
  );
  const [pop, setPop] = useState(0);
  const likeCount =
    starCount > 0 ? `${starCount} ${starCount === 1 ? 'like' : 'likes'}` : null;

  if (!loggedIn) {
    return (
      <a
        href={loginUrl()}
        title="Log in to like this project"
        aria-label="Log in to like this project"
        className={cx(buttonClasses('secondary', 'px-3 py-2'), 'press')}
      >
        <LikeHeart size={14} />
        {likeCount ?? 'Give it a like'}
      </a>
    );
  }

  return (
    <Button
      variant="secondary"
      size="small"
      onClick={() => {
        setPop((value) => value + 1);
        toggle();
      }}
      disabled={pending}
      aria-pressed={starredByMe}
      aria-label={starredByMe ? 'Unlike this project' : 'Like this project'}
      title={starredByMe ? 'Click to remove your like' : 'Click to like this project'}
    >
      <LikeHeart filled={starredByMe} size={14} pop={pop} />
      {likeCount ?? 'Give it a like'}
    </Button>
  );
}

function ReportRow({ projectId, isOwner }: { projectId: number; isOwner?: boolean }) {
  const me = useMe();
  const report = useReportProject(projectId);
  const toast = useToast();
  const [reason, setReason] = useState('');
  const [error, setError] = useState<string | null>(null);

  if (!me.data || isOwner) return null;

  function submitReport() {
    if (reason.trim().length < 10) {
      setError('Add a short reason (10+ characters) so the maintainers know what is wrong.');
      return;
    }
    setError(null);
    report.mutate(reason.trim(), {
      onSuccess: () => {
        track('project_report_submitted', { project_id: projectId });
        toast('Report sent. Thanks. A maintainer will take a look.');
        setReason('');
      },
      onError: (err) => {
        if (err instanceof ApiError) {
          if (err.status === 409) {
            setError('You already reported this project.');
          } else if (err.status === 422) {
            // The backend uses 422 both for a self-report and for an invalid
            // reason; only the former has a dedicated message.
            setError(
              err.code === 'cannot_report_own_project'
                ? 'You cannot report your own submission.'
                : err.code === 'invalid_reason'
                  ? 'Add a short reason for this report.'
                  : err.detail,
            );
          } else if (err.status === 429) {
            setError(err.detail || 'Too many reports this hour. Try again later.');
          } else {
            setError(err.detail);
          }
        } else {
          setError('Could not send the report. Try again.');
        }
      },
    });
  }

  return (
    <div className="mt-6 border-t border-line pt-4">
      <div className="max-w-[440px]">
        <label
          htmlFor="report-reason"
          className={cx(smallMono, 'block')}
        >
          Something wrong with this submission?
        </label>
        <p className="mt-1 text-label text-muted">
          Reports go to a maintainer, not the repo owner.
        </p>
        <textarea
          id="report-reason"
          value={reason}
          onChange={(event) => setReason(event.target.value)}
          rows={3}
          maxLength={300}
          placeholder="What looks wrong? (10–300 characters)"
          aria-invalid={error ? true : undefined}
          aria-describedby={error ? 'report-reason-error' : undefined}
          className="field mt-2 block w-full resize-y"
        />
        {error ? (
          <p
            id="report-reason-error"
            role="alert"
            className="mt-2 font-mono text-label font-bold uppercase tracking-widest text-danger"
          >
            {error}
          </p>
        ) : null}
        <div className="mt-3 flex items-center justify-between gap-3">
          <span className="font-mono text-label tabular-nums text-muted">
            {reason.length}/300
          </span>
          <Button
            variant="secondary"
            size="small"
            onClick={submitReport}
            disabled={report.isPending}
          >
            {report.isPending ? 'Sending…' : 'Report submission'}
          </Button>
        </div>
      </div>
    </div>
  );
}

export function ProjectDetailPage() {
  const { id } = useParams();
  const projectId = Number(id);

  if (!Number.isInteger(projectId) || projectId <= 0) {
    return <NotFoundPage />;
  }

  return <ProjectView projectId={projectId} />;
}

function ProjectView({ projectId }: { projectId: number }) {
  const project = useProject(projectId);
  const refresh = useRefreshProgress(projectId);
  const toast = useToast();
  const me = useMe();
  // A just-submitted project has no stored progress yet, so pull it from
  // GitHub once on arrival instead of waiting for a manual refresh.
  const autoRefreshed = useRef(false);
  useEffect(() => {
    if (project.isPending || project.isError) return;
    if (project.data.progress || autoRefreshed.current) return;
    autoRefreshed.current = true;
    refresh.mutate(undefined, { onError: () => {} });
  }, [project.isPending, project.isError, project.data, refresh]);

  if (project.isPending) {
    return (
      <main className="border-b border-line bg-paper">
        <PageSkeleton width="w-full max-w-[940px] px-5 sm:px-6" />
      </main>
    );
  }

  if (project.isError) {
    if (project.error.status === 404) {
      return <NotFoundPage />;
    }
    return (
      <LoadErrorPanel
        title="Could not load this project"
        message={project.error.message}
        backTo="/problems"
        backLabel="Back to the board"
      />
    );
  }

  const data = project.data;
  const owner = projectOwnerUsername(data.owner);
  const repoHref = safeExternalUrl(data.repo_url);
  const demoHref = safeExternalUrl(data.demo_url);
  const progress = data.progress;
  const commits = (progress?.recent_commits ?? [])
    .map((raw) => asCommitSummary(raw))
    .filter((commit): commit is NonNullable<typeof commit> => commit !== null);
  const issues = (progress?.open_issues ?? [])
    .map((raw) => asIssueSummary(raw))
    .filter((issue): issue is NonNullable<typeof issue> => issue !== null);

  function handleRefresh() {
    refresh.mutate(undefined, {
      onSuccess: () => {
        toast('Progress refreshed from GitHub.');
      },
      onError: () => {
        toast('GitHub did not respond. Try again in a minute.', 'error');
      },
    });
  }

  return (
    <main className="border-b border-line">
      <div className="mx-auto w-full max-w-[940px] px-5 py-14 sm:px-6">
        <p className={panelHeading}>Project · {data.repo_owner}/{data.repo_name}</p>
        <StaggerText
          as="h1"
          text={data.repo_name}
          className="mt-2 font-display text-display leading-[1.05] tracking-[-0.03em]"
        />

        <div className="mt-4 flex flex-wrap items-center gap-2">
          <StarButton
            projectId={projectId}
            starCount={data.star_count ?? 0}
            starredByMe={Boolean(data.starred_by_me)}
          />
          <ProjectProgressBadge progress={progress} />
          {data.open_for_contributors ? (
            <Tag>open for contributors</Tag>
          ) : null}
          {owner ? (
            <span className={smallMono}>by {owner}</span>
          ) : null}
        </div>

        {data.relevance_offline ? (
          <p className="mt-4 text-body leading-snug text-ink-soft">
            Our AI reviewer was temporarily offline when this project was
            submitted, so it was checked by our offline keyword system. It will
            be re-checked automatically — no action is needed.
          </p>
        ) : null}

        <div className="mt-3 flex items-start gap-2">
          <p className="min-w-0">
            {repoHref ? (
              <a
                href={repoHref}
                target="_blank"
                rel="noreferrer"
                className="break-all font-mono text-label font-bold underline underline-offset-4"
              >
                {data.repo_url} ↗
              </a>
            ) : (
              <span className="break-all font-mono text-label font-bold">
                {data.repo_url}
              </span>
            )}
          </p>
          <CopyButton value={data.repo_url} label="repository URL" />
        </div>
        <p className={cx(smallMono, 'mt-1')}>
          Problem:{' '}
          <LineHoverLink
            to={`/problems/${data.problem_id}`}
            className="text-accent"
          >
            {data.problem_title}
          </LineHoverLink>
        </p>

        {data.solution_summary ? (
          <section aria-label="Solution summary" className="mt-6 rounded-card border border-line bg-sheet p-5 shadow-soft">
            <h2 className={panelHeading}>How it solves this problem</h2>
            <p className="mt-2 text-body leading-relaxed text-ink-soft">
              {data.solution_summary}
            </p>
            {demoHref ? (
              <a
                href={demoHref}
                target="_blank"
                rel="noreferrer"
                className="font-mono text-label font-bold underline underline-offset-4"
              >
                Live demo ↗
              </a>
            ) : null}
            {data.reflection ? (
              <p className="mt-2 text-body leading-relaxed text-ink-soft">
                “{data.reflection}”
              </p>
            ) : null}
          </section>
        ) : null}

        <GlowBorderCard className="mt-8 rounded-card">
          <section
            aria-label="GitHub progress"
            className="rounded-card border border-line bg-sheet p-5 shadow-soft"
          >
          <div className="flex items-center justify-between gap-3">
            <h2 className={panelHeading}>Progress</h2>
            <button
              type="button"
              onClick={handleRefresh}
              disabled={refresh.isPending}
              className={cx(buttonClasses('secondary'))}
            >
              {refresh.isPending ? 'Checking GitHub…' : 'Refresh progress'}
            </button>
          </div>

          {refresh.isPending ? (
            <p className="mt-3 text-body leading-snug">
              {progress
                ? null
                : 'Pulling the latest progress from GitHub. This can take a few seconds.'}
            </p>
          ) : progress ? null : (
            <p className="mt-3 text-body leading-snug">
              Progress unknown. Hit refresh to pull the latest data from
              GitHub.
            </p>
          )}

          {progress ? (
            <dl className="mt-3 grid grid-cols-2 gap-3 md:grid-cols-4">
              <Stat label="Status">
                <Stamp
                  tone={
                    progress.status === 'active'
                      ? 'active'
                      : progress.status === 'stale'
                        ? 'stale'
                        : 'not-started'
                  }
                  rotate={-2}
                />
              </Stat>
              <Stat label="Commits">
                {progress.commit_count}
              </Stat>
              <Stat label="Last commit">
                {progress.last_commit_at
                  ? progress.last_commit_at.slice(0, 10)
                  : '-'}
              </Stat>
              <Stat label="README">
                {progress.has_readme ? 'Yes' : 'No'}
              </Stat>
            </dl>
          ) : null}

          <h3 className={cx(panelHeading, 'mt-6')}>Recent commits</h3>
          {commits.length > 0 ? (
            <ul className="mt-2 ml-4 list-disc space-y-1 text-body leading-snug">
              {commits.map((commit) => (
                <li key={commit.sha}>
                  <span className="font-mono text-label">{commit.sha.slice(0, 7)}</span>{' '}
                  {commit.message}{' '}
                  <span className={cx(smallMono, 'text-ink/60')}>
                    {commit.date}
                  </span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-2 text-body">No commits recorded yet.</p>
          )}

          <h3 className={cx(panelHeading, 'mt-6')}>Open issues</h3>
          {issues.length > 0 ? (
            <ul className="mt-2 space-y-2">
              {issues.map((issue) => {
                const issueHref = safeExternalUrl(issue.url);
                return (
                  <li key={issue.number} className="text-body">
                    {issueHref ? (
                      <a
                        href={issueHref}
                        target="_blank"
                        rel="noreferrer"
                        className="font-mono text-label underline underline-offset-4"
                      >
                        #{issue.number} {issue.title}
                      </a>
                    ) : (
                      <span className="font-mono text-label">
                        #{issue.number} {issue.title}
                      </span>
                    )}
                    {issue.labels.length > 0 ? (
                      <span className="ml-2 inline-flex gap-1">
                        {issue.labels.map((label) => (
                          <Tag key={label}>{label}</Tag>
                        ))}
                      </span>
                    ) : null}
                  </li>
                );
              })}
            </ul>
          ) : (
            <p className="mt-2 text-body">No open issues right now.</p>
          )}

            <ReportRow projectId={data.id} isOwner={owner != null && owner === (me.data?.username ?? null)} />
          </section>
        </GlowBorderCard>
      </div>
    </main>
  );
}

function Stat({
  label,
  children,
}: {
  label: string;
  children: ReactNode;
}) {
  return (
    <div>
      <dt className={smallMono}>{label}</dt>
      <dd className="mt-1 text-body">{children}</dd>
    </div>
  );
}
