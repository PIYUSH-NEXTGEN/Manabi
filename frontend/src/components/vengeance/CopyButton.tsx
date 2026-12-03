import { useEffect, useRef, useState } from 'react';
import { Check, Copy } from 'lucide-react';
import { cx } from '@/lib/cx';

interface CopyButtonProps {
  value: string;
  label?: string;
  className?: string;
}

/**
 * Vengeance UI's CopyButton, adapted to show a short confirmation and to keep
 * an accessible name on the icon-only control.
 */
export function CopyButton({
  value,
  label = 'text',
  className,
}: CopyButtonProps) {
  const [copied, setCopied] = useState(false);
  const timerRef = useRef<number | null>(null);

  useEffect(() => {
    return () => {
      if (timerRef.current) window.clearTimeout(timerRef.current);
    };
  }, []);

  async function copy() {
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(value);
      } else {
        const textarea = document.createElement('textarea');
        textarea.value = value;
        textarea.setAttribute('readonly', '');
        textarea.style.position = 'fixed';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        textarea.remove();
      }
      setCopied(true);
      if (timerRef.current) window.clearTimeout(timerRef.current);
      timerRef.current = window.setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  }

  return (
    <button
      type="button"
      onClick={copy}
      aria-label={copied ? `Copied ${label}` : `Copy ${label}`}
      title={copied ? 'Copied' : 'Copy'}
      className={cx(
        'press inline-grid size-8 shrink-0 place-items-center rounded-full border border-line bg-paper text-muted transition-colors hover:border-ink/20 hover:text-ink',
        copied && 'border-lime bg-lime-soft text-ink',
        className,
      )}
    >
      {copied ? (
        <Check aria-hidden size={14} strokeWidth={2.4} />
      ) : (
        <Copy aria-hidden size={14} strokeWidth={2.2} />
      )}
    </button>
  );
}
