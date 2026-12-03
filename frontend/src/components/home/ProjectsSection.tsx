import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { AnimatePresence, motion } from 'motion/react';
import { ArrowRight, ArrowUpRight } from 'lucide-react';
import type { ProblemSummary } from '@/api/client';
import { EASE_SNAP } from '@/design/motion';
import { cx } from '@/lib/cx';
import { usePrefersReducedMotion } from '@/lib/usePrefersReducedMotion';
import { useProblems } from '@/hooks/useProblems';
import { useStats } from '@/hooks/useStats';
import { usePresence } from '@/hooks/usePresence';
import { fieldLabel } from '@/lib/fields';
import { CountUp } from './CountUp';

const SHOWCASE_COUNT = 3;
const SHOWCASE_POOL = 24;
const SHOWCASE_CURSOR_KEY = 'manabi:brief-showcase-cursor';
const CYCLE_MS = 3000;

/** Black, white, and gray palette: off-white ground, light borders, charcoal text. */
const INK = 'text-[#1a1a1a] dark:text-ink';
const BODY = 'text-[#333333] dark:text-ink-soft';
const MUTED = 'text-[#6b6b6b] dark:text-muted';

const CATEGORIES = ['Learning', 'Hackathons', 'Resume'];

function seededRandom(seed: number) {
  let state = seed >>> 0;
  return () => {
    state = (state * 1_664_525 + 1_013_904_223) >>> 0;
    return state / 4_294_967_296;
  };
}

function shuffle<T>(items: T[], seed: number): T[] {
  const pool = [...items];
  const random = seededRandom(seed);
  for (let index = pool.length - 1; index > 0; index -= 1) {
    const swap = Math.floor(random() * (index + 1));
    [pool[index], pool[swap]] = [pool[swap], pool[index]];
  }
  return pool;
}

function nextShowcase(items: ProblemSummary[], count: number): ProblemSummary[] {
  if (items.length <= count) return items;
  const shuffled = shuffle(items, Math.floor(Math.random() * 2 ** 32));
  let cursor = 0;
  try {
    cursor = Number(sessionStorage.getItem(SHOWCASE_CURSOR_KEY)) || 0;
  } catch {
    cursor = 0;
  }
  const picked = Array.from(
    { length: count },
    (_, offset) => shuffled[(cursor + offset) % shuffled.length],
  );
  try {
    sessionStorage.setItem(
      SHOWCASE_CURSOR_KEY,
      String((cursor + count) % shuffled.length),
    );
  } catch {
    // Private mode can block storage; the carousel still works per visit.
  }
  return picked;
}

const DIFFICULTY_FILL: Record<ProblemSummary['difficulty'], number> = {
  beginner: 1,
  intermediate: 2,
  advanced: 3,
};

function pad(value: number) {
  return String(value).padStart(2, '0');
}

function DifficultyMeter({ level }: { level: ProblemSummary['difficulty'] }) {
  return (
    <span className="flex shrink-0 items-center gap-2">
      <span aria-hidden className="flex gap-1">
        {Array.from({ length: 3 }, (_, index) => (
          <span
            key={index}
            className={cx(
              'block h-1.5 w-5 rounded-full',
              index < DIFFICULTY_FILL[level] ? 'bg-ink' : 'bg-ink/15',
            )}
          />
        ))}
      </span>
      <span className="font-mono text-label font-bold uppercase tracking-[0.14em] text-muted">
        {level}
      </span>
    </span>
  );
}

function StatValue({ value }: { value?: number }) {
  if (value == null) {
    return <span aria-hidden>–</span>;
  }
  return <CountUp value={value} />;
}

function PresenceLine() {
  const presence = usePresence();
  const online = presence.data?.online;
  const total = presence.data?.total;

  return (
    <p
      aria-live="polite"
      className="flex flex-wrap items-center gap-x-5 gap-y-1.5 font-mono text-label font-bold uppercase tracking-[0.12em] text-muted sm:justify-end"
    >
      <span className="inline-flex items-center gap-2">
        <span aria-hidden className="presence-bars shrink-0">
          <span />
          <span />
          <span />
        </span>
        {online == null ? 'Checking who is here' : `${online} online now`}
      </span>
      <span>
        {total == null
          ? 'All-time visitors'
          : `${total.toLocaleString()} all-time visitors`}
      </span>
    </p>
  );
}

function BriefCarousel() {
  const query = useProblems({
    sort: 'popular',
    limit: SHOWCASE_POOL,
  });
  const reduced = usePrefersReducedMotion();
  const [items, setItems] = useState<ProblemSummary[]>([]);
  const [index, setIndex] = useState(0);
  const [held, setHeld] = useState(false);
  const [manualPause, setManualPause] = useState(false);

  useEffect(() => {
    if (!query.data) return;
    setItems(nextShowcase(query.data.items, SHOWCASE_COUNT));
  }, [query.data]);

  const count = items.length;
  const loading =
    query.isLoading ||
    ((query.data?.items.length ?? 0) > 0 && items.length === 0);
  const paused = held || manualPause;

  useEffect(() => {
    if (paused || reduced || count < 2) return;
    const timer = window.setTimeout(() => {
      setIndex((value) => (value + 1) % count);
    }, CYCLE_MS);
    return () => window.clearTimeout(timer);
  }, [paused, reduced, count, index]);

  const current = count > 0 ? index % count : 0;
  const active = count > 0 ? items[current] : null;

  return (
    <figure
      className="relative mx-auto w-full max-w-[560px]"
      onMouseEnter={() => setHeld(true)}
      onMouseLeave={() => setHeld(false)}
      onFocus={() => setHeld(true)}
      onBlur={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget as Node | null)) {
          setHeld(false);
        }
      }}
    >
      <div className="overflow-hidden rounded-[2rem] border border-[#e0e0e0] bg-white shadow-lift transition-shadow duration-300 hover:shadow-[0_38px_90px_-42px_rgba(10,11,13,0.38)] dark:border-line dark:bg-sheet motion-reduce:transition-none">
        <div className="flex items-center justify-between gap-3 border-b border-[#e0e0e0] px-4 py-3.5 dark:border-line sm:px-6 sm:py-4">
          <span className="flex items-center gap-2 font-mono text-label font-bold uppercase tracking-[0.16em] text-[#333333] dark:text-ink-soft">
            <span aria-hidden className="size-2 rounded-full bg-[#1a1a1a] dark:bg-ink" />
            Live brief
          </span>
          <span className="font-mono text-label font-bold uppercase tabular-nums tracking-[0.14em] text-[#6b6b6b] dark:text-muted">
            {count > 0 ? `${pad(current + 1)} / ${pad(count)}` : 'Index'}
          </span>
        </div>

        <div
          className="flex min-h-[330px] flex-col p-5 sm:min-h-[360px] sm:p-8"
          aria-busy={loading}
        >
          {loading ? (
            <div className="space-y-3" aria-hidden>
              <div className="flex items-center justify-between">
                <div className="skeleton h-5 w-24 rounded-full" />
                <div className="skeleton h-2.5 w-28" />
              </div>
              <div className="skeleton mt-5 h-8 w-11/12" />
              <div className="skeleton h-8 w-3/4" />
              <div className="skeleton mt-4 h-3 w-full" />
              <div className="skeleton h-3 w-5/6" />
              <div className="skeleton mt-auto h-16 w-full" />
            </div>
          ) : active ? (
            <AnimatePresence mode="wait" initial={false}>
              <motion.div
                key={active.id}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -8 }}
                transition={{ duration: reduced ? 0 : 0.38, ease: EASE_SNAP }}
                className="flex flex-1 flex-col"
              >
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <span className="rounded-full bg-[#1a1a1a] px-3 py-1 font-mono text-label font-bold uppercase tracking-[0.12em] text-white dark:bg-ink dark:text-paper">
                    {fieldLabel(active.field)}
                  </span>
                  <DifficultyMeter level={active.difficulty} />
                </div>

                <Link
                  to={`/problems/${active.id}`}
                  className="group/brief mt-5 block"
                >
                  <h3 className="font-display text-[1.5rem] leading-[1.08] tracking-[-0.03em] text-[#1a1a1a] dark:text-ink sm:text-[2rem]">
                    {active.title}
                  </h3>
                  <p className="mt-3 line-clamp-3 text-body leading-relaxed text-[#333333] dark:text-ink-soft">
                    {active.summary}
                  </p>
                </Link>

                {active.tech_tags.length > 0 ? (
                  <ul className="mt-4 flex flex-wrap gap-1.5">
                    {active.tech_tags.slice(0, 4).map((tag) => (
                      <li
                        key={tag}
                        className="rounded-full border border-[#e0e0e0] px-2.5 py-0.5 font-mono text-label font-bold uppercase tracking-[0.1em] text-[#333333] dark:border-line dark:text-ink-soft"
                      >
                        {tag}
                      </li>
                    ))}
                  </ul>
                ) : null}

                <div className="mt-auto flex flex-wrap items-center justify-between gap-x-4 gap-y-2 border-t border-[#e0e0e0] pt-4 dark:border-line">
                  <span className="flex flex-wrap items-center gap-x-3 gap-y-1 font-mono text-label font-bold uppercase tracking-[0.13em] text-[#6b6b6b] dark:text-muted">
                    {active.project_count > 0 ? (
                      <span>{active.project_count} built</span>
                    ) : null}
                  </span>
                  <Link
                    to={`/problems/${active.id}`}
                    className="flex items-center gap-1 text-[0.8125rem] font-semibold text-[#1a1a1a] transition-colors hover:text-[#6b6b6b] dark:text-ink dark:hover:text-muted"
                  >
                    Open brief
                    <ArrowUpRight
                      aria-hidden
                      size={13}
                      strokeWidth={2.6}
                      className="transition-transform duration-200 group-hover/brief:-translate-y-0.5 group-hover/brief:translate-x-0.5"
                    />
                  </Link>
                </div>
              </motion.div>
            </AnimatePresence>
          ) : (
            <div className="flex flex-1 flex-col">
              <p className="font-mono text-label font-bold uppercase tracking-[0.16em] text-[#6b6b6b] dark:text-muted">
                The index
              </p>
              <p className="mt-2 font-display text-[1.5rem] leading-snug text-[#1a1a1a] dark:text-ink">
                Couldn’t load briefs
              </p>
              <p className="mt-3 max-w-xs text-body leading-relaxed text-[#333333] dark:text-ink-soft">
                The board didn’t load just now. Try opening it again in a moment.
              </p>
              <Link
                to="/problems"
                className="mt-auto inline-flex w-fit items-center gap-1.5 rounded-full border border-[#e0e0e0] bg-white px-4 py-2.5 text-[0.8125rem] font-semibold text-[#1a1a1a] transition-colors hover:border-[#6b6b6b] dark:border-line dark:bg-sheet dark:text-ink dark:hover:border-ink/25"
              >
                Open the board
                <ArrowUpRight aria-hidden size={12} strokeWidth={2.6} />
              </Link>
            </div>
          )}
        </div>

        <figcaption className="flex items-center gap-3 border-t border-[#e0e0e0] px-4 py-3.5 dark:border-line sm:px-6">
          {count > 1 ? (
            <>
              <span
                className="flex flex-1 items-center gap-1.5"
                role="group"
                aria-label="Choose a brief"
              >
                {items.map((item, itemIndex) => {
                  const isActive = itemIndex === current;
                  return (
                    <button
                      key={item.id}
                      type="button"
                      onClick={() => setIndex(itemIndex)}
                      aria-label={`Show brief ${pad(itemIndex + 1)}: ${item.title}`}
                      aria-pressed={isActive}
                      className="group/tick relative flex-1 py-2.5"
                    >
                      <span
                        className={cx(
                          'block h-1 rounded-full transition-colors duration-150',
                          isActive
                            ? 'bg-[#b2b2b2] dark:bg-ink/30'
                            : 'bg-[#e0e0e0] group-hover/tick:bg-[#b2b2b2] dark:bg-tint dark:group-hover/tick:bg-ink/25',
                        )}
                      />
                      {isActive ? (
                        paused || reduced ? (
                          <span className="absolute inset-x-0 top-2.5 h-1 rounded-full bg-[#1a1a1a] dark:bg-ink" />
                        ) : (
                          <motion.span
                            key={item.id}
                            aria-hidden
                            className="absolute left-0 top-2.5 h-1 rounded-full bg-[#1a1a1a] dark:bg-ink"
                            initial={{ width: '0%' }}
                            animate={{ width: '100%' }}
                            transition={{ duration: CYCLE_MS / 1000, ease: 'linear' }}
                          />
                        )
                      ) : null}
                    </button>
                  );
                })}
              </span>
              <button
                type="button"
                onClick={() => setManualPause((value) => !value)}
                className="shrink-0 rounded-full px-2 py-1 text-[0.75rem] font-semibold text-[#6b6b6b] underline underline-offset-4 transition-colors hover:text-[#1a1a1a] dark:text-muted dark:hover:text-ink"
              >
                {manualPause ? 'Play' : 'Pause'}
              </button>
            </>
          ) : (
            <span className="font-mono text-label font-bold uppercase tracking-[0.14em] text-[#6b6b6b] dark:text-muted">
              Live index
            </span>
          )}
        </figcaption>
      </div>
    </figure>
  );
}

export function ProjectsSection() {
  const stats = useStats();
  const reduced = usePrefersReducedMotion();

  return (
    <section
      id="index"
      className="relative scroll-mt-6 border-b border-line bg-paper py-16 sm:py-20 md:py-28"
    >
      <div className="relative mx-auto w-full max-w-[1280px] px-5 sm:px-6 lg:px-8">
        <div className="border-b border-[#e0e0e0] pb-6 sm:pb-8 dark:border-line">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
            <div className="max-w-3xl">
              <p className={`font-mono text-label font-bold uppercase tracking-[0.18em] ${MUTED}`}>
                <span className={INK}>02</span> / The project board
              </p>
              <h2 className={`mt-3 text-balance font-display text-display leading-[1.03] tracking-[-0.03em] ${INK}`}>
                Find a project worth{' '}
                <span className="relative isolate inline-block whitespace-nowrap">
                  <span
                    aria-hidden
                    className="absolute inset-x-0 bottom-1 -z-10 h-3 rounded-full bg-[#e0e0e0] dark:bg-ink/10"
                  />
                  building.
                </span>
              </h2>
            </div>
            <PresenceLine />
          </div>
        </div>

        <div className="mt-8 grid gap-10 sm:mt-10 sm:gap-12 lg:grid-cols-[0.95fr_1.05fr] lg:items-stretch lg:gap-16">
          <motion.div
            initial={reduced ? false : { opacity: 0, y: 18 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.2 }}
            transition={{ duration: reduced ? 0 : 0.45, ease: EASE_SNAP }}
            className="flex flex-col justify-between gap-8"
          >
            <p className={`max-w-lg text-lead leading-relaxed ${BODY}`}>
              Real problems with a full brief, a difficulty level, and a clear
              path to finish. Pick one, build it, and show the work.
            </p>

            <div className="flex flex-col gap-6">
              <div>
                <p className={`font-mono text-label font-bold uppercase tracking-[0.14em] ${MUTED}`}>
                  Project ideas
                </p>
                <p className={`mt-1.5 font-display text-[2.75rem] leading-[0.85] tracking-[-0.04em] sm:text-[3.25rem] ${INK}`}>
                  <StatValue value={stats.data?.problems} />
                </p>
              </div>

              <div>
                <p className={`font-mono text-label font-bold uppercase tracking-[0.14em] ${MUTED}`}>
                  Divided into 3 categories
                </p>
                <p className={`mt-2 text-[0.9375rem] font-semibold ${BODY}`}>
                  {CATEGORIES.join(' · ')}
                </p>
              </div>
            </div>

            <div>
              <p className={`font-mono text-label font-bold uppercase tracking-[0.14em] ${MUTED}`}>
                Each brief includes
              </p>
              <p className={`mt-2 max-w-sm text-[0.8125rem] leading-relaxed ${BODY}`}>
                A summary, who it affects, suggested approaches, tech tags, and
                a time estimate.
              </p>
            </div>

            <div className="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-center sm:gap-x-4 sm:gap-y-3">
              <Link
                to="/problems"
                className="press group inline-flex w-full items-center justify-center gap-2 rounded-full bg-[#1a1a1a] px-5 py-3.5 text-[0.875rem] font-semibold text-white transition-colors hover:bg-black dark:bg-ink dark:text-paper dark:hover:bg-ink/90 sm:w-auto"
              >
                Browse all projects
                <ArrowRight
                  aria-hidden
                  size={15}
                  strokeWidth={2.5}
                  className="transition-transform duration-200 group-hover:translate-x-0.5"
                />
              </Link>
              <Link
                to="/about"
                className="group inline-flex items-center justify-center gap-1.5 rounded-full px-3 py-3 text-[0.875rem] font-semibold text-[#333333] transition-colors hover:bg-[#e0e0e0]/60 hover:text-[#1a1a1a] dark:text-ink-soft dark:hover:bg-tint dark:hover:text-ink"
              >
                <span className="relative">
                  How the platform works
                  <span
                    aria-hidden
                    className="absolute inset-x-0 -bottom-0.5 h-px origin-left scale-x-0 bg-current transition-transform duration-300 group-hover:scale-x-100 motion-reduce:transition-none"
                  />
                </span>
                <ArrowUpRight
                  aria-hidden
                  size={14}
                  strokeWidth={2.4}
                  className="transition-transform duration-300 group-hover:-translate-y-0.5 group-hover:translate-x-0.5 motion-reduce:transition-none"
                />
              </Link>
            </div>
          </motion.div>

          <BriefCarousel />
        </div>
      </div>
    </section>
  );
}
