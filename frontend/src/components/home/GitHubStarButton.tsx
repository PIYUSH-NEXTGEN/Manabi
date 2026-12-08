import { Star } from 'lucide-react';
import { cx } from '@/lib/cx';
import { GITHUB_REPO_URL, useGitHubStars } from '@/hooks/useGitHubStars';

interface GitHubStarButtonProps {
  className?: string;
}

export function GitHubStarButton({ className }: GitHubStarButtonProps) {
  const { data, isPending } = useGitHubStars();
  const count =
    typeof data === 'number' ? data.toLocaleString() : isPending ? '…' : '—';

  return (
    <a
      href={GITHUB_REPO_URL}
      target="_blank"
      rel="noreferrer noopener"
      title="Open the Manabi repository on GitHub"
      aria-label={`Star Manabi on GitHub${
        typeof data === 'number' ? ` (${count} stars)` : ''
      }`}
      className={cx(
        'press group inline-flex h-10 items-center gap-2 rounded-full border border-ink/15 bg-paper/85 px-3.5 text-[0.8125rem] font-semibold leading-none tracking-[-0.01em] text-ink shadow-soft backdrop-blur-xl transition-colors hover:border-ink/30 hover:bg-paper',
        className,
      )}
    >
      <span>Star on GitHub</span>
      <Star
        aria-hidden
        size={14}
        strokeWidth={2.4}
        fill="currentColor"
        className="text-accent transition-transform duration-200 group-hover:-translate-y-0.5 group-hover:rotate-[-8deg] motion-reduce:transition-none motion-reduce:group-hover:transform-none"
      />
      <span
        aria-live="polite"
        className="min-w-[4ch] text-right font-mono text-[0.75rem] font-bold tabular-nums text-ink-soft"
      >
        {count}
      </span>
    </a>
  );
}
