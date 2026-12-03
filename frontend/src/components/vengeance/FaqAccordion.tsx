import { useEffect, useId, useRef, useState, type ReactNode } from 'react';
import { Plus } from 'lucide-react';
import { cx } from '@/lib/cx';

export interface FaqAccordionItem {
  question: string;
  answer: ReactNode;
}

interface FaqAccordionProps {
  items: FaqAccordionItem[];
  className?: string;
  allowMultiple?: boolean;
}

function FaqRow({
  item,
  open,
  onToggle,
  id,
}: {
  item: FaqAccordionItem;
  open: boolean;
  onToggle: () => void;
  id: string;
}) {
  const panelRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const panel = panelRef.current as
      | (HTMLDivElement & { inert: boolean })
      | null;
    if (panel) panel.inert = !open;
  }, [open]);

  return (
    <li className="border-t border-line first:border-t-0">
      <h3>
        <button
          type="button"
          id={`${id}-toggle`}
          aria-expanded={open}
          aria-controls={`${id}-panel`}
          onClick={onToggle}
          className="group flex w-full items-start justify-between gap-5 py-4 text-left"
        >
          <span className="font-medium text-ink transition-colors group-hover:text-accent">
            {item.question}
          </span>
          <span
            aria-hidden
            className={cx(
              'mt-0.5 grid size-5 shrink-0 place-items-center rounded-full border border-line text-muted transition-[transform,background-color,color] duration-300',
              open && 'rotate-45 border-accent bg-accent text-paper',
            )}
          >
            <Plus size={12} strokeWidth={2.4} />
          </span>
        </button>
      </h3>
      <div
        id={`${id}-panel`}
        role="region"
        aria-labelledby={`${id}-toggle`}
        aria-hidden={!open}
        hidden={!open}
        className={cx(
          'grid transition-[grid-template-rows,opacity] duration-300 ease-out',
          open ? 'grid-rows-[1fr] opacity-100' : 'grid-rows-[0fr] opacity-0',
        )}
      >
        <div ref={panelRef} className="overflow-hidden">
          <div className="pb-5 pr-9 text-body leading-relaxed text-ink-soft">
            {item.answer}
          </div>
        </div>
      </div>
    </li>
  );
}

/**
 * Vengeance UI's FaqAccordion, adapted to Manabi's typography, keyboard
 * semantics, and reduced-motion preferences.
 */
export function FaqAccordion({
  items,
  className,
  allowMultiple = false,
}: FaqAccordionProps) {
  const baseId = useId().replace(/:/g, '');
  const [openItems, setOpenItems] = useState<number[]>([]);

  function toggle(index: number) {
    setOpenItems((current) => {
      if (current.includes(index)) {
        return current.filter((value) => value !== index);
      }
      return allowMultiple ? [...current, index] : [index];
    });
  }

  return (
    <ul className={cx('flex list-none flex-col', className)}>
      {items.map((item, index) => (
        <FaqRow
          key={item.question}
          item={item}
          id={`${baseId}-${index}`}
          open={openItems.includes(index)}
          onToggle={() => toggle(index)}
        />
      ))}
    </ul>
  );
}
