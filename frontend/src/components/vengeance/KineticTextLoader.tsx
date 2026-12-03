import type { CSSProperties } from 'react';
import { cx } from '@/lib/cx';

interface KineticTextLoaderProps {
  text?: string;
  className?: string;
}

/**
 * Vengeance UI's KineticTextLoader, rebuilt with a light CSS wave so it can sit
 * inside loading states without a heavy animation runtime.
 */
export function KineticTextLoader({
  text = 'Loading',
  className,
}: KineticTextLoaderProps) {
  const characters = Array.from(text);

  return (
    <span
      role="status"
      aria-label={text}
      className={cx(
        'v-kinetic-loader inline-flex items-center font-mono text-label font-bold uppercase tracking-[0.18em] text-muted',
        className,
      )}
    >
      {characters.map((character, index) => (
        <span
          key={`${character}-${index}`}
          aria-hidden
          className="v-kinetic-char inline-block"
          style={{ '--v-kinetic-index': index } as CSSProperties}
        >
          {character === ' ' ? '\u00A0' : character}
        </span>
      ))}
    </span>
  );
}
