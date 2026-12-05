import { useMemo, useState } from 'react';
import { useLocation, useSearchParams } from 'react-router-dom';
import { motion } from 'motion/react';
import { cx } from '@/lib/cx';
import { EASE_SNAP } from '@/design/motion';
import { buttonClasses, Skeleton } from '@/design/primitives';
import { ProblemCard } from '@/components/problems/ProblemCard';
import { FilterSelect } from '@/components/problems/FilterSelect';
import { ProjectSearch } from '@/components/problems/ProjectSearch';
import {
  EmptyState,
  HighlightGrid,
  KineticTextLoader,
  StaggerText,
} from '@/components/vengeance';
import { useFacets } from '@/hooks/useFacets';
import { useStats } from '@/hooks/useStats';
import { discoverSeedFor } from '@/lib/discoverSeed';
import {
  fieldLabel,
  isActiveField,
  UPCOMING_FIELD_VALUES,
} from '@/lib/fields';
import { useInfiniteProblems } from '@/hooks/useInfiniteProblems';

type GoalKey = 'resume' | 'hackathon' | 'learning';

const GOAL_OPTIONS: { value: GoalKey; label: string }[] = [
  { value: 'resume', label: 'Resume' },
  { value: 'hackathon', label: 'Hackathon' },
  { value: 'learning', label: 'Learning' },
];

function BoardSkeletons() {
  return (
    <div className="flex flex-col gap-3">
      <KineticTextLoader text="Indexing board" />
      <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
        {Array.from({ length: 6 }, (_, index) => (
        <div
          key={index}
          className="overflow-hidden rounded-card border border-line bg-sheet"
        >
          <div className="flex items-center justify-between border-b border-line px-4 py-3">
            <Skeleton className="h-2.5 w-16" />
            <Skeleton className="h-2.5 w-8" />
          </div>
          <div className="p-5">
            <Skeleton className="mb-2 h-2.5 w-20" />
            <Skeleton className="mb-3 h-6 w-4/5" />
            <Skeleton className="mb-2 h-3 w-full" />
            <Skeleton className="h-3 w-2/3" />
          </div>
        </div>
        ))}
      </div>
    </div>
  );
}

export function ProblemBoardPage() {
  const location = useLocation();
  const [searchParams, setSearchParams] = useSearchParams();
  const q = searchParams.get('q') ?? '';
  const fieldParam = searchParams.get('field') ?? '';
  const field = isActiveField(fieldParam) ? fieldParam : '';
  const source = searchParams.get('source') ?? '';
  const goalParam = searchParams.get('goal');
  const goal =
    GOAL_OPTIONS.find((option) => option.value === goalParam)?.value ?? '';
  const facets = useFacets({ q, field, source, goal: goal || undefined });
  const showDifficulty = goal === 'learning';
  const difficulty = showDifficulty
    ? searchParams.get('difficulty') ?? ''
    : '';

  const [discoverSeed] = useState(() => discoverSeedFor(location.key));
  // The query key is hashed structurally by React Query, so a fresh object
  // here is stable; no memo/indirect dependency string is needed.
  const filters = {
    q,
    field,
    source,
    difficulty,
    goal: goal || undefined,
    sort: 'discover' as const,
    seed: discoverSeed,
  };

  const board = useInfiniteProblems(filters);
  const stats = useStats();
  const problems = board.data?.pages.flatMap((page) => page.items) ?? [];
  // The unfiltered board and the home page describe the same catalogue, so
  // both read its unique-idea count from /api/stats. Filtered views still use
  // the list total, which is scoped to the current filters.
  const showingWholeIndex = !q && !field && !source && !difficulty && !goal;
  const listTotal = board.data?.pages[0]?.total ?? 0;
  const total = showingWholeIndex
    ? stats.data?.problems ?? listTotal
    : listTotal;
  const countReady = showingWholeIndex
    ? Boolean(stats.data) || stats.isError
    : Boolean(board.data);
  const goalCounts = new Map(
    (facets.data?.goals ?? []).map((facet) => [facet.value, facet.count]),
  );
  const goalLabel = GOAL_OPTIONS.find((option) => option.value === goal)?.label;
  const hasFilters = Boolean(q || field || source || difficulty);
  const fieldOptions = useMemo(
    () => [
      ...(facets.data?.fields ?? []),
      ...UPCOMING_FIELD_VALUES.map((value) => ({
        value,
        disabled: true,
        hint: 'coming soon',
      })),
    ],
    [facets.data?.fields],
  );

  function setParam(key: string, value: string) {
    setSearchParams((prev) => {
      const next = new URLSearchParams(prev);
      if (value) {
        next.set(key, value);
      } else {
        next.delete(key);
      }
      return next;
    });
  }

  function selectGoal(value: GoalKey | '') {
    setSearchParams((prev) => {
      const next = new URLSearchParams(prev);
      if (value) {
        next.set('goal', value);
      } else {
        next.delete('goal');
      }
      if (value !== 'learning') next.delete('difficulty');
      return next;
    });
  }

  function clearFilters() {
    setSearchParams({});
  }

  return (
    <main className="border-b border-line bg-paper">
      <div className="mx-auto w-full max-w-[1280px] px-5 py-12 sm:px-6 md:py-16">
        <header className="max-w-2xl">
          <StaggerText
            as="h1"
            text="Projects Ideas"
            className="font-display text-display leading-[1.02] tracking-[-0.03em] text-ink"
          />
          <p className="mt-4 text-lead leading-relaxed text-ink-soft">
            Every project is reviewed by the MANABI team. Filter it down, pick
            the one you can finish, and build the thing.
          </p>
        </header>

        <section
          aria-label="Search and filters"
          className="mt-8 border-y border-line py-5"
        >
          <div
            className={cx(
              'grid gap-4 sm:grid-cols-2',
              showDifficulty
                ? 'lg:grid-cols-[minmax(0,1.4fr)_repeat(2,minmax(0,1fr))]'
                : 'lg:grid-cols-[minmax(0,1.4fr)_minmax(0,1fr)]',
            )}
          >
            <ProjectSearch
              value={q}
              onChange={(value) => setParam('q', value)}
            />
            <FilterSelect
              label="Field"
              value={field}
              onChange={(value) => setParam('field', value)}
              options={fieldOptions}
              labelFor={fieldLabel}
            />
            {showDifficulty ? (
              <FilterSelect
                label="Difficulty"
                value={difficulty}
                onChange={(value) => setParam('difficulty', value)}
                options={facets.data?.difficulties ?? []}
              />
            ) : null}
          </div>

          <div className="mt-5 flex flex-col gap-2">
            <span className="text-sm text-muted">Goal</span>
            <HighlightGrid
              label="Goal"
              columns={3}
              className="max-w-xl"
              items={GOAL_OPTIONS.map((option) => {
                const active = goal === option.value;
                const count = goalCounts.get(option.value) ?? 0;
                return {
                  id: option.value,
                  label: option.label,
                  active,
                  meta: board.data
                    ? `${count} ${count === 1 ? 'idea' : 'ideas'}`
                    : 'Counting…',
                  onSelect: () => selectGoal(active ? '' : option.value),
                };
              })}
            />
          </div>
        </section>

        <div className="mt-6 flex flex-wrap items-start justify-between gap-3">
          <div className="max-w-2xl">
            <p className="text-sm text-ink" role="status">
              {countReady
                ? `${total} ${total === 1 ? 'idea' : 'ideas'} in the ${
                    goalLabel ? `${goalLabel.toLowerCase()} track` : 'index'
                  }`
                : 'Counting…'}
            </p>
            {countReady ? (
              <p className="mt-1 text-sm leading-relaxed text-muted">
                {goalLabel
                  ? 'Some of these ideas can also be in another track.'
                  : 'Each idea can be in more than one track, so the track counts add up to more than this total.'}
              </p>
            ) : null}
          </div>
          {hasFilters ? (
            <button
              type="button"
              onClick={clearFilters}
              className="text-sm text-ink underline decoration-line underline-offset-4 transition-colors hover:decoration-ink"
            >
              Clear filters
            </button>
          ) : null}
        </div>

        {board.isPending || board.isPlaceholderData ? (
          <div className="mt-6">
            <BoardSkeletons />
          </div>
        ) : null}

        {board.isError && !board.isPlaceholderData && !board.data ? (
          <section role="alert" className="mt-6 border-y border-line py-6">
            <p className="max-w-2xl text-body leading-relaxed text-ink-soft">
              The board could not be loaded. That is almost certainly a backend
              or network problem and it will not fix itself by refreshing
              faster.
            </p>
            <button
              type="button"
              onClick={() => board.refetch()}
              className={cx(buttonClasses('primary'), 'mt-4')}
            >
              Try again
            </button>
          </section>
        ) : null}

        {board.data &&
        problems.length === 0 &&
        (!goal ? hasFilters : true) ? (
          <EmptyState
            role="note"
            className="mt-6"
            title={
              goal
                ? 'No projects in this track yet'
                : 'Nothing in the index matches those filters yet.'
            }
            description={
              goal ? (
                <>
                  New briefs land here as soon as they&apos;re tagged for the{' '}
                  {goal === 'resume'
                    ? 'resume'
                    : goal === 'hackathon'
                      ? 'hackathon'
                      : 'learning'}{' '}
                  track.
                </>
              ) : (
                'Clear one or two filters and look again.'
              )
            }
          />
        ) : null}

        {problems.length > 0 ? (
          <div className="mt-6 grid items-stretch gap-5 sm:grid-cols-2 xl:grid-cols-3">
            {problems.map((problem, index) => (
              <motion.div
                key={problem.id}
                initial={{ opacity: 0, y: 14 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{
                  // A short stagger suggests the grid filling in without making
                  // the last card wait a third of a second after the data.
                  duration: 0.26,
                  delay: Math.min(index * 0.02, 0.1),
                  ease: EASE_SNAP,
                }}
                className="h-full min-w-0"
              >
                <ProblemCard problem={problem} className="h-full" />
              </motion.div>
            ))}
          </div>
        ) : null}

        {board.hasNextPage ? (
          <div className="mt-10 flex justify-center">
            <button
              type="button"
              onClick={() => board.fetchNextPage()}
              disabled={board.isFetchingNextPage}
              className={buttonClasses('primary')}
            >
              {board.isFetchingNextPage ? 'Loading…' : 'Load more'}
            </button>
          </div>
        ) : null}
      </div>
    </main>
  );
}
