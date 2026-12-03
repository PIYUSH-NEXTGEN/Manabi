import type { AnchorHTMLAttributes, ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { cx } from '@/lib/cx';

interface LineHoverLinkProps
  extends Omit<AnchorHTMLAttributes<HTMLAnchorElement>, 'href'> {
  to?: string;
  href?: string;
  children: ReactNode;
  variant?: 'slide' | 'double' | 'grow';
}

/**
 * Vengeance UI's LineHoverLink, adapted so the same underline treatment works
 * for both React Router destinations and external links.
 */
export function LineHoverLink({
  to,
  href,
  children,
  variant = 'slide',
  className,
  ...rest
}: LineHoverLinkProps) {
  const classes = cx(
    'v-line-link',
    variant !== 'slide' && `v-line-link--${variant}`,
    className,
  );

  if (to) {
    return (
      <Link to={to} className={classes} {...rest}>
        {children}
      </Link>
    );
  }

  return (
    <a href={href} className={classes} {...rest}>
      {children}
    </a>
  );
}
