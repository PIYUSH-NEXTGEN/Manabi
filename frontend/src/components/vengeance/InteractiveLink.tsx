import type { AnchorHTMLAttributes, ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { cx } from '@/lib/cx';

interface InteractiveLinkProps
  extends Omit<AnchorHTMLAttributes<HTMLAnchorElement>, 'href' | 'children'> {
  to?: string;
  href?: string;
  children: ReactNode;
  tone?: 'ink' | 'outline';
}

const TONE_CLASSES = {
  ink: 'border-transparent bg-ink text-paper hover:bg-ink/95',
  outline: 'border-line bg-paper text-ink hover:border-ink/25 hover:bg-tint',
} as const;

/**
 * Vengeance UI's InteractiveHoverButton, adapted as a router-aware link. The
 * visible label is only rendered once so link names and getByText stay stable.
 */
export function InteractiveLink({
  to,
  href,
  children,
  tone = 'ink',
  className,
  ...rest
}: InteractiveLinkProps) {
  const classes = cx(
    'group relative inline-flex items-center justify-center overflow-hidden rounded-full border px-7 py-4 text-[0.9375rem] font-semibold transition-colors',
    TONE_CLASSES[tone],
    className,
  );

  const body = (
    <>
      <span
        aria-hidden
        className={cx(
          'absolute left-6 top-1/2 size-2 -translate-y-1/2 rounded-full transition-transform duration-300 ease-out group-hover:scale-[28]',
          tone === 'ink' ? 'bg-paper/25' : 'bg-ink/10',
        )}
      />
      <span className="relative z-10 flex items-center gap-2">
        {children}
        <ArrowRight
          aria-hidden
          size={16}
          strokeWidth={2.4}
          className="transition-transform duration-300 group-hover:translate-x-0.5"
        />
      </span>
    </>
  );

  if (to) {
    return (
      <Link to={to} className={classes} {...rest}>
        {body}
      </Link>
    );
  }

  return (
    <a href={href} className={classes} {...rest}>
      {body}
    </a>
  );
}
