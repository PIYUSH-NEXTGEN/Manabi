import { useId, useRef } from 'react';
import { Search, X } from 'lucide-react';
import { cx } from '@/lib/cx';

interface ProjectSearchProps {
  value: string;
  onChange: (value: string) => void;
  className?: string;
}

export function ProjectSearch({
  value,
  onChange,
  className,
}: ProjectSearchProps) {
  const inputId = useId();
  const helpId = `${inputId}-help`;
  const inputRef = useRef<HTMLInputElement>(null);

  function clear() {
    onChange('');
    inputRef.current?.focus();
  }

  return (
    <div className={cx('flex flex-col gap-1.5', className)}>
      <label
        htmlFor={inputId}
        className="font-mono text-label font-bold uppercase tracking-[0.14em] text-ink-soft"
      >
        Search
      </label>

      <div className="relative">
        <Search
          aria-hidden="true"
          size={18}
          strokeWidth={1.8}
          className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-muted"
        />
        <input
          ref={inputRef}
          id={inputId}
          type="search"
          value={value}
          onChange={(event) => onChange(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === 'Escape' && value) {
              event.preventDefault();
              clear();
            }
          }}
          placeholder="Search by title, description, or tech stack…"
          aria-describedby={helpId}
          autoComplete="off"
          spellCheck={false}
          enterKeyHint="search"
          className="field h-12 w-full appearance-none pr-12 text-[0.9375rem] font-medium [&::-webkit-search-cancel-button]:hidden"
          style={{ paddingLeft: '2.75rem', paddingRight: '3rem' }}
        />
        {value ? (
          <button
            type="button"
            onClick={clear}
            aria-label="Clear search"
            title="Clear search"
            className="absolute right-2.5 top-1/2 grid size-8 -translate-y-1/2 place-items-center rounded-full text-muted transition-colors hover:bg-tint hover:text-ink focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
          >
            <X aria-hidden="true" size={15} strokeWidth={2} />
          </button>
        ) : null}
      </div>

      <p id={helpId} className="text-[0.75rem] leading-relaxed text-muted">
        Try “python projects” or “react dashboard”.
      </p>
    </div>
  );
}
