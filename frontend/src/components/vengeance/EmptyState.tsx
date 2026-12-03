import type { ReactNode } from 'react';
import { cx } from '@/lib/cx';

interface EmptyStateProps {
  icon?: ReactNode;
  title: string;
  description?: ReactNode;
  action?: ReactNode;
  className?: string;
  role?: 'status' | 'note';
}

/**
 * Vengeance UI's Empty, adapted to Manabi's quiet editorial surfaces.
 */
export function EmptyState({
  icon,
  title,
  description,
  action,
  className,
  role = 'status',
}: EmptyStateProps) {
  return (
    <div
      role={role}
      className={cx(
        'flex flex-col items-center justify-center gap-3 rounded-panel border border-dashed border-line bg-sheet/60 px-6 py-10 text-center',
        className,
      )}
    >
      {icon ? (
        <span
          aria-hidden
          className="grid size-11 place-items-center rounded-full border border-line bg-tint text-ink-soft"
        >
          {icon}
        </span>
      ) : null}
      <div className="space-y-1">
        <h2 className="font-display text-[1.0625rem] text-ink">{title}</h2>
        {description ? (
          <p className="mx-auto max-w-[36ch] text-[0.875rem] leading-relaxed text-ink-soft">
            {description}
          </p>
        ) : null}
      </div>
      {action ? <div className="mt-1">{action}</div> : null}
    </div>
  );
}
