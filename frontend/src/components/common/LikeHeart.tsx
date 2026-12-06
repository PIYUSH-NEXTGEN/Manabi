import { Heart } from 'lucide-react';
import { cx } from '@/lib/cx';

interface LikeHeartProps {
  filled?: boolean;
  size?: number;
  strokeWidth?: number;
  /** Bump this counter to replay the pop-and-ring animation. */
  pop?: number;
  className?: string;
}

/**
 * The heart glyph used by the like buttons. It stays purely decorative: the
 * button owns the accessible name, and re-keying on `pop` restarts the CSS
 * animation each time the visitor clicks.
 */
export function LikeHeart({
  filled = false,
  size = 11,
  strokeWidth = 2.6,
  pop = 0,
  className,
}: LikeHeartProps) {
  return (
    <span
      key={pop}
      aria-hidden
      className={cx(
        'like-heart inline-flex shrink-0 items-center justify-center',
        pop > 0 && 'like-heart-pop',
        className,
      )}
    >
      <Heart
        aria-hidden
        size={size}
        strokeWidth={strokeWidth}
        className={cx(filled && 'fill-accent text-accent')}
      />
    </span>
  );
}
