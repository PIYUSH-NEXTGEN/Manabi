import type { CSSProperties } from 'react';
import { cx } from '@/lib/cx';

interface FlipTextProps {
  text: string;
  className?: string;
  duration?: number;
  delay?: number;
  loop?: boolean;
  decorative?: boolean;
}

/**
 * Vengeance UI's FlipText, reduced to a CSS-only version so it does not add a
 * runtime dependency. Characters flip on a sine-based stagger.
 */
export function FlipText({
  text,
  className,
  duration = 2.8,
  delay = 0,
  loop = true,
  decorative = false,
}: FlipTextProps) {
  const characters = Array.from(text);
  const total = Math.max(characters.length - 1, 1);

  return (
    <span className={cx('v-flip-text inline-block', className)} aria-hidden={decorative || undefined}>
      {characters.map((character, index) => {
        const stagger = Math.sin((index / total) * (Math.PI / 2)) * (duration * 0.2);
        return (
          <span
            key={`${character}-${index}`}
            className="v-flip-char inline-block"
            style={
              {
                '--v-flip-duration': `${duration}s`,
                '--v-flip-delay': `${delay + stagger}s`,
                '--v-flip-iteration': loop ? 'infinite' : '1',
              } as CSSProperties
            }
          >
            {character === ' ' ? '\u00A0' : character}
          </span>
        );
      })}
    </span>
  );
}
