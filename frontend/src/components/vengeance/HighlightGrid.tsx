import {
  useCallback,
  useEffect,
  useRef,
  useState,
  type ReactNode,
} from 'react';
import { cx } from '@/lib/cx';

export interface HighlightGridItem {
  id: string;
  label: string;
  meta?: ReactNode;
  active?: boolean;
  color?: string;
  disabled?: boolean;
  onSelect?: () => void;
}

interface HighlightGridProps {
  items: HighlightGridItem[];
  columns?: number;
  label?: string;
  className?: string;
}

const PALETTE = [
  'var(--sky)',
  'var(--sky-strong)',
  'var(--accent-soft)',
  'var(--olive)',
];

/**
 * Vengeance UI's HighlightGrid, adapted to keep the existing filter buttons
 * keyboard-accessible while the tinted block follows hover, focus, or the
 * selected item.
 */
export function HighlightGrid({
  items,
  columns = 3,
  label,
  className,
}: HighlightGridProps) {
  const gridRef = useRef<HTMLDivElement>(null);
  const highlightRef = useRef<HTMLDivElement>(null);
  const cellRefs = useRef(new Map<string, HTMLButtonElement>());
  const [hoverId, setHoverId] = useState<string | null>(null);

  const activeItem = items.find((item) => item.active);
  const focusItem = hoverId
    ? items.find((item) => item.id === hoverId)
    : activeItem ?? items[0];

  const moveTo = useCallback((id: string | undefined) => {
    const grid = gridRef.current;
    const highlight = highlightRef.current;
    const cell = id ? cellRefs.current.get(id) : undefined;
    if (!grid || !highlight || !cell) return;

    highlight.style.width = `${cell.offsetWidth}px`;
    highlight.style.height = `${cell.offsetHeight}px`;
    highlight.style.transform = `translate(${cell.offsetLeft}px, ${cell.offsetTop}px)`;
    highlight.style.opacity = '1';

    const item = items.find((entry) => entry.id === id);
    const index = items.findIndex((entry) => entry.id === id);
    highlight.style.backgroundColor =
      item?.color ?? (item?.active ? 'var(--accent)' : PALETTE[index % PALETTE.length]);
  }, [items]);

  useEffect(() => {
    const frame = requestAnimationFrame(() => moveTo(focusItem?.id));
    return () => cancelAnimationFrame(frame);
  }, [focusItem?.id, moveTo]);

  useEffect(() => {
    if (typeof ResizeObserver === 'undefined') return;
    const grid = gridRef.current;
    if (!grid) return;
    const observer = new ResizeObserver(() => moveTo(focusItem?.id));
    observer.observe(grid);
    return () => observer.disconnect();
  }, [focusItem?.id, moveTo]);

  return (
    <div
      ref={gridRef}
      role={label ? 'group' : undefined}
      aria-label={label}
      onMouseLeave={() => setHoverId(null)}
      onBlur={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget as Node | null)) {
          setHoverId(null);
        }
      }}
      className={cx(
        'relative isolate grid overflow-hidden rounded-panel border border-line bg-tint/50',
        className,
      )}
      style={{
        gridTemplateColumns: `repeat(${Math.max(1, columns)}, minmax(0, 1fr))`,
      }}
    >
      <div
        ref={highlightRef}
        aria-hidden
        className="pointer-events-none absolute left-0 top-0 z-0 rounded-panel opacity-0 transition-[transform,width,height,background-color,opacity] duration-300 ease-out"
      />
      {items.map((item, index) => {
        const highlighted = focusItem?.id === item.id;
        const active = Boolean(item.active);
        const textClass = highlighted
          ? active
            ? 'text-paper'
            : 'text-ink'
          : active
            ? 'text-ink'
            : 'text-ink-soft';

        return (
          <button
            key={item.id}
            ref={(node) => {
              if (node) cellRefs.current.set(item.id, node);
              else cellRefs.current.delete(item.id);
            }}
            type="button"
            aria-pressed={active}
            disabled={item.disabled}
            onClick={item.onSelect}
            onMouseEnter={() => setHoverId(item.id)}
            onFocus={() => setHoverId(item.id)}
            className={cx(
              'relative z-10 flex min-h-14 flex-col items-start justify-center gap-0.5 px-4 py-3 text-left transition-colors duration-200 disabled:cursor-not-allowed disabled:opacity-45',
              index < items.length - 1 && 'border-r border-line',
              textClass,
            )}
          >
            <span className="text-[0.9375rem] font-semibold leading-tight">
              {item.label}
            </span>
            {item.meta ? (
              <span
                className={cx(
                  'text-[0.75rem] leading-tight',
                  highlighted && active ? 'text-paper/70' : 'text-ink-soft',
                )}
              >
                {item.meta}
              </span>
            ) : null}
          </button>
        );
      })}
    </div>
  );
}
