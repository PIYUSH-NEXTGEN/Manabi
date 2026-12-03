import {
  useId,
  useRef,
  useState,
  type CSSProperties,
  type HTMLAttributes,
  type KeyboardEvent,
  type MouseEvent,
  type ReactNode,
} from 'react';
import { Eye, EyeOff } from 'lucide-react';
import { cx } from '@/lib/cx';

export interface TapRevealProps
  extends Omit<HTMLAttributes<HTMLDivElement>, 'children'> {
  /** Content hidden behind the pixel field until it is revealed. */
  children: ReactNode;
  /** Text in the chip shown over the sealed field. */
  label?: ReactNode;
  /** Accessible name of the button that seals the content again. */
  hideLabel?: string;
  /** Size of one pixel cell in CSS pixels. */
  cellSize?: number;
  /** Length of the dissolve in milliseconds. */
  duration?: number;
  /** Let a few cells brighten and settle while the field is sealed. */
  shimmer?: boolean;
  /** Controlled revealed state. */
  revealed?: boolean;
  /** Initial revealed state when uncontrolled. */
  defaultRevealed?: boolean;
  /** Called when the content is revealed or sealed again. */
  onRevealedChange?: (revealed: boolean) => void;
  /** Show a button that seals the content again after it is revealed. */
  hideable?: boolean;
  /** Classes for the wrapper around children, merged with the default padding. */
  contentClassName?: string;
}

function hash(value: number) {
  let n = Math.imul(value ^ 0x9e3779b9, 0x85ebca6b);
  n ^= n >>> 13;
  n = Math.imul(n, 0xc2b2ae35);
  n ^= n >>> 16;
  return n >>> 0;
}

function clamp(value: number, min: number, max: number) {
  return Math.min(Math.max(value, min), max);
}

/**
 * Vengeance UI's TapReveal, adapted to Manabi's tokens without a canvas. The
 * same tap-to-dissolve idea is rendered as a staggered field of CSS cells, so
 * it stays cheap, testable, and safe when ResizeObserver/canvas are unavailable.
 */
export function TapReveal({
  children,
  label = 'Tap to reveal',
  hideLabel = 'Hide again',
  cellSize = 10,
  duration = 650,
  shimmer = true,
  revealed,
  defaultRevealed = false,
  onRevealedChange,
  hideable = true,
  className,
  contentClassName,
  onClick,
  onKeyDown,
  'aria-label': ariaLabel,
  ...props
}: TapRevealProps) {
  const id = useId();
  const rootRef = useRef<HTMLDivElement>(null);
  const [internalRevealed, setInternalRevealed] = useState(defaultRevealed);
  const [origin, setOrigin] = useState({ x: 50, y: 50 });
  const isRevealed = revealed ?? internalRevealed;

  const safeCell = Math.max(6, Math.round(Number.isFinite(cellSize) ? cellSize : 10));
  const safeDuration = Math.max(0, Number.isFinite(duration) ? duration : 650);
  const columns = Math.max(12, Math.round(560 / safeCell));
  const rows = Math.max(8, Math.round(180 / safeCell));
  const seed = hash(Number.parseInt(id.replace(/\D/g, ''), 10) || 1);
  const originX = origin.x / 100;
  const originY = origin.y / 100;
  const maxDistance =
    Math.hypot(
      Math.max(originX, 1 - originX),
      Math.max(originY, 1 - originY),
    ) || 1;
  const fadeDuration = Math.max(1, safeDuration * 0.62);
  const spread = safeDuration * 0.38;

  const setRevealed = (next: boolean) => {
    if (revealed === undefined) setInternalRevealed(next);
    onRevealedChange?.(next);
  };

  const revealFrom = (point: { x: number; y: number } | null) => {
    setOrigin(point ?? { x: 50, y: 50 });
    setRevealed(true);
  };

  const handleClick = (event: MouseEvent<HTMLDivElement>) => {
    onClick?.(event);
    if (event.defaultPrevented || isRevealed) return;
    if (event.detail === 0) {
      revealFrom(null);
      return;
    }
    const rect = event.currentTarget.getBoundingClientRect();
    revealFrom({
      x: rect.width ? clamp(((event.clientX - rect.left) / rect.width) * 100, 0, 100) : 50,
      y: rect.height ? clamp(((event.clientY - rect.top) / rect.height) * 100, 0, 100) : 50,
    });
  };

  const handleKeyDown = (event: KeyboardEvent<HTMLDivElement>) => {
    onKeyDown?.(event);
    if (event.defaultPrevented || isRevealed || event.target !== event.currentTarget) {
      return;
    }
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      revealFrom(null);
    }
  };

  const handleHide = (event: MouseEvent<HTMLButtonElement>) => {
    event.stopPropagation();
    setRevealed(false);
    window.setTimeout(() => rootRef.current?.focus(), 0);
  };

  const cells = [];
  for (let index = 0; index < columns * rows; index += 1) {
    const column = index % columns;
    const row = Math.floor(index / columns);
    const x = (column + 0.5) / columns;
    const y = (row + 0.5) / rows;
    const distance = Math.hypot(x - originX, y - originY) / maxDistance;
    const shade = hash(index + seed) % 10;
    const twinkle = shimmer && (index + seed) % 29 === 0;

    cells.push(
      <span
        key={index}
        className={cx(
          'v-tap-cell',
          shade >= 9
            ? 'v-tap-cell--soft'
            : shade >= 6
              ? 'v-tap-cell--mid'
              : undefined,
          twinkle && 'v-tap-cell--twinkle',
        )}
        style={
          {
            opacity: isRevealed ? 0 : 1,
            transitionDuration: `${fadeDuration}ms`,
            transitionDelay: `${distance * spread}ms`,
            animationDelay: twinkle
              ? `${((hash(index + seed * 7) % 1000) / 1000) * 2.4}s`
              : undefined,
          } as CSSProperties
        }
      />,
    );
  }

  return (
    <div
      {...props}
      ref={rootRef}
      role={isRevealed ? props.role : 'button'}
      tabIndex={isRevealed ? (props.tabIndex ?? -1) : 0}
      aria-label={
        isRevealed
          ? ariaLabel
          : ariaLabel ?? (typeof label === 'string' ? label : 'Reveal hidden content')
      }
      data-state={isRevealed ? 'revealed' : 'sealed'}
      onClick={handleClick}
      onKeyDown={handleKeyDown}
      className={cx(
        'group/tap-reveal relative isolate overflow-hidden rounded-card border border-line bg-paper text-ink transition-colors',
        !isRevealed && 'cursor-pointer hover:border-ink/25',
        className,
      )}
    >
      <div
        className={cx(
          'relative z-[1] min-w-0 p-5',
          isRevealed ? 'visible opacity-100' : 'invisible opacity-0',
          contentClassName,
        )}
        style={{
          transitionProperty: 'opacity, visibility',
          transitionDuration: '0ms',
          transitionDelay: isRevealed ? '0ms' : `${safeDuration}ms`,
        }}
      >
        {children}
      </div>

      <div
        aria-hidden
        className={cx(
          'absolute inset-0 z-[2] grid gap-px',
          isRevealed ? 'pointer-events-none' : 'bg-paper',
        )}
        style={{
          gridTemplateColumns: `repeat(${columns}, minmax(0, 1fr))`,
          gridTemplateRows: `repeat(${rows}, minmax(0, 1fr))`,
        }}
      >
        {cells}
      </div>

      <div
        aria-hidden
        className={cx(
          'pointer-events-none absolute inset-0 z-[3] grid place-items-center transition-opacity duration-300',
          isRevealed && 'opacity-0',
        )}
      >
        <span className="inline-flex h-8 items-center gap-2 rounded-full border border-line bg-sheet px-3 text-[13px] font-medium text-ink-soft shadow-soft ring-[6px] ring-paper transition-[color,translate] duration-200 group-hover/tap-reveal:-translate-y-px group-hover/tap-reveal:text-ink motion-reduce:transition-none">
          <Eye aria-hidden className="size-[15px]" strokeWidth={1.75} />
          {label}
        </span>
      </div>

      {hideable && isRevealed ? (
        <button
          type="button"
          aria-label={hideLabel}
          onClick={handleHide}
          className="absolute right-2.5 top-2.5 z-[4] grid size-8 place-items-center rounded-full border border-line bg-paper/90 text-muted transition-colors hover:bg-tint hover:text-ink"
        >
          <EyeOff aria-hidden className="size-4" strokeWidth={1.75} />
        </button>
      ) : null}
    </div>
  );
}
