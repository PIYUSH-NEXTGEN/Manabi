import { useState } from 'react';
import {
  Activity,
  CalendarDays,
  ChartNoAxesCombined,
  ChevronDown,
  Eye,
  Info,
  Radio,
  RefreshCw,
  RotateCcw,
  UserRoundPlus,
  UsersRound,
  type LucideIcon,
} from 'lucide-react';
import { AnimatePresence, motion } from 'motion/react';
import { Link } from 'react-router-dom';
import { Button, Skeleton } from '@/design/primitives';
import { useAdminAnalytics } from '@/hooks/useAdminAnalytics';
import { useMe } from '@/hooks/useMe';
import { usePrefersReducedMotion } from '@/lib/usePrefersReducedMotion';
import type { AdminAnalyticsBucket, AdminAnalyticsOut } from '@/api/client';

type Period = AdminAnalyticsOut['period'];
type ChartMetric = 'page_views' | 'unique_visitors';

const PERIODS: { key: Period; label: string; range: string }[] = [
  { key: 'day', label: 'Daily', range: 'Last 30 days' },
  { key: 'week', label: 'Weekly', range: 'Last 12 weeks' },
  { key: 'month', label: 'Monthly', range: 'Last 12 months' },
];

const METRICS: { key: ChartMetric; label: string; icon: LucideIcon }[] = [
  { key: 'page_views', label: 'Page views', icon: Eye },
  { key: 'unique_visitors', label: 'Unique visitors', icon: UsersRound },
];

const PAGE_LIMITS = [25, 50, 100];
const numberFormat = new Intl.NumberFormat('en-IN');
const labelStyle = 'font-mono text-[0.625rem] font-bold uppercase tracking-[0.15em] text-muted';
const entranceEase = [0.22, 1, 0.36, 1] as const;

const integer = (value: number) => numberFormat.format(value);

function formatBucket(label: string, period: Period, long = false): string {
  if (period === 'month') {
    const [year, month] = label.split('-').map(Number);
    return new Date(Date.UTC(year, month - 1, 1)).toLocaleDateString('en-IN', {
      month: long ? 'long' : 'short',
      year: long ? 'numeric' : '2-digit',
      timeZone: 'UTC',
    });
  }

  const date = new Date(`${label}T00:00:00Z`);
  return date.toLocaleDateString('en-IN', {
    month: long ? 'short' : 'short',
    day: 'numeric',
    ...(long ? { year: 'numeric' } : {}),
    timeZone: 'UTC',
  });
}

function PeriodToggle({
  value,
  onChange,
}: {
  value: Period;
  onChange: (period: Period) => void;
}) {
  return (
    <div
      role="group"
      aria-label="Reporting period"
      className="inline-flex max-w-full items-center gap-1 overflow-x-auto rounded-full border border-line bg-paper p-1"
    >
      {PERIODS.map((period) => (
        <button
          key={period.key}
          type="button"
          aria-pressed={value === period.key}
          onClick={() => onChange(period.key)}
          className={`rounded-full px-4 py-2 text-[0.8125rem] font-semibold transition-[background-color,color,box-shadow] duration-200 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent ${
            value === period.key
              ? 'bg-ink text-paper shadow-soft'
              : 'text-ink-soft hover:bg-tint hover:text-ink'
          }`}
        >
          {period.label}
        </button>
      ))}
    </div>
  );
}

function StatCard({
  label,
  value,
  note,
  icon: Icon,
  index,
  reducedMotion,
}: {
  label: string;
  value: number;
  note: string;
  icon: LucideIcon;
  index: number;
  reducedMotion: boolean;
}) {
  return (
    <motion.article
      initial={reducedMotion ? false : { opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.42, delay: index * 0.055, ease: entranceEase }}
      className="group relative min-w-0 overflow-hidden rounded-card border border-line bg-sheet p-5 shadow-soft transition-[border-color,box-shadow,transform] duration-300 hover:-translate-y-0.5 hover:border-ink/20 hover:shadow-lift sm:p-6"
    >
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className={labelStyle}>{label}</p>
          <AnimatePresence mode="wait" initial={false}>
            <motion.p
              key={value}
              initial={reducedMotion ? false : { opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              exit={reducedMotion ? undefined : { opacity: 0, y: -5 }}
              transition={{ duration: 0.2, ease: 'easeOut' }}
              className="mt-4 break-words font-display text-[2.5rem] leading-none tracking-[-0.045em] text-ink tabular-nums sm:text-[3rem]"
            >
              {integer(value)}
            </motion.p>
          </AnimatePresence>
        </div>
        <span className="grid size-10 shrink-0 place-items-center rounded-xl border border-line bg-paper text-ink transition-colors duration-200 group-hover:border-ink/20 group-hover:bg-tint">
          <Icon aria-hidden="true" size={18} strokeWidth={1.8} />
        </span>
      </div>
      <p className="mt-3 text-[0.8125rem] leading-relaxed text-ink-soft">{note}</p>
      <span
        aria-hidden="true"
        className="absolute inset-x-5 bottom-0 h-px origin-left scale-x-0 bg-accent transition-transform duration-300 group-hover:scale-x-100 sm:inset-x-6"
      />
    </motion.article>
  );
}

function ActivityChart({
  series,
  period,
  metric,
  reducedMotion,
}: {
  series: AdminAnalyticsBucket[];
  period: Period;
  metric: ChartMetric;
  reducedMotion: boolean;
}) {
  const width = 960;
  const height = 300;
  const left = 54;
  const right = 16;
  const top = 20;
  const bottom = 42;
  const plotWidth = width - left - right;
  const plotHeight = height - top - bottom;
  const max = Math.max(1, ...series.map((item) => item[metric]));
  const points = series.map((item, index) => ({
    item,
    x: left + (series.length < 2 ? plotWidth / 2 : (index / (series.length - 1)) * plotWidth),
    y: top + plotHeight - (item[metric] / max) * plotHeight,
  }));
  const linePath = points
    .map(({ x, y }, index) => `${index === 0 ? 'M' : 'L'} ${x.toFixed(1)} ${y.toFixed(1)}`)
    .join(' ');
  const firstPoint = points[0];
  const lastPoint = points[points.length - 1];
  const areaPath = firstPoint && lastPoint
    ? `${linePath} L ${lastPoint.x.toFixed(1)} ${(top + plotHeight).toFixed(1)} L ${firstPoint.x.toFixed(1)} ${(top + plotHeight).toFixed(1)} Z`
    : '';
  const ticks = [max, Math.round(max / 2), 0];
  const tickIndexes = series
    .map((_, index) => index)
    .filter((index) => period !== 'day' || index === 0 || index === series.length - 1 || index % 5 === 0);
  const chartLabel = metric === 'page_views' ? 'Page views' : 'Unique visitors';
  const currentValue = series.at(-1)?.[metric] ?? 0;

  return (
    <div className="mt-5">
      <div className="mb-3 flex flex-wrap items-end justify-between gap-2">
        <p className="text-[0.8125rem] text-ink-soft">
          {PERIODS.find((item) => item.key === period)?.range} <span className="text-muted">·</span> India Standard Time
        </p>
        <p className="font-mono text-[0.6875rem] font-semibold tabular-nums text-muted">
          Most recent: <span className="text-ink">{integer(currentValue)}</span>
        </p>
      </div>
      <div className="overflow-x-auto rounded-xl border border-line bg-paper px-3 py-4 sm:px-5 sm:py-5">
        <svg
          role="img"
          aria-label={`${chartLabel} over the ${PERIODS.find((item) => item.key === period)?.range.toLowerCase()}, dates shown in India Standard Time`}
          viewBox={`0 0 ${width} ${height}`}
          className={`block h-[240px] w-full ${period === 'day' ? 'min-w-[680px]' : 'min-w-[520px]'} sm:min-w-0`}
          preserveAspectRatio="none"
        >
          <title>{chartLabel} over time</title>
          <desc>Values are grouped by calendar period. Focus or hover over a point for its exact value.</desc>
          <defs>
            <linearGradient id="analytics-area-fill" x1="0" x2="0" y1="0" y2="1">
              <stop offset="0%" stopColor="var(--color-accent)" stopOpacity="0.22" />
              <stop offset="100%" stopColor="var(--color-accent)" stopOpacity="0.015" />
            </linearGradient>
          </defs>

          {ticks.map((tick, index) => {
            const y = top + (index / (ticks.length - 1)) * plotHeight;
            const tickValue = index === 0 ? max : index === ticks.length - 1 ? 0 : Math.round(max / 2);
            return (
              <g key={`${index}-${tick}`}>
                <line
                  x1={left}
                  x2={width - right}
                  y1={y}
                  y2={y}
                  stroke="currentColor"
                  strokeOpacity={index === ticks.length - 1 ? 0.22 : 0.1}
                  strokeDasharray={index === ticks.length - 1 ? undefined : '3 6'}
                />
                <text
                  x={left - 12}
                  y={y + 4}
                  fill="currentColor"
                  fillOpacity="0.58"
                  fontSize="11"
                  textAnchor="end"
                  className="font-mono"
                >
                  {integer(tickValue)}
                </text>
              </g>
            );
          })}

          {areaPath ? (
            <motion.path
              key={`area-${period}-${metric}`}
              d={areaPath}
              fill="url(#analytics-area-fill)"
              initial={reducedMotion ? false : { opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.7, ease: entranceEase }}
            />
          ) : null}
          {linePath ? (
            <motion.path
              key={`line-${period}-${metric}`}
              d={linePath}
              fill="none"
              stroke="var(--color-accent)"
              strokeWidth="2.5"
              strokeLinecap="round"
              strokeLinejoin="round"
              vectorEffect="non-scaling-stroke"
              initial={reducedMotion ? false : { pathLength: 0, opacity: 0.4 }}
              animate={{ pathLength: 1, opacity: 1 }}
              transition={{ duration: 0.8, ease: entranceEase }}
            />
          ) : null}

          {points.map(({ item, x, y }) => (
            <circle
              key={`${item.label}-${metric}`}
              cx={x}
              cy={y}
              r="3.5"
              fill="var(--color-sheet)"
              stroke="var(--color-accent)"
              strokeWidth="2"
              vectorEffect="non-scaling-stroke"
              tabIndex={0}
              aria-label={`${formatBucket(item.label, period, true)}: ${integer(item[metric])} ${chartLabel.toLowerCase()}`}
              className="outline-none transition-[r] duration-150 hover:[r:5] focus:[r:5]"
            >
              <title>{`${formatBucket(item.label, period, true)} · ${integer(item[metric])} ${chartLabel.toLowerCase()}`}</title>
            </circle>
          ))}

          {tickIndexes.map((index) => {
            const point = points[index];
            if (!point) return null;
            return (
              <text
                key={`date-${point.item.label}`}
                x={point.x}
                y={height - 9}
                fill="currentColor"
                fillOpacity="0.6"
                fontSize="11"
                textAnchor={index === 0 ? 'start' : index === series.length - 1 ? 'end' : 'middle'}
                className="font-mono"
              >
                {formatBucket(point.item.label, period)}
              </text>
            );
          })}
        </svg>
      </div>
    </div>
  );
}

function DashboardSkeleton() {
  return (
    <div className="mt-8 space-y-4">
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {[0, 1, 2, 3].map((item) => <Skeleton key={item} className="h-36" />)}
      </div>
      <Skeleton className="h-[24rem]" />
      <Skeleton className="h-72" />
    </div>
  );
}

export function AdminAnalyticsPage() {
  const me = useMe();
  const prefersReducedMotion = usePrefersReducedMotion();
  const [period, setPeriod] = useState<Period>('day');
  const [metric, setMetric] = useState<ChartMetric>('page_views');
  const [pageLimit, setPageLimit] = useState(50);
  const analytics = useAdminAnalytics(period, pageLimit, Boolean(me.data?.is_admin));

  if (me.isPending) {
    return (
      <main className="mx-auto w-full max-w-[1240px] px-5 py-10 sm:px-6 sm:py-14">
        <Skeleton className="h-12 w-72" />
        <DashboardSkeleton />
      </main>
    );
  }

  if (!me.data?.is_admin) {
    return (
      <main className="mx-auto w-full max-w-[800px] px-5 py-16 sm:px-6">
        <p className={labelStyle}>Admin</p>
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
  const lastUpdated = analytics.dataUpdatedAt
    ? new Date(analytics.dataUpdatedAt).toLocaleTimeString('en-IN', {
        timeZone: 'Asia/Kolkata',
        hour: 'numeric',
        minute: '2-digit',
      })
    : null;

  const stats = data
    ? [
        {
          label: 'Unique visitors',
          value: data.current.unique_visitors,
          note: 'Distinct devices active in this period',
          icon: UsersRound,
        },
        {
          label: 'New visitors',
          value: data.current.new_visitors,
          note: 'First seen during this period',
          icon: UserRoundPlus,
        },
        {
          label: 'Returning visitors',
          value: data.current.returning_visitors,
          note: 'Seen before this period',
          icon: RotateCcw,
        },
        {
          label: 'Page views',
          value: data.current.page_views,
          note: 'Routes viewed during this period',
          icon: Eye,
        },
      ]
    : [];

  return (
    <main className="mx-auto w-full max-w-[1280px] px-5 pb-16 pt-9 sm:px-6 sm:pt-14 lg:px-8">
      <motion.header
        initial={prefersReducedMotion ? false : { opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: entranceEase }}
        className="relative overflow-hidden rounded-[1.75rem] border border-ink/10 bg-sheet px-5 py-6 shadow-soft sm:px-8 sm:py-8 lg:px-10"
      >
        <div aria-hidden="true" className="pointer-events-none absolute -right-24 -top-36 size-80 rounded-full border border-ink/[0.06]" />
        <div aria-hidden="true" className="pointer-events-none absolute -right-10 -top-20 size-52 rounded-full border border-ink/[0.06]" />
        <div className="relative flex flex-col gap-7 lg:flex-row lg:items-end lg:justify-between">
          <div className="max-w-2xl">
            <div className="flex flex-wrap items-center gap-2">
              <span className="grid size-8 place-items-center rounded-lg bg-ink text-paper">
                <ChartNoAxesCombined aria-hidden="true" size={16} strokeWidth={1.8} />
              </span>
              <p className={labelStyle}>Private workspace</p>
              <span className="text-muted/50">/</span>
              <p className={labelStyle}>Analytics</p>
            </div>
            <h1 className="mt-4 font-display text-[2.75rem] leading-[0.98] tracking-[-0.045em] text-ink sm:text-[3.5rem]">
              Site activity
            </h1>
            <p className="mt-3 max-w-xl text-[0.9375rem] leading-relaxed text-ink-soft sm:text-base">
              A clear view of visitors and page views from your own database.
            </p>
          </div>

          <div className="flex flex-col gap-3 sm:flex-row sm:items-center lg:justify-end">
            <div className="flex min-h-11 items-center gap-3 rounded-full border border-line bg-paper px-4 py-2.5">
              <span className="relative grid size-2.5 place-items-center">
                <span className="absolute size-2.5 animate-ping rounded-full bg-lime-strong/55 motion-reduce:animate-none" />
                <span className="relative size-2 rounded-full bg-lime-strong" />
              </span>
              <div>
                <p className="text-[0.8125rem] font-semibold leading-tight text-ink">Updating every 10 sec</p>
                <p className="mt-0.5 font-mono text-[0.625rem] uppercase tracking-[0.1em] text-muted">
                  {lastUpdated ? `Updated ${lastUpdated} IST` : 'Connecting'}
                </p>
              </div>
            </div>
            <Button
              size="small"
              variant="secondary"
              onClick={() => void analytics.refetch()}
              disabled={analytics.isFetching}
              aria-label="Refresh analytics"
              className="min-h-11"
            >
              <RefreshCw
                aria-hidden="true"
                size={15}
                className={analytics.isFetching ? 'animate-spin' : ''}
              />
              Refresh
            </Button>
          </div>
        </div>
      </motion.header>

      <section className="mt-7 flex flex-col gap-4 border-b border-line pb-5 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-2">
          <CalendarDays aria-hidden="true" size={16} className="text-muted" />
          <p className="text-[0.8125rem] text-ink-soft">Choose a reporting period</p>
        </div>
        <PeriodToggle value={period} onChange={setPeriod} />
      </section>

      {analytics.isError ? (
        <motion.section
          initial={prefersReducedMotion ? false : { opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          role="alert"
          className="mt-7 flex flex-col gap-4 rounded-card border border-danger/25 bg-danger/5 p-5 sm:flex-row sm:items-center sm:justify-between"
        >
          <div>
            <h2 className="font-display text-xl text-ink">Analytics couldn’t load</h2>
            <p className="mt-1 text-[0.875rem] text-ink-soft">{analytics.error.detail}</p>
          </div>
          <Button size="small" variant="secondary" onClick={() => void analytics.refetch()}>
            Try again
          </Button>
        </motion.section>
      ) : analytics.isPending || !data ? (
        <DashboardSkeleton />
      ) : (
        <>
          <section aria-label="Visitor and page view totals" className="mt-6 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            {stats.map((stat, index) => (
              <StatCard
                key={stat.label}
                {...stat}
                index={index}
                reducedMotion={prefersReducedMotion}
              />
            ))}
          </section>

          <section className="mt-3 grid gap-3 sm:grid-cols-2">
            <motion.article
              initial={prefersReducedMotion ? false : { opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4, delay: 0.2, ease: entranceEase }}
              className="flex items-center gap-4 rounded-card border border-line bg-paper p-5 sm:px-6"
            >
              <span className="grid size-10 shrink-0 place-items-center rounded-xl border border-line bg-sheet text-ink">
                <Radio aria-hidden="true" size={18} strokeWidth={1.8} />
              </span>
              <div className="min-w-0">
                <p className={labelStyle}>Online now</p>
                <p className="mt-1 font-display text-2xl leading-none text-ink tabular-nums">{integer(data.online_now)}</p>
              </div>
              <p className="ml-auto hidden text-right text-[0.75rem] text-muted sm:block">Active in the last<br />5 minutes</p>
            </motion.article>
            <motion.article
              initial={prefersReducedMotion ? false : { opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4, delay: 0.25, ease: entranceEase }}
              className="grid grid-cols-2 divide-x divide-line rounded-card border border-line bg-paper p-5 sm:px-6"
            >
              <div className="pr-4">
                <p className={labelStyle}>All-time visitors</p>
                <p className="mt-1 font-display text-2xl leading-none text-ink tabular-nums">{integer(data.all_time_visitors)}</p>
              </div>
              <div className="pl-4">
                <p className={labelStyle}>All-time views</p>
                <p className="mt-1 font-display text-2xl leading-none text-ink tabular-nums">{integer(data.all_time_page_views)}</p>
              </div>
            </motion.article>
          </section>

          <motion.section
            initial={prefersReducedMotion ? false : { opacity: 0, y: 14 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.18, ease: entranceEase }}
            className="mt-8 rounded-[1.5rem] border border-line bg-sheet p-5 shadow-soft sm:p-7 lg:p-8"
          >
            <div className="flex flex-col gap-5 border-b border-line pb-5 sm:flex-row sm:items-start sm:justify-between">
              <div>
                <div className="flex items-center gap-2">
                  <Activity aria-hidden="true" size={15} className="text-accent" />
                  <p className={labelStyle}>
                    {period === 'day' ? 'Daily totals · last 30 days' : period === 'week' ? 'Weekly totals · last 12 weeks' : 'Monthly totals · last 12 months'}
                  </p>
                </div>
                <h2 className="mt-2 font-display text-[1.75rem] leading-tight tracking-[-0.025em] text-ink">
                  Traffic over time
                </h2>
              </div>
              <div role="group" aria-label="Choose chart metric" className="flex w-full rounded-full border border-line bg-paper p-1 sm:w-auto">
                {METRICS.map(({ key, label, icon: Icon }) => (
                  <button
                    key={key}
                    type="button"
                    aria-pressed={metric === key}
                    onClick={() => setMetric(key)}
                    className={`flex min-h-10 flex-1 items-center justify-center gap-2 rounded-full px-3 py-2 text-[0.75rem] font-semibold transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent sm:flex-none sm:px-4 sm:text-[0.8125rem] ${
                      metric === key
                        ? 'bg-sheet text-ink shadow-soft'
                        : 'text-muted hover:text-ink'
                    }`}
                  >
                    <Icon aria-hidden="true" size={14} />
                    {label}
                  </button>
                ))}
              </div>
            </div>
            <ActivityChart
              series={data.series}
              period={period}
              metric={metric}
              reducedMotion={prefersReducedMotion}
            />
          </motion.section>

          <motion.section
            initial={prefersReducedMotion ? false : { opacity: 0, y: 14 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.24, ease: entranceEase }}
            className="mt-4 overflow-hidden rounded-[1.5rem] border border-line bg-sheet shadow-soft"
          >
            <header className="flex flex-col gap-4 border-b border-line px-5 py-5 sm:flex-row sm:items-center sm:justify-between sm:px-7 sm:py-6">
              <div className="flex items-start gap-3">
                <span className="mt-0.5 grid size-9 shrink-0 place-items-center rounded-xl border border-line bg-paper text-ink">
                  <ChartNoAxesCombined aria-hidden="true" size={16} strokeWidth={1.8} />
                </span>
                <div>
                  <p className={labelStyle}>Popular routes</p>
                  <h2 className="mt-1 font-display text-[1.5rem] leading-tight tracking-[-0.02em] text-ink">
                    Top pages {period === 'day' ? 'today' : period === 'week' ? 'this week' : 'this month'}
                  </h2>
                  <p className="mt-1 text-[0.75rem] text-muted">
                    {integer(data.top_pages_total)} routes with views · showing {data.top_pages.length}
                  </p>
                </div>
              </div>
              <label className="flex min-h-10 items-center justify-between gap-3 rounded-full border border-line bg-paper pl-4 pr-2 text-[0.75rem] font-semibold text-ink-soft sm:justify-start">
                Rows
                <select
                  value={pageLimit}
                  onChange={(event) => setPageLimit(Number(event.target.value))}
                  className="min-h-9 rounded-full bg-transparent px-3 text-ink outline-none focus-visible:ring-2 focus-visible:ring-accent"
                  aria-label="Number of top pages to show"
                >
                  {PAGE_LIMITS.map((limit) => <option key={limit} value={limit}>{limit}</option>)}
                </select>
              </label>
            </header>

            {data.top_pages.length ? (
              <ol className="divide-y divide-line">
                {data.top_pages.map((page, index) => {
                  const maxViews = data.top_pages[0]?.page_views || 1;
                  const share = Math.max(2, (page.page_views / maxViews) * 100);
                  return (
                    <motion.li
                      key={page.path}
                      initial={prefersReducedMotion || index > 7 ? false : { opacity: 0, x: -8 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ duration: 0.28, delay: Math.min(index * 0.025, 0.18), ease: 'easeOut' }}
                      className="group grid grid-cols-[2rem_minmax(0,1fr)_auto] items-center gap-3 px-5 py-3.5 transition-colors hover:bg-paper/70 sm:grid-cols-[2.5rem_minmax(0,1fr)_7rem] sm:gap-4 sm:px-7"
                    >
                      <span className="font-mono text-[0.6875rem] tabular-nums text-muted">
                        {String(index + 1).padStart(2, '0')}
                      </span>
                      <div className="min-w-0">
                        <code className="block truncate text-[0.8125rem] font-medium text-ink sm:text-[0.875rem]">{page.path}</code>
                        <div className="mt-2 h-1 max-w-72 overflow-hidden rounded-full bg-tint">
                          <motion.div
                            initial={prefersReducedMotion ? false : { width: 0 }}
                            animate={{ width: `${share}%` }}
                            transition={{ duration: 0.45, delay: Math.min(index * 0.025, 0.18), ease: entranceEase }}
                            className="h-full rounded-full bg-accent/75"
                          />
                        </div>
                      </div>
                      <span className="text-right font-mono text-[0.8125rem] font-semibold tabular-nums text-ink sm:text-sm">
                        {integer(page.page_views)}
                        <span className="ml-1 hidden font-sans text-[0.6875rem] font-normal text-muted sm:inline">views</span>
                      </span>
                    </motion.li>
                  );
                })}
              </ol>
            ) : (
              <div className="flex flex-col items-center px-5 py-12 text-center">
                <span className="grid size-11 place-items-center rounded-2xl border border-line bg-paper text-muted">
                  <Eye aria-hidden="true" size={19} />
                </span>
                <h3 className="mt-3 font-display text-xl text-ink">No page views yet</h3>
                <p className="mt-1 max-w-sm text-[0.8125rem] leading-relaxed text-ink-soft">
                  Routes will appear here as visits are recorded in the database.
                </p>
              </div>
            )}
          </motion.section>

          <details className="group mt-4 rounded-xl border border-line bg-paper px-4 py-3.5 open:bg-sheet sm:px-5">
            <summary className="flex cursor-pointer list-none items-center gap-2 text-[0.75rem] font-semibold text-ink marker:hidden [&::-webkit-details-marker]:hidden">
              <Info aria-hidden="true" size={15} className="shrink-0 text-muted" />
              How these numbers are counted
              <ChevronDown aria-hidden="true" size={15} className="ml-auto text-muted transition-transform duration-200 group-open:rotate-180" />
            </summary>
            <p className="mt-3 border-t border-line pt-3 text-[0.8125rem] leading-relaxed text-ink-soft">
              {data.history_note} New and returning totals compare recorded activity with each device’s first-seen date. Visitor counts are device estimates; switching devices or networks can count separately.
            </p>
          </details>

          <p className="mt-5 text-center font-mono text-[0.625rem] uppercase tracking-[0.12em] text-muted">
            Aggregate data from the MANABI database
          </p>
        </>
      )}
    </main>
  );
}
