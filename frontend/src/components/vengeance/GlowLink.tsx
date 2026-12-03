import type { AnchorHTMLAttributes, ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { cx } from '@/lib/cx';

interface GlowLinkProps
  extends Omit<AnchorHTMLAttributes<HTMLAnchorElement>, 'href' | 'children'> {
  to?: string;
  href?: string;
  children: ReactNode;
  icon?: ReactNode;
}

/**
 * Vengeance UI's RadialGlowButton, adapted as a link with Manabi's accent
 * tokens. The glow is CSS-only and stops under reduced motion.
 */
export function GlowLink({
  to,
  href,
  children,
  icon,
  className,
  ...rest
}: GlowLinkProps) {
  const classes = cx(
    'v-glow-link inline-flex items-center justify-center gap-2 rounded-full px-6 py-3.5 text-[0.875rem] font-semibold',
    className,
  );

  const body = (
    <span className="relative z-10 flex items-center gap-2">
      {children}
      {icon}
    </span>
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
