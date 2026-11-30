import { useState } from 'react';
import {
  Activity,
  Eye,
  RefreshCw,
  UserRoundCheck,
  UserRoundPlus,
  Users,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import { Button, Skeleton } from '@/design/primitives';
import { useAdminAnalytics } from '@/hooks/useAdminAnalytics';
import { useMe } from '@/hooks/useMe';
import type { AdminAnalyticsBucket, AdminAnalyticsOut } from '@/api/client';

type Period = AdminAnalyticsOut['period'];
type ChartMetric = 'page_views' | 'unique_visitors';

const PERIODS: { key: Period; label: string }[] = [
  { key: 'day', label: 'Daily' },
  { key: 'week', label: 'Weekly' },
  { key: 'month', label: 'Monthly' },
];

const METRICS: { key: ChartMetric; label: string }[] = [
  { key: 'page_views', label: 'Page views' },
  { key: 'unique_visitors', label: 'Unique visitors' },
];

const PAGE_LIMITS = [25, 50, 100];

const numberFormat = new Intl.NumberFormat();
const sectionLabel = 'font-mono text-label font-bold uppercase tracking-[0.16em] text-muted';

function StatCard({
  label,
  value,
  detail,
  icon: Icon,
  tone,
}: {
  label: string;
  value: number;
  detail: string;
  icon: typeof Users;
  tone: string;
}) {
  return (
    <article className="rounded-card border border-line bg-sheet p-5 shadow-soft sm:p-6">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className={sectionLabel}>{label}</p>
          <p className="mt-4 font-display text-[2.5rem] leading-none tracking-[-0.04em] text-ink sm:text-[3rem]">
            {numberFormat.format(value)}
          </p>
          <p className="mt-3 text-[0.8125rem] text-ink-soft">{detail}</p>
        </div>
        <span className={`grid size-11 shrink-0 place-items-center rounded-full ${tone}`}>
          <Icon aria-hidden="true" size={19} />
        </span>
      </div>
    </article>
  );
}

function displayLabel(label: string, period: Period): string {
  if (period === 'month') {
    const [year, month] = label.split('-').map(Number);
    return new Date(Date.UTC(year, month - 1, 1)).toLocaleDateString('en', {
      month: 'short',
      timeZone: 'UTC',
    });
  }
  const day = new Date(`${label}T00:00:00Z`);
  return day.toLocaleDateString('en', {
    month: 'short',
    day: period === 'day' ? 'numeric' : undefined,
    timeZone: 'UTC',
  });
}

function ActivityChart({
  series,
  period,
  metric,
}: {
  series: AdminAnalyticsBucket[];
  period: Period;
  metric: ChartMetric;
}) {
  const max = Math.max(1, ...series.map((item) => item[metric]));
  const chartWidth = period === 'day' ? 'min-w-[720px] sm:min-w-0' : 'min-w-[540px] sm:min-w-0';

  return (
    <div className="mt-7 overflow-x-auto pb-2">
      <div className={`grid grid-cols-[auto_1fr] gap-2 ${chartWidth}`}>
        <div className="flex h-56 flex-col justify-between pb-7 text-right font-mono text-[0.625rem] tabular-nums text-muted">
          <span>{numberFormat.format(max)}</span>
          <span>0</span>
        </div>
        <div className="relative flex h-56 items-end gap-1.5 border-b border-line px-1 sm:gap-2.5">
          <div aria-hidden="true" className="pointer-events-none absolute inset-x-0 bottom-7 top-0 flex flex-col justify-between">
            <span className="border-t border-dashed border-line" />
            <span className="border-t border-dashed border-line" />
            <span className="border-t border-line" />
          </div>
        {series.map((item, index) => {
          const value = item[metric];
          const height = value === 0 ? 1 : Math.max(5, (value / max) * 100);
          return (
            <div
              key={item.label}
              className="group z-[1] flex h-full min-w-0 flex-1 flex-col justify-end"
              title={`${displayLabel(item.label, period)} · ${numberFormat.format(value)}`}
            >
              <div className="flex min-h-0 flex-1 items-end justify-center">
                <div
                  className="w-full max-w-5 rounded-t-sm bg-accent/80 transition-[height,background-color] duration-500 ease-out group-hover:bg-accent"
                  style={{ height: `${height}%` }}
                />
              </div>
              <span className="h-7 truncate pt-2 text-center font-mono text-[0.55rem] text-muted sm:text-[0.625rem]">
                {period !== 'day' || series.length < 16 || index === 0 || index === series.length - 1 || index % 5 === 0
                  ? displayLabel(item.label, period)
                  : ''}
              </span>
            </div>
          );
        })}
        </div>
      </div>
      <p className="mt-3 text-right font-mono text-[0.625rem] uppercase tracking-[0.12em] text-muted">IST dates</p>
    </div>
  );
}

export function AdminAnalyticsPage() {
  const me = useMe();
  const [period, setPeriod] = useState<Period>('day');
  const [metric, setMetric] = useState<ChartMetric>('page_views');
  const [pageLimit, setPageLimit] = useState(50);
  const analytics = useAdminAnalytics(period, pageLimit, Boolean(me.data?.is_admin));

  if (me.isPending) {
    return (
      <main className="mx-auto w-full max-w-[1240px] space-y-5 px-5 py-12 sm:px-6">
        <Skeleton className="h-10 w-72" />
        <Skeleton className="h-32" />
        <Skeleton className="h-72" />
      </main>
    );
  }

  if (!me.data?.is_admin) {
    return (
      <main className="mx-auto w-full max-w-[800px] px-5 py-16 sm:px-6">
        <p className={sectionLabel}>Admin</p>
        <h1 className="mt-2 font-display text-display leading-[1.02] tracking-[-0.03em]">Analytics</h1>
        <p role="alert" className="mt-5 rounded-panel border border-line bg-sheet p-5 text-ink-soft">
          Admin access required. Sign in with the GitHub account listed in the
          backend <code>ADMIN_GITHUB_USERNAMES</code> setting.
        </p>
        <Link className="mt-5 inline-flex text-accent underline underline-offset-4" to="/">
          Return to MANABI
        </Link>
      </main>
    );
  }

  const data = analytics.data;
  const selectedMetric = METRICS.find((item) => item.key === metric)?.label ?? 'Page views';
  const lastUpdated = analytics.dataUpdatedAt
    ? new Date(analytics.dataUpdatedAt).toLocaleTimeString('en-IN', {
        timeZone: 'Asia/Kolkata',
        hour: 'numeric',
        minute: '2-digit',
      })
    : null;

  return (
    <main className="mx-auto w-full max-w-[1240px] px-5 py-10 sm:px-6 sm:py-14">
      <header className="flex flex-col gap-5 border-b border-line pb-7 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className={sectionLabel}>Admin / Private overview</p>
          <h1 className="mt-2 font-display text-display leading-[1.02] tracking-[-0.035em]">Site analytics</h1>
          <p className="mt-3 max-w-2xl text-body leading-relaxed text-ink-soft">
            First-party counts from the database. Visitor totals are privacy-preserving device estimates; identities stay hashed and are never shown.
          </p>
          <p className="mt-2 font-mono text-[0.625rem] uppercase tracking-[0.12em] text-muted">
            Updates every 10 seconds{lastUpdated ? ` · Last refreshed ${lastUpdated} IST` : ''}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex rounded-full border border-line bg-sheet p-1" aria-label="Analytics period">
            {PERIODS.map((item) => (
              <button
                key={item.key}
                type="button"
                aria-pressed={period === item.key}
                onClick={() => setPeriod(item.key)}
                className={`rounded-full px-3.5 py-2 text-[0.8125rem] font-semibold transition-colors ${period === item.key ? 'bg-ink text-paper' : 'text-ink-soft hover:text-ink'}`}
              >
                {item.label}
              </button>
            ))}
          </div>
          <Button
            size="small"
            variant="secondary"
            onClick={() => void analytics.refetch()}
            disabled={analytics.isFetching}
            aria-label="Refresh analytics"
          >
            <RefreshCw aria-hidden="true" size={14} className={analytics.isFetching ? 'animate-spin' : ''} />
            Refresh
          </Button>
        </div>
      </header>

      {analytics.isError ? (
        <section role="alert" className="mt-7 rounded-panel border border-line bg-sheet p-5">
          <h2 className="font-display text-xl text-ink">Analytics could not load</h2>
          <p className="mt-2 text-body text-ink-soft">{analytics.error.detail}</p>
        </section>
      ) : analytics.isPending || !data ? (
        <div className="mt-7 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          {[0, 1, 2, 3].map((item) => <Skeleton key={item} className="h-36" />)}
          <Skeleton className="h-80 sm:col-span-2 xl:col-span-4" />
        </div>
      ) : (
        <>
          <div className="mt-7 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            <StatCard label={`${PERIODS.find((item) => item.key === period)?.label} unique visitors`} value={data.current.unique_visitors} detail="Distinct devices active in this period" icon={Users} tone="bg-lime/35 text-ink" />
            <StatCard label="New visitors" value={data.current.new_visitors} detail="First recorded visit in this period" icon={UserRoundPlus} tone="bg-sky/45 text-ink" />
            <StatCard label="Returning visitors" value={data.current.returning_visitors} detail="Active visitors first seen earlier" icon={UserRoundCheck} tone="bg-accent/10 text-accent" />
            <StatCard label="Page views" value={data.current.page_views} detail="Routes viewed in this period" icon={Eye} tone="bg-ink/8 text-ink" />
          </div>

          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            <div className="flex items-center gap-4 rounded-card border border-line bg-sheet p-5">
              <span className="grid size-10 place-items-center rounded-full bg-lime/35 text-ink"><Activity aria-hidden="true" size={18} /></span>
              <div><p className={sectionLabel}>Online now</p><p className="mt-1 font-display text-2xl text-ink">{numberFormat.format(data.online_now)}</p></div>
              <span className="ml-auto size-2.5 animate-pulse rounded-full bg-lime-strong" aria-label="Live" />
            </div>
            <div className="grid grid-cols-2 divide-x divide-line rounded-card border border-line bg-sheet p-5">
              <div className="pr-4"><p className={sectionLabel}>All-time visitors</p><p className="mt-1 font-display text-2xl text-ink">{numberFormat.format(data.all_time_visitors)}</p></div>
              <div className="pl-4"><p className={sectionLabel}>All-time page views</p><p className="mt-1 font-display text-2xl text-ink">{numberFormat.format(data.all_time_page_views)}</p></div>
            </div>
          </div>

          <section className="mt-3 rounded-card border border-line bg-sheet p-5 shadow-soft sm:p-7">
            <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <p className={sectionLabel}>
                  {period === 'day' ? 'Daily totals · last 30 days' : period === 'week' ? 'Weekly totals · last 12 weeks' : 'Monthly totals · last 12 months'} · IST
                </p>
                <h2 className="mt-1 font-display text-2xl tracking-[-0.02em] text-ink">{selectedMetric}</h2>
              </div>
              <div className="flex flex-wrap gap-1.5">
                {METRICS.map((item) => (
                  <button key={item.key} type="button" aria-pressed={metric === item.key} onClick={() => setMetric(item.key)} className={`rounded-full border px-3 py-1.5 text-[0.75rem] font-semibold ${metric === item.key ? 'border-ink bg-ink text-paper' : 'border-line text-ink-soft hover:text-ink'}`}>
                    {item.label}
                  </button>
                ))}
              </div>
            </div>
            <ActivityChart series={data.series} period={period} metric={metric} />
          </section>

          <section className="mt-3 overflow-hidden rounded-card border border-line bg-sheet shadow-soft">
            <div className="flex flex-col gap-3 border-b border-line px-5 py-5 sm:flex-row sm:items-end sm:justify-between sm:px-7">
              <div>
                <p className={sectionLabel}>Popular routes</p>
                <h2 className="mt-1 font-display text-2xl text-ink">Top pages {period === 'day' ? 'today' : period === 'week' ? 'this week' : 'this month'}</h2>
                <p className="mt-1 text-[0.75rem] text-muted">Showing {data.top_pages.length} of {numberFormat.format(data.top_pages_total)} routes</p>
              </div>
              <label className="flex shrink-0 items-center gap-2 text-[0.75rem] font-semibold text-ink-soft">
                Show
                <select
                  value={pageLimit}
                  onChange={(event) => setPageLimit(Number(event.target.value))}
                  className="rounded-full border border-line bg-paper px-3 py-2 text-ink"
                  aria-label="Number of top pages to show"
                >
                  {PAGE_LIMITS.map((limit) => <option key={limit} value={limit}>{limit}</option>)}
                </select>
              </label>
            </div>
            {data.top_pages.length ? (
              <ol className="divide-y divide-line">
                {data.top_pages.map((page, index) => (
                  <li key={page.path} className="flex items-center gap-4 px-5 py-3.5 sm:px-7">
                    <span className="w-6 font-mono text-xs text-muted">{String(index + 1).padStart(2, '0')}</span>
                    <code className="min-w-0 flex-1 truncate text-[0.8125rem] text-ink">{page.path}</code>
                    <span className="font-mono text-sm font-bold tabular-nums text-ink">{numberFormat.format(page.page_views)}</span>
                  </li>
                ))}
              </ol>
            ) : (
              <p className="px-5 py-8 text-body text-ink-soft sm:px-7">No page views have been recorded in this period yet.</p>
            )}
          </section>

          <p className="mt-5 rounded-panel border border-line bg-sheet/70 p-4 text-[0.8125rem] leading-relaxed text-ink-soft">
            {data.history_note} New and returning totals compare recorded activity with each device’s first-seen date. Device or network changes can count as a separate visitor.
          </p>
        </>
      )}
    </main>
  );
}
