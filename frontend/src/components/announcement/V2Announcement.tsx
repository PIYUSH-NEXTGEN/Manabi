import { useEffect, useState } from 'react';
import * as DialogPrimitive from '@radix-ui/react-dialog';
import { motion } from 'motion/react';
import {
  ArrowUpRight,
  Code2,
  FileText,
  Gauge,
  Heart,
  LayoutGrid,
  Smartphone,
  Sparkles,
  X,
} from 'lucide-react';
import { Button } from '@/design/primitives';
import { EASE_SNAP } from '@/design/motion';
import { usePrefersReducedMotion } from '@/lib/usePrefersReducedMotion';

export const V2_ANNOUNCEMENT_STORAGE_KEY = 'manabi-v2-announcement-seen';
export const V2_ANNOUNCEMENT_OPEN_EVENT = 'manabi:v2-announcement-open';

const REPO_URL = 'https://github.com/PIYUSH-NEXTGEN/Manabi';
const AUTO_OPEN_DELAY_MS = 850;

const FEATURES = [
  {
    icon: Gauge,
    title: 'Faster, quieter pages',
    body: 'Less waiting and lighter loads.',
  },
  {
    icon: Sparkles,
    title: 'A calmer interface',
    body: 'Less noise, clearer hierarchy.',
  },
  {
    icon: Code2,
    title: 'App development briefs',
    body: 'New mobile and full-stack projects.',
  },
  {
    icon: FileText,
    title: 'Hackathon-ready agent.md',
    body: 'A ready-made agent.md for your coding agent.',
  },
  {
    icon: LayoutGrid,
    title: 'Project cards that do more',
    body: 'Stack, progress, and open roles at a glance.',
  },
  {
    icon: Heart,
    title: 'Likes without an account',
    body: 'Like projects without signing in.',
  },
  {
    icon: Smartphone,
    title: 'Mobile navigation that fits',
    body: 'Thumb-friendly routes and less hunting.',
  },
] as const;

function hasSeenAnnouncement(): boolean {
  try {
    return window.localStorage.getItem(V2_ANNOUNCEMENT_STORAGE_KEY) === '1';
  } catch {
    return false;
  }
}

function rememberAnnouncement(): void {
  try {
    window.localStorage.setItem(V2_ANNOUNCEMENT_STORAGE_KEY, '1');
  } catch {
    // Storage can be unavailable in private mode; the modal still works.
  }
}

export function openV2Announcement(): void {
  if (typeof window === 'undefined') return;
  window.dispatchEvent(new Event(V2_ANNOUNCEMENT_OPEN_EVENT));
}

export function V2Announcement({ autoOpen = true }: { autoOpen?: boolean }) {
  const [open, setOpen] = useState(false);
  const reduced = usePrefersReducedMotion();

  useEffect(() => {
    const onOpen = () => setOpen(true);
    window.addEventListener(V2_ANNOUNCEMENT_OPEN_EVENT, onOpen);
    return () => window.removeEventListener(V2_ANNOUNCEMENT_OPEN_EVENT, onOpen);
  }, []);

  useEffect(() => {
    if (!autoOpen || hasSeenAnnouncement()) return;
    const timer = window.setTimeout(() => {
      if (!hasSeenAnnouncement()) setOpen(true);
    }, AUTO_OPEN_DELAY_MS);
    return () => window.clearTimeout(timer);
  }, [autoOpen]);

  const handleOpenChange = (next: boolean) => {
    setOpen(next);
    if (!next) rememberAnnouncement();
  };

  return (
    <DialogPrimitive.Root open={open} onOpenChange={handleOpenChange}>
      <DialogPrimitive.Portal>
        <DialogPrimitive.Overlay asChild>
          <motion.div
            initial={reduced ? false : { opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.22, ease: EASE_SNAP }}
            className="fixed inset-0 z-[60] bg-ink/40 backdrop-blur-[3px]"
          />
        </DialogPrimitive.Overlay>
        <DialogPrimitive.Content
          aria-describedby="v2-announcement-description"
          className="pointer-events-none fixed inset-0 z-[70] grid place-items-center overflow-hidden p-3 focus:outline-none sm:p-6"
        >
          <motion.div
            initial={reduced ? false : { opacity: 0, y: 14, scale: 0.985 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            transition={{ duration: 0.28, ease: EASE_SNAP }}
            className="pointer-events-auto relative flex max-h-[calc(100dvh-1.5rem)] w-full max-w-[760px] flex-col overflow-hidden rounded-[1.75rem] border border-line bg-sheet shadow-lift sm:max-h-[calc(100dvh-3rem)]"
          >
            <div
              aria-hidden
              className="pointer-events-none absolute inset-x-8 top-0 z-10 h-px bg-gradient-to-r from-transparent via-ink/20 to-transparent"
            />

            <div className="shrink-0 p-5 pb-0 sm:p-7 sm:pb-0">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="inline-flex items-center gap-1.5 rounded-full border border-line bg-tint px-2.5 py-1 font-mono text-[0.5625rem] font-bold uppercase tracking-[0.16em] text-ink-soft">
                      <span
                        aria-hidden
                        className="size-1.5 rounded-full bg-sky-strong"
                      />
                      In development
                    </span>
                    <span className="font-mono text-[0.5625rem] font-bold uppercase tracking-[0.18em] text-accent">
                      Manabi v2
                    </span>
                  </div>

                  <DialogPrimitive.Title className="mt-4 max-w-[34rem] text-balance font-display text-[1.5rem] leading-[1.08] tracking-[-0.03em] text-ink sm:text-[1.75rem]">
                    The next version of Manabi is on the way.
                  </DialogPrimitive.Title>
                </div>

                <DialogPrimitive.Close asChild>
                  <button
                    type="button"
                    aria-label="Close v2 announcement"
                    className="press -mr-1 -mt-1 grid size-9 shrink-0 place-items-center rounded-full text-muted transition-colors hover:bg-tint hover:text-ink"
                  >
                    <X aria-hidden size={18} strokeWidth={2} />
                  </button>
                </DialogPrimitive.Close>
              </div>

              <DialogPrimitive.Description
                id="v2-announcement-description"
                className="mt-3 max-w-[38rem] text-[0.9375rem] leading-relaxed text-ink-soft"
              >
                We are rebuilding the parts you use most. Here is what is
                coming.
              </DialogPrimitive.Description>
            </div>

            <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain px-5 py-3 sm:px-7 sm:py-5">
              <ul className="grid gap-2 sm:grid-cols-2 sm:gap-2.5">
                {FEATURES.map(({ icon: Icon, title, body }) => (
                  <li
                    key={title}
                    className="flex gap-3 rounded-2xl border border-transparent bg-tint/70 p-2.5 transition-colors hover:border-line hover:bg-tint sm:p-3"
                  >
                    <span className="mt-0.5 grid size-8 shrink-0 place-items-center rounded-xl border border-line bg-sheet text-ink shadow-soft">
                      <Icon aria-hidden size={15} strokeWidth={2} />
                    </span>
                    <span>
                      <span className="block text-[0.8125rem] font-semibold leading-snug text-ink">
                        {title}
                      </span>
                      <span className="mt-0.5 block text-[0.75rem] leading-relaxed text-muted">
                        {body}
                      </span>
                    </span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="shrink-0 border-t border-line p-5 pt-4 sm:p-7 sm:pt-5">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <p className="text-[0.75rem] leading-relaxed text-muted">
                  No dates yet. We will announce it here when it is ready.
                </p>
                <div className="flex items-center gap-3">
                  <a
                    href={REPO_URL}
                    target="_blank"
                    rel="noreferrer"
                    className="press inline-flex items-center gap-1.5 rounded-full px-1 text-[0.8125rem] font-semibold text-ink-soft transition-colors hover:text-ink"
                  >
                    Follow the build
                    <ArrowUpRight aria-hidden size={14} strokeWidth={2.2} />
                  </a>
                  <DialogPrimitive.Close asChild>
                    <Button size="small">Got it</Button>
                  </DialogPrimitive.Close>
                </div>
              </div>
            </div>
          </motion.div>
        </DialogPrimitive.Content>
      </DialogPrimitive.Portal>
    </DialogPrimitive.Root>
  );
}
