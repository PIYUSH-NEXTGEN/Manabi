import type { CSSProperties, ReactNode } from 'react';
import { cx } from '@/lib/cx';

interface GlowBorderCardProps {
  children: ReactNode;
  className?: string;
  animationDuration?: number;
  paused?: boolean;
  borderRadius?: string;
}

/**
 * Vengeance UI's GlowBorderCard as a CSS-only aura. The child keeps its own
 * surface and border, while the conic gradient drifts behind it.
 */
export function GlowBorderCard({
  children,
  className,
  animationDuration = 8,
  paused = false,
  borderRadius = 'var(--radius-card)',
}: GlowBorderCardProps) {
  return (
    <div
      className={cx('relative isolate', className)}
      style={
        {
          borderRadius,
          '--v-glow-duration': `${animationDuration}s`,
        } as CSSProperties
      }
    >
      <div
        aria-hidden
        className={cx(
          'v-glow-card-aura pointer-events-none absolute inset-0 z-0',
          paused && '[animation-play-state:paused]',
        )}
        style={{ borderRadius }}
      />
      <div className="relative z-10">{children}</div>
    </div>
  );
}
