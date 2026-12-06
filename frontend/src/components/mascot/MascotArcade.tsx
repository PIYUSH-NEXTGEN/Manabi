import {
  useEffect,
  useRef,
  useState,
  type PointerEvent as ReactPointerEvent,
} from 'react';
import * as DialogPrimitive from '@radix-ui/react-dialog';
import { cx } from '@/lib/cx';
import { Button } from '@/design/primitives';
import { SpaceShooter } from '@/components/problems/SpaceShooter';
import { Mascot } from './Mascot';

/**
 * The homepage mascot talks: hovering or tapping it pops a speech bubble
 * asking whether you fancy a game. Saying yes opens the same asteroid shooter
 * that plays during project evaluation, and the game stays open until closed.
 */
export function MascotArcade({ className }: { className?: string }) {
  const [bubbleOpen, setBubbleOpen] = useState(false);
  const [playing, setPlaying] = useState(false);
  const closeTimer = useRef<number | null>(null);

  function cancelClose() {
    if (closeTimer.current !== null) {
      window.clearTimeout(closeTimer.current);
      closeTimer.current = null;
    }
  }

  useEffect(() => cancelClose, []);

  function showBubble(event: ReactPointerEvent<HTMLDivElement>) {
    if (event.pointerType !== 'mouse') return;
    cancelClose();
    setBubbleOpen(true);
  }

  // A short grace period rather than an instant close: reaching for the bubble
  // should not make it vanish mid-reach.
  function hideBubble(event: ReactPointerEvent<HTMLDivElement>) {
    if (event.pointerType !== 'mouse' || playing) return;
    cancelClose();
    closeTimer.current = window.setTimeout(() => {
      closeTimer.current = null;
      setBubbleOpen(false);
    }, 260);
  }

  return (
    <>
      <div
        className={cx('relative', className)}
        onPointerEnter={showBubble}
        onPointerLeave={hideBubble}
      >
        <button
          type="button"
          aria-label="Play the mascot's mini-game"
          aria-expanded={bubbleOpen && !playing}
          className="press block w-full cursor-pointer"
          onClick={() => setBubbleOpen((open) => !open)}
        >
          <Mascot
            state={playing ? 'celebrating' : 'working'}
            className="-scale-x-100 w-full"
          />
        </button>

        {bubbleOpen && !playing ? (
          // The padding bridges the visual gap to the mascot, so the pointer
          // stays inside this group on its way to the buttons.
          <div className="absolute right-full top-1/2 z-20 -translate-y-1/2 pr-3">
            <div
              role="status"
              className="relative w-[min(15rem,60vw)] rounded-card border border-line bg-sheet p-3 shadow-lift"
            >
              <p className="text-body font-semibold text-ink">
                Wanna play a game?
              </p>
              <div className="mt-2.5 flex items-center gap-2">
                <Button
                  size="small"
                  onClick={() => {
                    cancelClose();
                    setPlaying(true);
                  }}
                >
                  Yes
                </Button>
                <button
                  type="button"
                  onClick={() => setBubbleOpen(false)}
                  className="font-mono text-label font-bold uppercase tracking-widest text-muted hover:text-ink"
                >
                  Not now
                </button>
              </div>
              <span
                aria-hidden
                className="absolute left-full top-1/2 size-2.5 -translate-x-1/2 -translate-y-1/2 rotate-45 border-r border-t border-line bg-sheet"
              />
            </div>
          </div>
        ) : null}
      </div>

      <DialogPrimitive.Root open={playing} onOpenChange={setPlaying}>
        <DialogPrimitive.Portal>
          <DialogPrimitive.Overlay className="fixed inset-0 z-40 bg-ink/35" />
          <DialogPrimitive.Content
            aria-describedby={undefined}
            className="fixed left-1/2 top-1/2 z-50 max-h-[94vh] w-[min(960px,96vw)] -translate-x-1/2 -translate-y-1/2 overflow-y-auto rounded-xl border border-line bg-sheet p-5 shadow-lift sm:p-6"
          >
            <div className="mb-4 flex items-start justify-between gap-4 border-b border-line pb-3.5">
              <DialogPrimitive.Title className="font-display text-[1.0625rem] leading-snug text-ink">
                Asteroid break
              </DialogPrimitive.Title>
              <DialogPrimitive.Close asChild>
                <button
                  type="button"
                  aria-label="Close game"
                  className="press -mr-1 -mt-1 flex size-8 shrink-0 items-center justify-center rounded-full text-body text-muted hover:bg-tint hover:text-ink"
                >
                  ×
                </button>
              </DialogPrimitive.Close>
            </div>
            <SpaceShooter />
            <p className="mt-3 text-body leading-relaxed text-ink-soft">
              Close whenever. Your best score is saved.
            </p>
          </DialogPrimitive.Content>
        </DialogPrimitive.Portal>
      </DialogPrimitive.Root>
    </>
  );
}
