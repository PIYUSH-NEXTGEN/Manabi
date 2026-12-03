import {
  useEffect,
  useState,
  type PointerEvent as ReactPointerEvent,
} from 'react';
import {
  Activity,
  ArrowUpRight,
  BookOpen,
  CalendarDays,
  ChartNoAxesCombined,
  ChevronDown,
  CheckCircle2,
  CircleX,
  Clock,
  Eye,
  Flag,
  FolderGit2,
  Gauge,
  Info,
  GitPullRequest,
  MousePointerClick,
  RefreshCw,
  RotateCcw,
  ShieldCheck,
  Sparkles,
  Star,
  Trophy,
  UserRoundPlus,
  UsersRound,
  type LucideIcon,
} from 'lucide-react';
import { motion } from 'motion/react';
import { Link } from 'react-router-dom';
import { Button, Skeleton } from '@/design/primitives';
import { KineticTextLoader, StaggerText } from '@/components/vengeance';
import { useAdminAnalytics } from '@/hooks/useAdminAnalytics';
import { useMe } from '@/hooks/useMe';
import { usePrefersReducedMotion } from '@/lib/usePrefersReducedMotion';
import { cx } from '@/lib/cx';
import type { AdminAnalyticsBucket, AdminAnalyticsOut } from '@/api/client';

type Period = AdminAnalyticsOut['period'];
type ChartMetric = 'page_views' | 'unique_visitors' | 'new_users';

const PERIODS: { key: Period; label: string; range: string }[] = [
  { key: 'day', label: 'Daily', range: 'Last 30 days' },
  { key: 'week', label: 'Weekly', range: 'Last 12 weeks' },
  { key: 'month', label: 'Monthly', range: 'Last 12 months' },
  { key: 'all', label: 'All time', range: 'All recorded history' },
];

const METRICS: {
  key: ChartMetric;
  label: string;
  short: string;
  icon: LucideIcon;
  color: string;
}[] = [
  {
    key: 'page_views',
    label: 'Page views',
    short: 'Views',
    icon: Eye,
    color: 'var(--color-accent)',
  },
  {
    key: 'unique_visitors',
    label: 'Active devices',
    short: 'Devices',
    icon: UsersRound,
    color: 'color-mix(in srgb, var(--color-sky-strong) 55%, var(--color-ink))',
  },
  {
    key: 'new_users',
    label: 'New users',
    short: 'Signups',
    icon: UserRoundPlus,
    color: 'color-mix(in srgb, var(--color-lime) 42%, var(--color-ink))',
  },
];

const PAGE_LIMITS = [25, 50, 100];
const numberFormat = new Intl.NumberFormat('en-IN');
const percentFormat = new Intl.NumberFormat('en-IN', {
  maximumFractionDigits: 1,
});
const labelStyle =
  'font-mono text-[0.625rem] font-bold uppercase tracking-[0.15em] text-muted';
const entranceEase = [0.22, 1, 0.36, 1] as const;

const integer = (value: number) => numberFormat.format(value);
const percent = (value: number) => `${percentFormat.format(value)}%`;

function InfoHint({ text }: { text: string }) {
  return (
    <button
      type="button"
      aria-label={text}
      title={text}
      className="grid size-4 shrink-0 place-items-center rounded-full border border-line text-[0.5625rem] font-bold leading-none text-muted transition-colors hover:border-ink/30 hover:text-ink focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
    >
      i
    </button>
  );
}

function formatBucket(label: string, period: Period, long = false): string {
  if (period === 'month' || period === 'all') {
    const [year, month] = label.split('-').map(Number);
    return new Date(Date.UTC(year, month - 1, 1)).toLocaleDateString('en-IN', {
      month: long ? 'long' : 'short',
      year: long ? 'numeric' : '2-digit',
      timeZone: 'UTC',
    });
  }

  const date = new Date(`${label}T00:00:00Z`);
  return date.toLocaleDateString('en-IN', {
    month: 'short',
    day: 'numeric',
    ...(long ? { year: 'numeric' } : {}),
    timeZone: 'UTC',
  });
}

function bucketDescription(label: string, period: Period): string {
  const formatted = formatBucket(label, period, true);
  return period === 'week' ? `Week of ${formatted}` : formatted;
}

function niceCeil(value: number): number {
  if (value <= 0) return 1;
  const exponent = Math.floor(Math.log10(value));
  const base = 10 ** exponent;
  const fraction = value / base;
  const nice = fraction <= 1 ? 1 : fraction <= 2 ? 2 : fraction <= 5 ? 5 : 10;
  return nice * base;
}

function IstClock() {
  const [now, setNow] = useState(() => new Date());

  useEffect(() => {
    const timer = window.setInterval(() => setNow(new Date()), 1000);
    return () => window.clearInterval(timer);
  }, []);

  return (
    <span className="font-mono tabular-nums">
      {now.toLocaleTimeString('en-IN', {
        timeZone: 'Asia/Kolkata',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
        hour12: false,
      })}{' '}
      IST
    </span>
  );
}

function PeriodToggle({
  value,
  onChange,
  reducedMotion,
}: {
  value: Period;
  onChange: (period: Period) => void;
  reducedMotion: boolean;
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
          className={cx(
            'relative rounded-full px-4 py-2 text-[0.8125rem] font-semibold transition-colors duration-200 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent',
            value === period.key
              ? 'text-paper'
              : 'text-ink-soft hover:text-ink',
          )}
        >
          {value === period.key ? (
            <motion.span
              layoutId="analytics-period-pill"
              aria-hidden="true"
              className="absolute inset-0 rounded-full bg-ink shadow-soft"
              transition={
                reducedMotion
                  ? { duration: 0 }
                  : { type: 'spring', stiffness: 420, damping: 34 }
              }
            />
          ) : null}
          <span className="relative z-10">{period.label}</span>
        </button>
      ))}
    </div>
  );
}

function MetricToggle({
  value,
  onChange,
  reducedMotion,
}: {
  value: ChartMetric;
  onChange: (metric: ChartMetric) => void;
  reducedMotion: boolean;
}) {
  return (
    <div
      role="group"
      aria-label="Choose chart metric"
      className="flex w-full rounded-full border border-line bg-paper p-1 sm:w-auto"
    >
      {METRICS.map(({ key, label, short, icon: Icon, color }) => (
        <button
          key={key}
          type="button"
          aria-pressed={value === key}
          onClick={() => onChange(key)}
          className={cx(
            'relative flex min-h-10 flex-1 items-center justify-center gap-2 whitespace-nowrap rounded-full px-3 py-2 text-[0.75rem] font-semibold transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent sm:flex-none sm:px-4 sm:text-[0.8125rem]',
            value === key ? 'text-ink' : 'text-muted hover:text-ink',
          )}
        >
          {value === key ? (
            <motion.span
              layoutId="analytics-metric-pill"
              aria-hidden="true"
              className="absolute inset-0 rounded-full bg-sheet shadow-soft"
              transition={
                reducedMotion
                  ? { duration: 0 }
                  : { type: 'spring', stiffness: 420, damping: 34 }
              }
            />
          ) : null}
          <Icon
            aria-hidden="true"
            size={14}
            className="relative z-10"
            style={{ color: value === key ? color : undefined }}
          />
          <span className="relative z-10 sm:hidden">{short}</span>
          <span className="relative z-10 hidden sm:inline">{label}</span>
        </button>
      ))}
    </div>
  );
}

function Sparkline({
  values,
  color,
  reducedMotion,
}: {
  values: number[];
  color: string;
  reducedMotion: boolean;
}) {
  if (values.length < 2) return null;

  const width = 76;
  const height = 28;
  const pad = 2;
  const max = Math.max(1, ...values);
  const step = (width - pad * 2) / (values.length - 1);
  const points = values.map((value, index) => ({
    x: pad + index * step,
    y: height - pad - (value / max) * (height - pad * 2),
  }));
  const line = points
    .map(({ x, y }, index) => `${index === 0 ? 'M' : 'L'} ${x.toFixed(1)} ${y.toFixed(1)}`)
    .join(' ');
  const first = points[0];
  const last = points[points.length - 1];
  const area = `${line} L ${last.x.toFixed(1)} ${height - pad} L ${first.x.toFixed(1)} ${height - pad} Z`;

  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      aria-hidden="true"
      className="h-7 w-20 shrink-0 overflow-visible"
      preserveAspectRatio="none"
    >
      <path d={area} fill={color} fillOpacity="0.09" />
      <motion.path
        d={line}
        fill="none"
        stroke={color}
        strokeWidth="1.6"
        strokeLinecap="round"
        strokeLinejoin="round"
        vectorEffect="non-scaling-stroke"
        initial={reducedMotion ? false : { pathLength: 0, opacity: 0.4 }}
        animate={{ pathLength: 1, opacity: 1 }}
        transition={{ duration: 0.9, ease: entranceEase }}
      />
    </svg>
  );
}

function KpiCard({
  label,
  value,
  note,
  info,
  values,
  color = 'var(--color-accent)',
  index,
  reducedMotion,
  live = false,
}: {
  label: string;
  value: number;
  note: string;
  info?: string;
  values?: number[];
  color?: string;
  index: number;
  reducedMotion: boolean;
  live?: boolean;
}) {
  return (
    <motion.article
      initial={reducedMotion ? false : { opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.42, delay: index * 0.055, ease: entranceEase }}
      className="group relative flex min-w-0 flex-col overflow-hidden rounded-card border border-line bg-sheet p-5 shadow-soft transition-[border-color,box-shadow,transform] duration-300 hover:-translate-y-0.5 hover:border-ink/20 hover:shadow-lift sm:p-6"
    >
      <span
        aria-hidden="true"
        className="absolute right-4 top-4 font-mono text-[0.625rem] tracking-[0.18em] text-muted/50"
      >
        {String(index + 1).padStart(2, '0')}
      </span>
      <div className="min-w-0">
        <p className={cx('flex items-center gap-2', labelStyle)}>
          {live ? (
            <span
              aria-hidden="true"
              className="relative flex size-2 shrink-0 items-center justify-center"
            >
              <span className="absolute size-2 animate-ping rounded-full bg-lime/60 motion-reduce:animate-none" />
              <span className="relative size-1.5 rounded-full bg-lime" />
            </span>
          ) : null}
          {label}
          {info ? <InfoHint text={info} /> : null}
        </p>
        <motion.p
          key={value}
          initial={reducedMotion ? false : { opacity: 0, y: 6 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.2, ease: 'easeOut' }}
          className="mt-4 break-words font-display text-[2.5rem] leading-none tracking-[-0.045em] text-ink tabular-nums sm:text-[3rem]"
        >
          {integer(value)}
        </motion.p>
      </div>
      <div className="mt-auto flex items-end justify-between gap-3 pt-4">
        <p className="max-w-[17rem] text-[0.75rem] leading-relaxed text-ink-soft">
          {note}
        </p>
        {values ? (
          <Sparkline values={values} color={color} reducedMotion={reducedMotion} />
        ) : null}
      </div>
      <span
        aria-hidden="true"
        className="absolute inset-x-5 bottom-0 h-px origin-left scale-x-0 bg-accent transition-transform duration-300 group-hover:scale-x-100 sm:inset-x-6"
      />
    </motion.article>
  );
}

function AudiencePanel({
  current,
  signedInVisitors,
  anonymousVisitors,
  allTimePeople,
  allTimeVisitors,
  legacyDevices,
  reducedMotion,
}: {
  current: AdminAnalyticsBucket;
  signedInVisitors: number;
  anonymousVisitors: number;
  allTimePeople: number;
  allTimeVisitors: number;
  legacyDevices: number;
  reducedMotion: boolean;
}) {
  const devices = current.unique_visitors;
  const returningShare = devices
    ? (current.returning_visitors / devices) * 100
    : 0;
  const newShare = devices ? (current.new_visitors / devices) * 100 : 0;
  const pagesPerVisitor = devices ? current.page_views / devices : 0;

  return (
    <motion.section
      initial={reducedMotion ? false : { opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.42, delay: 0.2, ease: entranceEase }}
      className="rounded-card border border-line bg-sheet p-5 shadow-soft sm:p-6"
    >
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className={labelStyle}>Audience</p>
          <h2 className="mt-1 font-display text-xl leading-tight tracking-[-0.02em] text-ink">
            New vs returning devices
          </h2>
        </div>
        <span className="grid size-9 place-items-center rounded-xl border border-line bg-paper text-ink">
          <UsersRound aria-hidden="true" size={16} strokeWidth={1.8} />
        </span>
      </div>

      <div className="mt-5 flex h-3 overflow-hidden rounded-full bg-tint">
        {devices ? (
          <>
            <motion.span
              initial={reducedMotion ? false : { width: 0 }}
              animate={{ width: `${newShare}%` }}
              transition={{ duration: 0.6, ease: entranceEase }}
              className="h-full bg-ink"
            />
            <motion.span
              initial={reducedMotion ? false : { width: 0 }}
              animate={{ width: `${returningShare}%` }}
              transition={{ duration: 0.6, delay: 0.08, ease: entranceEase }}
              className="h-full bg-sky-strong"
            />
          </>
        ) : null}
      </div>

      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        <div className="flex items-center justify-between gap-2 rounded-xl border border-line bg-paper px-3.5 py-2.5">
          <span className="flex items-center gap-2 text-[0.75rem] font-medium text-ink-soft">
            <span className="size-2 rounded-full bg-ink" aria-hidden="true" />
            New
            <InfoHint text="Devices whose first-seen date is inside this period." />
          </span>
          <span className="font-mono text-[0.8125rem] font-semibold tabular-nums text-ink">
            {integer(current.new_visitors)}
            <span className="ml-1.5 text-[0.6875rem] font-normal text-muted">
              {percent(newShare)}
            </span>
          </span>
        </div>
        <div className="flex items-center justify-between gap-2 rounded-xl border border-line bg-paper px-3.5 py-2.5">
          <span className="flex items-center gap-2 text-[0.75rem] font-medium text-ink-soft">
            <span className="size-2 rounded-full bg-sky-strong" aria-hidden="true" />
            Returning
            <InfoHint text="Devices whose first-seen date is before this period." />
          </span>
          <span className="font-mono text-[0.8125rem] font-semibold tabular-nums text-ink">
            {integer(current.returning_visitors)}
            <span className="ml-1.5 text-[0.6875rem] font-normal text-muted">
              {percent(returningShare)}
            </span>
          </span>
        </div>
      </div>

      <dl className="mt-4 grid grid-cols-2 gap-y-4 border-t border-line pt-4 sm:grid-cols-4 sm:divide-x sm:divide-line">
        <div className="sm:pr-3">
          <dt className={cx('flex items-center gap-1.5', labelStyle)}>
            Signed in
            <InfoHint text="Distinct accounts active in this period, counted once even on several devices." />
          </dt>
          <dd className="mt-1 font-display text-lg leading-none tabular-nums text-ink">
            {integer(signedInVisitors)}
          </dd>
        </div>
        <div className="sm:px-3">
          <dt className={cx('flex items-center gap-1.5', labelStyle)}>
            Anonymous
            <InfoHint text="Distinct cookie visitors active in this period. Legacy anonymous device rows are not counted here." />
          </dt>
          <dd className="mt-1 font-display text-lg leading-none tabular-nums text-ink">
            {integer(anonymousVisitors)}
          </dd>
        </div>
        <div className="sm:px-3">
          <dt className={cx('flex items-center gap-1.5', labelStyle)}>
            Pages / visitor
            <InfoHint text="Total page views divided by distinct active devices in this period." />
          </dt>
          <dd className="mt-1 font-display text-lg leading-none tabular-nums text-ink">
            {pagesPerVisitor.toFixed(1)}
          </dd>
        </div>
        <div className="sm:pl-3">
          <dt className={cx('flex items-center gap-1.5', labelStyle)}>
            All-time people
            <InfoHint text="Distinct accounts plus cookie visitors across all time. Legacy anonymous device rows are kept for history but excluded." />
          </dt>
          <dd className="mt-1 font-display text-lg leading-none tabular-nums text-ink">
            {integer(allTimePeople)}
          </dd>
        </div>
      </dl>
      <p className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1 border-t border-line pt-3 text-[0.6875rem] leading-relaxed text-muted">
        <span>
          <span className="font-semibold text-ink">
            {integer(allTimeVisitors)}
          </span>{' '}
          all-time visitors including legacy devices
        </span>
        {legacyDevices > 0 ? (
          <span>
            <span className="font-semibold text-ink">
              {integer(legacyDevices)}
            </span>{' '}
            legacy device rows excluded from people
          </span>
        ) : null}
      </p>
    </motion.section>
  );
}

function EngagementPanel({
  data,
  reducedMotion,
}: {
  data: AdminAnalyticsOut;
  reducedMotion: boolean;
}) {
  const depth = [
    { label: '1 page', value: data.viewers_1_page },
    { label: '2-4 pages', value: data.viewers_2_4_pages },
    { label: '5-9 pages', value: data.viewers_5_9_pages },
    { label: '10+ pages', value: data.viewers_10_plus_pages },
  ];
  const maxDepth = Math.max(1, ...depth.map((item) => item.value));
  const hasDepth = data.event_views > 0;
  const stats = [
    {
      label: 'Pages / active day',
      value: data.pages_per_visit.toFixed(1),
      info: 'All recorded page views divided by active device-days.',
    },
    {
      label: 'Pages / viewer',
      value: data.pages_per_viewer.toFixed(1),
      info: 'All recorded page views divided by distinct active devices in this period.',
    },
    {
      label: 'Active days',
      value: integer(data.visits),
      info: 'Device-days with activity in this period. One device on one IST day counts once.',
    },
    {
      label: 'Bounce rate',
      value: hasDepth ? percent(data.bounce_rate * 100) : '—',
      info: 'Share of tracked viewers who saw only one page since per-view tracking began.',
    },
  ];

  return (
    <motion.section
      initial={reducedMotion ? false : { opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.42, delay: 0.22, ease: entranceEase }}
      className="rounded-card border border-line bg-sheet p-5 shadow-soft sm:p-6"
    >
      <div className="flex items-start gap-3">
        <span className="grid size-9 shrink-0 place-items-center rounded-xl border border-line bg-paper text-ink">
          <MousePointerClick aria-hidden="true" size={16} strokeWidth={1.8} />
        </span>
        <div>
          <p className={labelStyle}>Engagement</p>
          <h2 className="mt-1 font-display text-xl leading-tight tracking-[-0.02em] text-ink">
            How deep visitors go
          </h2>
          <p className="mt-1 text-[0.75rem] text-muted">
            {integer(data.current.page_views)} page views · {integer(data.visits)}{' '}
            active days · {integer(data.current.viewers)} tracked viewers
          </p>
        </div>
      </div>

      <dl className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-4">
        {stats.map((stat) => (
          <div
            key={stat.label}
            className="rounded-xl border border-line bg-paper px-3.5 py-3"
          >
            <dt className={cx('flex items-center gap-1.5', labelStyle)}>
              {stat.label}
              <InfoHint text={stat.info} />
            </dt>
            <dd className="mt-1.5 font-display text-xl leading-none tabular-nums text-ink">
              {stat.value}
            </dd>
          </div>
        ))}
      </dl>
      <p className="mt-3 text-[0.6875rem] leading-relaxed text-muted">
        Totals use all recorded history. Bounce and depth use per-view events
        since the cookie cutover.
      </p>

      <div className="mt-5 border-t border-line pt-4">
        <div className="flex items-center gap-1.5">
          <p className={labelStyle}>Pages viewed per tracked viewer</p>
          <InfoHint text="How many pages each tracked viewer read since per-view tracking began. The four groups add up to tracked viewers." />
        </div>
        {hasDepth ? (
          <div className="mt-3 grid gap-2.5">
            {depth.map((item) => {
              const share = data.current.viewers
                ? (item.value / data.current.viewers) * 100
                : 0;
              return (
                <div
                  key={item.label}
                  className="grid grid-cols-[4.25rem_minmax(0,1fr)_5rem] items-center gap-2 sm:grid-cols-[5.5rem_minmax(0,1fr)_5rem] sm:gap-3"
                >
                  <span className="text-[0.6875rem] text-ink-soft">
                    {item.label}
                  </span>
                  <div className="h-2 overflow-hidden rounded-full bg-tint">
                    <motion.div
                      initial={reducedMotion ? false : { width: 0 }}
                      animate={{ width: `${(item.value / maxDepth) * 100}%` }}
                      transition={{ duration: 0.5, ease: entranceEase }}
                      className="h-full rounded-full bg-ink"
                    />
                  </div>
                  <span className="whitespace-nowrap text-right font-mono text-[0.6875rem] tabular-nums text-ink">
                    {integer(item.value)}
                    <span className="ml-1 text-[0.5625rem] text-muted">
                      {percent(share)}
                    </span>
                  </span>
                </div>
              );
            })}
          </div>
        ) : (
          <p className="mt-3 text-[0.75rem] text-muted">
            Depth starts filling as new per-view events arrive.
          </p>
        )}
        <p className="mt-3 text-[0.6875rem] leading-relaxed text-muted">
          An active day is one device on one IST day, so a viewer who returns
          tomorrow counts as two active days.
        </p>
      </div>
    </motion.section>
  );
}

function ContentInsightsPanel({
  data,
  period,
  reducedMotion,
}: {
  data: AdminAnalyticsOut;
  period: Period;
  reducedMotion: boolean;
}) {
  const total = data.current.page_views;
  const rows = [
    { label: 'Problem detail views', value: data.problem_page_views, icon: BookOpen },
    { label: 'Project detail views', value: data.project_page_views, icon: FolderGit2 },
    { label: 'Other routes', value: data.other_page_views, icon: ChartNoAxesCombined },
  ];
  const periodLabel =
    period === 'all' ? 'all time' : period === 'day' ? 'today' : period === 'week' ? 'this week' : 'this month';

  return (
    <motion.section
      initial={reducedMotion ? false : { opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.42, delay: 0.22, ease: entranceEase }}
      className="rounded-card border border-line bg-sheet p-5 shadow-soft sm:p-6"
    >
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className={cx('flex items-center gap-1.5', labelStyle)}>
            Content interest
            <InfoHint text="Page views split by route type. Detail views are /problems/:id and /projects/:id; everything else is grouped as other routes." />
          </p>
          <h2 className="mt-1 font-display text-xl leading-tight tracking-[-0.02em] text-ink">
            Where views go
          </h2>
        </div>
        <span className="grid size-9 place-items-center rounded-xl border border-line bg-paper text-ink">
          <Eye aria-hidden="true" size={16} strokeWidth={1.8} />
        </span>
      </div>
      <div className="mt-4 flex h-2.5 overflow-hidden rounded-full bg-tint" aria-label={`Page view mix ${periodLabel}`}>
        {rows.map((row) => (
          <motion.span
            key={row.label}
            initial={reducedMotion ? false : { width: 0 }}
            animate={{ width: `${total ? (row.value / total) * 100 : 0}%` }}
            transition={{ duration: 0.55, ease: entranceEase }}
            className="h-full bg-accent even:bg-sky-strong"
          />
        ))}
      </div>
      <div className="mt-3 space-y-1.5">
        {rows.map(({ label, value, icon: Icon }, index) => (
          <div key={label} className="flex items-center justify-between gap-3 rounded-lg px-2 py-1.5">
            <span className="flex min-w-0 items-center gap-2 text-[0.75rem] text-ink-soft">
              <Icon aria-hidden="true" size={14} className={index === 1 ? 'text-sky-strong' : 'text-muted'} />
              <span className="truncate">{label}</span>
            </span>
            <span className="shrink-0 font-mono text-[0.75rem] font-semibold tabular-nums text-ink">
              {integer(value)} <span className="font-normal text-muted">{percent(total ? (value / total) * 100 : 0)}</span>
            </span>
          </div>
        ))}
      </div>
      <p className="mt-3 border-t border-line pt-3 text-[0.6875rem] leading-relaxed text-muted">
        Only `/problems/:id` and `/projects/:id` count as detail views. List
        pages and admin routes fall under other routes. Totals include every
        recorded view.
      </p>
    </motion.section>
  );
}

function ProjectOutcomesPanel({
  data,
  reducedMotion,
}: {
  data: AdminAnalyticsOut;
  reducedMotion: boolean;
}) {
  const total = data.all_time_projects;
  const verifiedRate = total ? (data.verified_projects / total) * 100 : 0;
  const rows = [
    { label: 'Verified', value: data.verified_projects, icon: CheckCircle2 },
    { label: 'In review', value: data.pending_projects, icon: Clock },
    { label: 'Rejected', value: data.rejected_projects, icon: CircleX },
  ];

  return (
    <motion.section
      initial={reducedMotion ? false : { opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.42, delay: 0.26, ease: entranceEase }}
      className="rounded-card border border-line bg-sheet p-5 shadow-soft sm:p-6"
    >
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className={cx('flex items-center gap-1.5', labelStyle)}>
            Project outcomes · all time
            <InfoHint text="Current status of every submitted project. These are snapshots, not a historical conversion funnel." />
          </p>
          <h2 className="mt-1 font-display text-xl leading-tight tracking-[-0.02em] text-ink">
            Submission health
          </h2>
        </div>
        <span className="grid size-9 place-items-center rounded-xl border border-line bg-paper text-ink">
          <GitPullRequest aria-hidden="true" size={16} strokeWidth={1.8} />
        </span>
      </div>
      <div className="mt-4 flex h-2.5 overflow-hidden rounded-full bg-tint" aria-label={`${percent(verifiedRate)} of submissions verified`}>
        <motion.span
          initial={reducedMotion ? false : { width: 0 }}
          animate={{ width: `${Math.min(100, verifiedRate)}%` }}
          transition={{ duration: 0.55, ease: entranceEase }}
          className="h-full bg-lime"
        />
      </div>
      <div className="mt-3 space-y-1.5">
        {rows.map(({ label, value, icon: Icon }) => (
          <div key={label} className="flex items-center justify-between gap-3 rounded-lg px-2 py-1.5">
            <span className="flex items-center gap-2 text-[0.75rem] text-ink-soft">
              <Icon aria-hidden="true" size={14} className="text-muted" /> {label}
            </span>
            <span className="font-mono text-[0.75rem] font-semibold tabular-nums text-ink">{integer(value)}</span>
          </div>
        ))}
      </div>
      <div className="mt-3 grid grid-cols-2 gap-2 border-t border-line pt-3">
        <div className="rounded-lg bg-paper px-3 py-2">
          <p className={labelStyle}>Open to contributors</p>
          <p className="mt-1 font-display text-lg leading-none tabular-nums text-ink">{integer(data.open_contributor_projects)}</p>
        </div>
        <div className="rounded-lg bg-paper px-3 py-2">
          <p className={labelStyle}>Completed</p>
          <p className="mt-1 font-display text-lg leading-none tabular-nums text-ink">{integer(data.completed_projects)}</p>
        </div>
      </div>
      <p className="mt-3 text-[0.6875rem] leading-relaxed text-muted">
        Verification counts show each submission’s current status; they are not a historical conversion funnel.
      </p>
    </motion.section>
  );
}

function CommunityPanel({
  data,
  period,
  reducedMotion,
}: {
  data: AdminAnalyticsOut;
  period: Period;
  reducedMotion: boolean;
}) {
  const items: { label: string; value: number; icon: LucideIcon }[] = [
    { label: 'Users', value: data.total_users, icon: UsersRound },
    { label: 'Submissions', value: data.all_time_projects, icon: FolderGit2 },
    { label: 'Verified', value: data.verified_projects, icon: ShieldCheck },
    { label: 'Problems', value: data.all_time_problems, icon: BookOpen },
    { label: 'Stars', value: data.all_time_stars, icon: Star },
    { label: 'Reports', value: data.all_time_reports, icon: Flag },
  ];
  const periodLabel =
    period === 'all' ? 'all time' : period === 'day' ? 'today' : period === 'week' ? 'this week' : 'this month';

  return (
    <motion.section
      initial={reducedMotion ? false : { opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.42, delay: 0.24, ease: entranceEase }}
      className="rounded-card border border-line bg-sheet p-5 shadow-soft sm:p-6"
    >
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className={cx('flex items-center gap-1.5', labelStyle)}>
            Community
            <InfoHint text="All-time totals for accounts, submissions, published problems, stars, and reports." />
          </p>
          <h2 className="mt-1 font-display text-xl leading-tight tracking-[-0.02em] text-ink">
            Builders &amp; library
          </h2>
        </div>
        <span className="grid size-9 place-items-center rounded-xl border border-line bg-paper text-ink">
          <Sparkles aria-hidden="true" size={16} strokeWidth={1.8} />
        </span>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-2">
        {items.map(({ label, value, icon: Icon }) => (
          <div
            key={label}
            className="group flex items-center gap-2.5 rounded-xl border border-line bg-paper px-3 py-2.5 transition-colors hover:border-ink/20 hover:bg-tint/60"
          >
            <Icon
              aria-hidden="true"
              size={15}
              strokeWidth={1.8}
              className="shrink-0 text-muted transition-colors group-hover:text-ink"
            />
            <div className="min-w-0">
              <p className="font-mono text-[0.8125rem] font-semibold leading-none tabular-nums text-ink">
                {integer(value)}
              </p>
              <p className="mt-1 truncate text-[0.625rem] font-medium text-muted">
                {label}
              </p>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-line pt-3.5">
        <p className="text-[0.6875rem] text-muted">
          <span className="font-semibold text-ink">{integer(data.new_projects)}</span>{' '}
          new projects {periodLabel}
        </p>
        {data.pending_projects > 0 ? (
          <Link
            to="/admin/review"
            className="inline-flex items-center gap-1 rounded-full border border-ink/15 bg-paper px-2.5 py-1 font-mono text-[0.625rem] font-bold uppercase tracking-[0.08em] text-ink transition-colors hover:border-ink/30 hover:bg-tint"
          >
            {integer(data.pending_projects)} pending
            <ArrowUpRight aria-hidden="true" size={12} />
          </Link>
        ) : (
          <span className="font-mono text-[0.625rem] uppercase tracking-[0.08em] text-muted">
            Queue clear
          </span>
        )}
      </div>
    </motion.section>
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
  const [active, setActive] = useState<number | null>(null);
  const width = 960;
  const height = 300;
  const left = 54;
  const right = 16;
  const top = 20;
  const bottom = 42;
  const plotWidth = width - left - right;
  const plotHeight = height - top - bottom;
  const activeMetric = METRICS.find((item) => item.key === metric) ?? METRICS[0];
  const max = niceCeil(Math.max(1, ...series.map((item) => item[metric])));
  const step = series.length > 1 ? plotWidth / (series.length - 1) : 0;
  const points = series.map((item, index) => ({
    item,
    x: left + (series.length < 2 ? plotWidth / 2 : index * step),
    y: top + plotHeight - (item[metric] / max) * plotHeight,
  }));
  const linePath = points
    .map(({ x, y }, index) => `${index === 0 ? 'M' : 'L'} ${x.toFixed(1)} ${y.toFixed(1)}`)
    .join(' ');
  const firstPoint = points[0];
  const lastPoint = points[points.length - 1];
  const areaPath =
    firstPoint && lastPoint
      ? `${linePath} L ${lastPoint.x.toFixed(1)} ${(top + plotHeight).toFixed(1)} L ${firstPoint.x.toFixed(1)} ${(top + plotHeight).toFixed(1)} Z`
      : '';
  const ticks = [1, 0.5, 0];
  const tickIndexes = series
    .map((_, index) => index)
    .filter((index) => {
      if (index === 0 || index === series.length - 1) return true;
      if (period === 'all') return index % Math.max(1, Math.ceil(series.length / 8)) === 0;
      if (period === 'day') return index % 5 === 0;
      if (period === 'week') return index % 3 === 0;
      return index % 2 === 0;
    });
  const activePoint = active !== null ? points[active] : null;
  const tooltipRatio = activePoint ? activePoint.x / width : 0;
  const tooltipTransform =
    tooltipRatio < 0.18
      ? 'translateX(0)'
      : tooltipRatio > 0.82
        ? 'translateX(-100%)'
        : 'translateX(-50%)';

  function handlePointer(event: ReactPointerEvent<SVGRectElement>) {
    const rect = event.currentTarget.getBoundingClientRect();
    const ratio = Math.min(
      1,
      Math.max(0, (event.clientX - rect.left) / rect.width),
    );
    setActive(Math.round(ratio * (series.length - 1)));
  }

  return (
    <div className="mt-5">
      <div className="mb-3 flex flex-wrap items-end justify-between gap-2">
        <p className="text-[0.8125rem] text-ink-soft">
          {PERIODS.find((item) => item.key === period)?.range}{' '}
          <span className="text-muted">·</span> India Standard Time
        </p>
        <p className="font-mono text-[0.6875rem] font-semibold tabular-nums text-muted">
          Most recent:{' '}
          <span className="text-ink">
            {integer(series.at(-1)?.[metric] ?? 0)}
          </span>
        </p>
      </div>

      <div className="overflow-x-auto rounded-xl border border-line bg-paper px-3 py-4 sm:px-5 sm:py-5">
        <div
          className={cx(
            'relative',
            period === 'all'
              ? 'min-w-[960px]'
              : period === 'day'
              ? 'min-w-[680px] sm:min-w-0'
              : 'min-w-[520px] sm:min-w-0',
          )}
          style={
            period === 'all'
              ? { minWidth: `${Math.max(960, series.length * 14)}px` }
              : undefined
          }
        >
          <svg
            role="img"
            aria-label={`${activeMetric.label} over the ${PERIODS.find((item) => item.key === period)?.range.toLowerCase()}, dates shown in India Standard Time`}
            viewBox={`0 0 ${width} ${height}`}
            className="block h-[260px] w-full"
            preserveAspectRatio="none"
          >
            <title>{activeMetric.label} over time</title>
            <desc>
              Values are grouped by calendar period. Hover or focus a point for
              its exact value.
            </desc>
            <defs>
              <linearGradient id="analytics-area-fill" x1="0" x2="0" y1="0" y2="1">
                <stop offset="0%" stopColor={activeMetric.color} stopOpacity="0.24" />
                <stop offset="100%" stopColor={activeMetric.color} stopOpacity="0.015" />
              </linearGradient>
            </defs>

            {ticks.map((fraction, index) => {
              const y = top + (1 - fraction) * plotHeight;
              return (
                <g key={`tick-${index}`}>
                  <line
                    x1={left}
                    x2={width - right}
                    y1={y}
                    y2={y}
                    stroke="currentColor"
                    strokeOpacity={fraction === 0 ? 0.22 : 0.1}
                    strokeDasharray={fraction === 0 ? undefined : '3 6'}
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
                    {integer(Math.round(max * fraction))}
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
                stroke={activeMetric.color}
                strokeWidth="2.5"
                strokeLinecap="round"
                strokeLinejoin="round"
                vectorEffect="non-scaling-stroke"
                initial={reducedMotion ? false : { pathLength: 0, opacity: 0.4 }}
                animate={{ pathLength: 1, opacity: 1 }}
                transition={{ duration: 0.8, ease: entranceEase }}
              />
            ) : null}

            {activePoint ? (
              <g aria-hidden="true">
                <line
                  x1={activePoint.x}
                  x2={activePoint.x}
                  y1={top}
                  y2={top + plotHeight}
                  stroke={activeMetric.color}
                  strokeOpacity="0.35"
                  strokeDasharray="3 4"
                  vectorEffect="non-scaling-stroke"
                />
                <circle
                  cx={activePoint.x}
                  cy={activePoint.y}
                  r="5"
                  fill={activeMetric.color}
                  stroke="var(--color-sheet)"
                  strokeWidth="2"
                  vectorEffect="non-scaling-stroke"
                />
              </g>
            ) : null}

            {points.map(({ item, x, y }, index) => (
              <circle
                key={`${item.label}-${metric}`}
                cx={x}
                cy={y}
                r={active === index ? 4 : 3}
                fill="var(--color-sheet)"
                stroke={activeMetric.color}
                strokeWidth="2"
                vectorEffect="non-scaling-stroke"
                tabIndex={0}
                aria-label={`${formatBucket(item.label, period, true)}: ${integer(item[metric])} ${activeMetric.label.toLowerCase()}`}
                onFocus={() => setActive(index)}
                onBlur={() => setActive(null)}
                className="outline-none"
              >
                <title>{`${formatBucket(item.label, period, true)} · ${integer(item[metric])} ${activeMetric.label.toLowerCase()}`}</title>
              </circle>
            ))}

            <rect
              x={left}
              y={top}
              width={plotWidth}
              height={plotHeight}
              fill="transparent"
              className="cursor-crosshair"
              onPointerDown={handlePointer}
              onPointerMove={handlePointer}
              onPointerLeave={() => setActive(null)}
            />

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
                  textAnchor={
                    index === 0
                      ? 'start'
                      : index === series.length - 1
                        ? 'end'
                        : 'middle'
                  }
                  className="font-mono"
                >
                  {formatBucket(point.item.label, period)}
                </text>
              );
            })}
          </svg>

          {activePoint ? (
            <div
              className="pointer-events-none absolute top-2 z-10 w-48 rounded-xl border border-line bg-sheet/95 px-3.5 py-2.5 shadow-lift backdrop-blur"
              style={{
                left: `${(activePoint.x / width) * 100}%`,
                transform: tooltipTransform,
              }}
            >
              <p className="font-mono text-[0.625rem] uppercase tracking-[0.12em] text-muted">
                {bucketDescription(activePoint.item.label, period)}
              </p>
              <p className="mt-1 font-display text-xl leading-none tabular-nums text-ink">
                {integer(activePoint.item[metric])}
                <span className="ml-1.5 font-sans text-[0.6875rem] font-medium text-ink-soft">
                  {activeMetric.label.toLowerCase()}
                </span>
              </p>
              <div className="mt-2 grid grid-cols-3 gap-2 border-t border-line pt-2">
                {[
                  ['Viewers', activePoint.item.viewers],
                  ['Views', activePoint.item.page_views],
                  ['Signups', activePoint.item.new_users],
                ].map(([label, value]) => (
                  <div key={String(label)}>
                    <p className="text-[0.5625rem] font-semibold uppercase tracking-[0.06em] text-muted">
                      {label}
                    </p>
                    <p className="mt-0.5 font-mono text-[0.6875rem] font-semibold tabular-nums text-ink">
                      {integer(Number(value))}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          ) : null}
        </div>
      </div>
    </div>
  );
}

function InsightsPanel({
  series,
  current,
  period,
  metric,
  topPages,
  reducedMotion,
}: {
  series: AdminAnalyticsBucket[];
  current: AdminAnalyticsBucket;
  period: Period;
  metric: ChartMetric;
  topPages: AdminAnalyticsOut['top_pages'];
  reducedMotion: boolean;
}) {
  const metricLabel = (METRICS.find((item) => item.key === metric) ?? METRICS[0]).label;
  const periodNoun =
    period === 'all'
      ? 'month'
      : period === 'day'
        ? 'day'
        : period === 'week'
          ? 'week'
          : 'month';
  const values = series.map((item) => item[metric]);
  const peakIndex = values.reduce(
    (best, value, index) => (value > values[best] ? index : best),
    0,
  );
  const peak = series[peakIndex];
  const average = values.length
    ? Math.round(values.reduce((sum, value) => sum + value, 0) / values.length)
    : 0;
  const returningRate = current.viewers
    ? (current.returning_viewers / current.viewers) * 100
    : 0;
  const topRoute = topPages[0];

  const rows: {
    icon: LucideIcon;
    label: string;
    value: string;
    detail: string;
    info: string;
  }[] = [
    {
      icon: Trophy,
      label: `Peak ${periodNoun}`,
      value: peak ? integer(peak[metric]) : '0',
      detail: peak
        ? `${bucketDescription(peak.label, period)} · ${metricLabel.toLowerCase()}`
        : 'No activity yet',
      info: `The ${periodNoun} with the highest ${metricLabel.toLowerCase()} in the chart.`,
    },
    {
      icon: Gauge,
      label: `Average per ${periodNoun}`,
      value: integer(average),
      detail: `${metricLabel.toLowerCase()} across ${series.length} buckets`,
      info: `The average ${metricLabel.toLowerCase()} across all buckets currently shown.`,
    },
    {
      icon: RotateCcw,
      label: 'Returning rate',
      value: percent(returningRate),
      detail: `${integer(current.returning_viewers)} of ${integer(current.viewers)} visitors`,
      info: 'Share of this period\'s viewers whose first recorded view was before the period started.',
    },
    {
      icon: ChartNoAxesCombined,
      label: 'Busiest route',
      value: topRoute ? integer(topRoute.page_views) : '0',
      detail: topRoute ? topRoute.path : 'No views recorded',
      info: 'The route with the most page views in this period.',
    },
  ];

  return (
    <motion.aside
      initial={reducedMotion ? false : { opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45, delay: 0.26, ease: entranceEase }}
      className="flex flex-col rounded-[1.5rem] border border-line bg-sheet p-5 shadow-soft sm:p-6"
    >
      <div className="flex items-start gap-3">
        <span className="grid size-9 shrink-0 place-items-center rounded-xl bg-ink text-paper">
          <Sparkles aria-hidden="true" size={16} strokeWidth={1.8} />
        </span>
        <div>
          <p className={labelStyle}>Signals</p>
          <h2 className="mt-1 font-display text-xl leading-tight tracking-[-0.02em] text-ink">
            What stands out
          </h2>
        </div>
      </div>

      <dl className="mt-4 flex-1 divide-y divide-line">
        {rows.map(({ icon: Icon, label, value, detail, info }) => (
          <div key={label} className="flex items-start gap-3 py-3.5 first:pt-1">
            <Icon
              aria-hidden="true"
              size={15}
              strokeWidth={1.8}
              className="mt-0.5 shrink-0 text-muted"
            />
            <div className="min-w-0 flex-1">
              <dt className="flex items-center gap-1.5 text-[0.6875rem] font-semibold text-ink-soft">
                {label}
                <InfoHint text={info} />
              </dt>
              <dd className="mt-0.5 truncate font-mono text-[0.6875rem] text-muted">
                {detail}
              </dd>
            </div>
            <dd className="shrink-0 font-display text-lg leading-none tabular-nums text-ink">
              {value}
            </dd>
          </div>
        ))}
      </dl>

      <div className="mt-4 rounded-xl border border-line bg-paper px-3.5 py-3">
        <p className="flex items-center gap-2 font-mono text-[0.625rem] uppercase tracking-[0.1em] text-muted">
          <span className="size-1.5 rounded-full bg-lime" aria-hidden="true" />
          Live from the database
        </p>
        <p className="mt-1 text-[0.6875rem] leading-relaxed text-ink-soft">
          Counts refresh every {period === 'all' ? '60 seconds' : '10 seconds'}.{' '}
          {period === 'all' ? 'History includes all stored records.' : 'Day boundaries follow IST.'}
        </p>
      </div>
    </motion.aside>
  );
}

function TopPagesPanel({
  data,
  period,
  pageLimit,
  onPageLimit,
  reducedMotion,
}: {
  data: AdminAnalyticsOut;
  period: Period;
  pageLimit: number;
  onPageLimit: (limit: number) => void;
  reducedMotion: boolean;
}) {
  const totalViews = data.current.page_views;
  const maxViews = data.top_pages[0]?.page_views || 1;
  const periodLabel =
    period === 'all'
      ? 'all time'
      : period === 'day'
        ? 'today'
        : period === 'week'
          ? 'this week'
          : 'this month';

  return (
    <motion.section
      initial={reducedMotion ? false : { opacity: 0, y: 14 }}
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
            <p className={cx('flex items-center gap-1.5', labelStyle)}>
              Popular routes
              <InfoHint text="Routes ranked by total page views in the selected period. Share is the route's slice of all views." />
            </p>
            <h2 className="mt-1 font-display text-[1.5rem] leading-tight tracking-[-0.02em] text-ink">
              Top pages {periodLabel}
            </h2>
            <p className="mt-1 text-[0.75rem] text-muted">
              {integer(data.top_pages_total)} routes with views ·{' '}
              {integer(totalViews)} total views
            </p>
          </div>
        </div>
        <label className="flex min-h-10 items-center justify-between gap-3 rounded-full border border-line bg-paper pl-4 pr-2 text-[0.75rem] font-semibold text-ink-soft sm:justify-start">
          Rows
          <select
            value={pageLimit}
            onChange={(event) => onPageLimit(Number(event.target.value))}
            className="min-h-9 rounded-full bg-transparent px-3 text-ink outline-none focus-visible:ring-2 focus-visible:ring-accent"
            aria-label="Number of top pages to show"
          >
            {PAGE_LIMITS.map((limit) => (
              <option key={limit} value={limit}>
                {limit}
              </option>
            ))}
          </select>
        </label>
      </header>

      {data.top_pages.length ? (
        <div className="overflow-x-auto">
          <table className="w-full min-w-[36rem] border-collapse text-left">
            <thead>
              <tr className="border-b border-line">
                <th scope="col" className="w-12 px-5 py-3 font-mono text-[0.625rem] font-bold uppercase tracking-[0.12em] text-muted sm:px-7">
                  Rank
                </th>
                <th scope="col" className="px-3 py-3 font-mono text-[0.625rem] font-bold uppercase tracking-[0.12em] text-muted">
                  Route
                </th>
                <th scope="col" className="hidden w-28 px-3 py-3 font-mono text-[0.625rem] font-bold uppercase tracking-[0.12em] text-muted sm:table-cell">
                  Share
                </th>
                <th scope="col" className="w-24 px-5 py-3 text-right font-mono text-[0.625rem] font-bold uppercase tracking-[0.12em] text-muted sm:px-7">
                  Views
                </th>
              </tr>
            </thead>
            <tbody>
              {data.top_pages.map((page, index) => {
                const share = totalViews
                  ? (page.page_views / totalViews) * 100
                  : 0;
                const bar = Math.max(2, (page.page_views / maxViews) * 100);
                return (
                  <motion.tr
                    key={page.path}
                    initial={
                      reducedMotion || index > 7 ? false : { opacity: 0, x: -8 }
                    }
                    animate={{ opacity: 1, x: 0 }}
                    transition={{
                      duration: 0.28,
                      delay: Math.min(index * 0.025, 0.18),
                      ease: 'easeOut',
                    }}
                    className="group border-b border-line transition-colors last:border-0 hover:bg-paper/70"
                  >
                    <td className="px-5 py-3.5 sm:px-7">
                      <span
                        className={cx(
                          'grid size-7 place-items-center rounded-lg border font-mono text-[0.6875rem] font-bold tabular-nums',
                          index === 0
                            ? 'border-ink bg-ink text-paper'
                            : index < 3
                              ? 'border-ink/20 bg-tint text-ink'
                              : 'border-line bg-paper text-muted',
                        )}
                      >
                        {index + 1}
                      </span>
                    </td>
                    <td className="min-w-0 px-3 py-3.5">
                      <code className="block truncate text-[0.8125rem] font-medium text-ink sm:text-[0.875rem]">
                        {page.path}
                      </code>
                      <div className="mt-2 h-1 max-w-72 overflow-hidden rounded-full bg-tint">
                        <motion.div
                          initial={reducedMotion ? false : { width: 0 }}
                          animate={{ width: `${bar}%` }}
                          transition={{
                            duration: 0.45,
                            delay: Math.min(index * 0.025, 0.18),
                            ease: entranceEase,
                          }}
                          className="h-full rounded-full bg-accent/75"
                        />
                      </div>
                    </td>
                    <td className="hidden px-3 py-3.5 sm:table-cell">
                      <span className="font-mono text-[0.75rem] font-semibold tabular-nums text-ink-soft">
                        {percent(share)}
                      </span>
                    </td>
                    <td className="px-5 py-3.5 text-right sm:px-7">
                      <span className="font-mono text-[0.8125rem] font-semibold tabular-nums text-ink sm:text-sm">
                        {integer(page.page_views)}
                      </span>
                    </td>
                  </motion.tr>
                );
              })}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="flex flex-col items-center px-5 py-12 text-center">
          <span className="grid size-11 place-items-center rounded-2xl border border-line bg-paper text-muted">
            <Eye aria-hidden="true" size={19} />
          </span>
          <h3 className="mt-3 font-display text-xl text-ink">
            No page views yet
          </h3>
          <p className="mt-1 max-w-sm text-[0.8125rem] leading-relaxed text-ink-soft">
            Routes will appear here as visits are recorded in the database.
          </p>
        </div>
      )}
    </motion.section>
  );
}

function DashboardSkeleton() {
  return (
    <div className="mt-8 space-y-4">
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {[0, 1, 2, 3].map((item) => (
          <Skeleton key={item} className="h-40" />
        ))}
      </div>
      <div className="grid gap-3 lg:grid-cols-[1.15fr_0.85fr]">
        <Skeleton className="h-52" />
        <Skeleton className="h-52" />
      </div>
      <div className="grid gap-3 lg:grid-cols-2">
        <Skeleton className="h-64" />
        <Skeleton className="h-64" />
      </div>
      <div className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_20rem]">
        <Skeleton className="h-[26rem]" />
        <Skeleton className="h-[26rem]" />
      </div>
      <Skeleton className="h-80" />
    </div>
  );
}

export function AdminAnalyticsPage() {
  const me = useMe();
  const prefersReducedMotion = usePrefersReducedMotion();
  const [period, setPeriod] = useState<Period>('day');
  const [metric, setMetric] = useState<ChartMetric>('page_views');
  const [pageLimit, setPageLimit] = useState(50);
  const [includeInternal, setIncludeInternal] = useState(false);
  const analytics = useAdminAnalytics(
    period,
    pageLimit,
    includeInternal,
    Boolean(me.data?.is_admin),
  );

  if (me.isPending) {
    return (
      <main className="mx-auto w-full max-w-[1240px] px-5 py-10 sm:px-6 sm:py-14">
        <KineticTextLoader text="Opening analytics" />
        <Skeleton className="h-12 w-72" />
        <DashboardSkeleton />
      </main>
    );
  }

  if (!me.data?.is_admin) {
    return (
      <main className="mx-auto w-full max-w-[800px] px-5 py-16 sm:px-6">
        <p className={labelStyle}>Admin</p>
        <StaggerText
          as="h1"
          text="Analytics"
          className="mt-2 font-display text-display leading-[1.02] tracking-[-0.03em]"
        />
        <p
          role="alert"
          className="mt-5 rounded-panel border border-line bg-sheet p-5 text-ink-soft"
        >
          Admin access required. Sign in with the GitHub account id listed in
          the backend <code>ADMIN_GITHUB_IDS</code> setting.
        </p>
        <Link
          className="mt-5 inline-flex text-accent underline underline-offset-4"
          to="/"
        >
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

  const metricValues = (key: ChartMetric) => data?.series.map((item) => item[key]) ?? [];

  return (
    <main className="mx-auto w-full max-w-[1280px] px-5 pb-16 pt-9 sm:px-6 sm:pt-14 lg:px-8">
      <motion.header
        initial={prefersReducedMotion ? false : { opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: entranceEase }}
        className="relative overflow-hidden rounded-[1.75rem] border border-ink/10 bg-sheet px-5 py-6 shadow-soft sm:px-8 sm:py-8 lg:px-10"
      >
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 opacity-60 [background-image:linear-gradient(to_right,var(--color-line)_1px,transparent_1px),linear-gradient(to_bottom,var(--color-line)_1px,transparent_1px)] [background-size:34px_34px] [mask-image:linear-gradient(to_bottom,black,transparent)]"
        />
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -right-24 -top-36 size-80 rounded-full border border-ink/[0.06]"
        />
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -right-10 -top-20 size-52 rounded-full border border-ink/[0.06]"
        />
        <div className="relative flex flex-col gap-7 lg:flex-row lg:items-end lg:justify-between">
          <div className="max-w-2xl">
            <div className="flex flex-wrap items-center gap-2">
              <span className="grid size-8 place-items-center rounded-lg bg-ink text-paper">
                <ChartNoAxesCombined aria-hidden="true" size={16} strokeWidth={1.8} />
              </span>
              <p className={labelStyle}>Private workspace</p>
              <span className="text-muted/50">/</span>
              <p className={labelStyle}>Analytics</p>
              <span className="rounded-full border border-line bg-paper px-2.5 py-1 font-mono text-[0.5625rem] font-bold uppercase tracking-[0.12em] text-muted">
                IST
              </span>
            </div>
            <StaggerText
              as="h1"
              text="Site activity"
              className="mt-4 font-display text-[2.75rem] leading-[0.98] tracking-[-0.045em] text-ink sm:text-[3.5rem]"
            />
          </div>

          <div className="flex flex-col gap-3 sm:flex-row sm:items-center lg:justify-end">
            <div className="flex min-h-11 items-center gap-3 rounded-full border border-line bg-paper px-4 py-2.5">
              <span className="relative grid size-2.5 place-items-center">
                <span className="absolute size-2.5 animate-ping rounded-full bg-lime/60 motion-reduce:animate-none" />
                <span className="relative size-2 rounded-full bg-lime" />
              </span>
              <div>
                <p className="text-[0.8125rem] font-semibold leading-tight text-ink">
                  Live · every {period === 'all' ? '60 sec' : '10 sec'}
                </p>
                <p className="mt-0.5 font-mono text-[0.625rem] uppercase tracking-[0.1em] text-muted">
                  {lastUpdated ? `Updated ${lastUpdated} IST` : 'Connecting'}
                </p>
              </div>
            </div>
            <div className="hidden min-h-11 items-center gap-2 rounded-full border border-line bg-paper px-4 py-2.5 text-[0.75rem] font-semibold text-ink-soft sm:flex">
              <Clock aria-hidden="true" size={15} className="text-muted" />
              <IstClock />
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
        <div className="flex flex-wrap items-center gap-2">
          <CalendarDays aria-hidden="true" size={16} className="text-muted" />
          <p className="text-[0.8125rem] text-ink-soft">Reporting period</p>
          <span className="text-muted/50">·</span>
          <p className="font-mono text-[0.625rem] font-bold uppercase tracking-[0.1em] text-muted">
            {period === 'all' ? 'All stored history' : 'IST day boundaries'}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <label className="flex min-h-10 items-center gap-2 rounded-full border border-line bg-paper px-3.5 text-[0.75rem] font-semibold text-ink-soft">
            <input
              type="checkbox"
              checked={includeInternal}
              onChange={(event) => setIncludeInternal(event.target.checked)}
              className="size-4 accent-ink"
            />
            Include internal
          </label>
          <PeriodToggle
            value={period}
            onChange={setPeriod}
            reducedMotion={prefersReducedMotion}
          />
        </div>
      </section>

      {analytics.isError ? (
        <motion.section
          initial={prefersReducedMotion ? false : { opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          role="alert"
          className="mt-7 flex flex-col gap-4 rounded-card border border-danger/25 bg-danger/5 p-5 sm:flex-row sm:items-center sm:justify-between"
        >
          <div>
            <h2 className="font-display text-xl text-ink">
              Analytics couldn’t load
            </h2>
            <p className="mt-1 text-[0.875rem] text-ink-soft">
              {analytics.error.detail}
            </p>
          </div>
          <Button
            size="small"
            variant="secondary"
            onClick={() => void analytics.refetch()}
          >
            Try again
          </Button>
        </motion.section>
      ) : analytics.isPending || !data ? (
        <DashboardSkeleton />
      ) : (
        <>
          <section
            aria-label="Key visitor metrics"
            className="mt-6 grid gap-3 sm:grid-cols-2 xl:grid-cols-4"
          >
            <KpiCard
              label="Active now"
              value={data.online_now}
              note={`${integer(data.online_users)} signed in · last ${data.active_window_minutes} minutes`}
              info={`People with a heartbeat in the last ${data.active_window_minutes} minutes. A signed-in account counts once, even on several devices.`}
              index={0}
              reducedMotion={prefersReducedMotion}
              live
            />
            <KpiCard
              label="Unique visitors"
              value={data.current.unique_visitors}
              note="Active devices from 12 AM IST"
              info="Distinct devices active in this period, counted from 12 AM IST. Includes legacy history; people-aware per-view counts are in Engagement."
              values={data.series.map((item) => item.unique_visitors)}
              color={METRICS[1].color}
              index={1}
              reducedMotion={prefersReducedMotion}
            />
            <KpiCard
              label="Returning"
              value={data.current.returning_visitors}
              note="Devices seen before this period"
              info="Devices whose first-seen date is before this period started. The rest are new to this period."
              values={data.series.map((item) => item.returning_visitors)}
              color={METRICS[2].color}
              index={2}
              reducedMotion={prefersReducedMotion}
            />
            <KpiCard
              label="Page views"
              value={data.current.page_views}
              note="Routes viewed during this period"
              info="Every route view recorded in this period, including internal and legacy views. This is the total count, not a people count."
              values={metricValues('page_views')}
              index={3}
              reducedMotion={prefersReducedMotion}
            />
          </section>

          <section className="mt-3 grid gap-3 lg:grid-cols-[1.15fr_0.85fr]">
            <AudiencePanel
              current={data.current}
              signedInVisitors={data.signed_in_visitors}
              anonymousVisitors={data.anonymous_visitors}
              allTimePeople={data.all_time_people}
              allTimeVisitors={data.all_time_visitors}
              legacyDevices={data.legacy_devices}
              reducedMotion={prefersReducedMotion}
            />
            <CommunityPanel
              data={data}
              period={period}
              reducedMotion={prefersReducedMotion}
            />
          </section>

          <section className="mt-3">
            <EngagementPanel
              data={data}
              reducedMotion={prefersReducedMotion}
            />
          </section>

          <section
            aria-label="Engagement and project insights"
            className="mt-3 grid gap-3 lg:grid-cols-2"
          >
            <ContentInsightsPanel
              data={data}
              period={period}
              reducedMotion={prefersReducedMotion}
            />
            <ProjectOutcomesPanel
              data={data}
              reducedMotion={prefersReducedMotion}
            />
          </section>

          <section className="mt-8 grid gap-4 lg:grid-cols-[minmax(0,1fr)_20rem]">
            <motion.div
              initial={prefersReducedMotion ? false : { opacity: 0, y: 14 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.18, ease: entranceEase }}
              className="rounded-[1.5rem] border border-line bg-sheet p-5 shadow-soft sm:p-7 lg:p-8"
            >
              <div className="flex flex-col gap-5 border-b border-line pb-5 sm:flex-row sm:items-start sm:justify-between">
                <div>
                  <div className="flex items-center gap-2">
                    <Activity aria-hidden="true" size={15} className="text-accent" />
                    <p className={labelStyle}>
                      {period === 'day'
                        ? 'Daily totals · last 30 days'
                        : period === 'all'
                          ? 'Monthly totals · all stored history'
                          : period === 'week'
                          ? 'Weekly totals · last 12 weeks'
                          : 'Monthly totals · last 12 months'}
                    </p>
                  </div>
                  <h2 className="mt-2 font-display text-[1.75rem] leading-tight tracking-[-0.025em] text-ink">
                    Traffic over time
                  </h2>
                </div>
                <MetricToggle
                  value={metric}
                  onChange={setMetric}
                  reducedMotion={prefersReducedMotion}
                />
              </div>
              <ActivityChart
                key={`${period}-${metric}`}
                series={data.series}
                period={period}
                metric={metric}
                reducedMotion={prefersReducedMotion}
              />
            </motion.div>

            <InsightsPanel
              series={data.series}
              current={data.current}
              period={period}
              metric={metric}
              topPages={data.top_pages}
              reducedMotion={prefersReducedMotion}
            />
          </section>

          <TopPagesPanel
            data={data}
            period={period}
            pageLimit={pageLimit}
            onPageLimit={setPageLimit}
            reducedMotion={prefersReducedMotion}
          />

          <details className="group mt-4 rounded-xl border border-line bg-paper px-4 py-3.5 open:bg-sheet sm:px-5">
            <summary className="flex cursor-pointer list-none items-center gap-2 text-[0.75rem] font-semibold text-ink marker:hidden [&::-webkit-details-marker]:hidden">
              <Info aria-hidden="true" size={15} className="shrink-0 text-muted" />
              How these numbers are counted
              <ChevronDown
                aria-hidden="true"
                size={15}
                className="ml-auto text-muted transition-transform duration-200 group-open:rotate-180"
              />
            </summary>
            <p className="mt-3 border-t border-line pt-3 text-[0.8125rem] leading-relaxed text-ink-soft">
              {data.history_note} New users count accounts created inside the
              IST bucket. Admin accounts are excluded unless “Include internal”
              is checked.
            </p>
          </details>

          <p className="mt-5 text-center font-mono text-[0.625rem] uppercase tracking-[0.12em] text-muted">
            Aggregate data from the MANABI database · India Standard Time
          </p>
        </>
      )}
    </main>
  );
}
