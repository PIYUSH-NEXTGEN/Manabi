import {
  BadgeSmileySticker,
  CatSticker,
  CherrySticker,
  CosmicEyeSticker,
  FlameSticker,
  FlowerSticker,
  KuroCoolSticker,
  KuroHeadphonesSticker,
  MochiCoffeeSticker,
  MochiHeartSticker,
  NoriCoffeeSticker,
  NoriLaptopSticker,
  PeaceHandSticker,
  PipDetectiveSticker,
  PipRocketSticker,
  PipWizardSticker,
  SparklesSticker,
  StarBurstSticker,
} from 'stick-it-up';
import { cx } from '@/lib/cx';

/**
 * The sticker pool. Deliberately mixed: pixel mascots, chrome shapes, and
 * doodles, so a page of cards reads as a scatter of different stickers rather
 * than one repeated badge.
 */
const STICKERS = [
  NoriLaptopSticker,
  NoriCoffeeSticker,
  PipRocketSticker,
  PipWizardSticker,
  PipDetectiveSticker,
  KuroCoolSticker,
  KuroHeadphonesSticker,
  MochiCoffeeSticker,
  MochiHeartSticker,
  FlameSticker,
  StarBurstSticker,
  SparklesSticker,
  CosmicEyeSticker,
  FlowerSticker,
  CherrySticker,
  PeaceHandSticker,
  BadgeSmileySticker,
  CatSticker,
] as const;

// Slightly crooked, like a sticker pressed on by hand.
const TILTS = ['-rotate-6', 'rotate-3', '-rotate-2', 'rotate-6', '-rotate-3'] as const;

// FNV-1a: small, stable, and spreads similar titles apart so two cards next to
// each other rarely land on the same sticker.
function hash(value: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < value.length; i += 1) {
    h ^= value.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return h >>> 0;
}

/**
 * A small visual marker per project card. The sticker is decorative only: it
 * carries no text, so the card keeps its single accessible name (the title)
 * and screen readers skip the artwork. The title decides which sticker a card
 * wears, so it stays the same across renders and pages.
 */
export function ProblemSticker({
  title,
  seed,
  size = 72,
  className,
}: {
  title: string;
  seed: number;
  size?: number;
  className?: string;
}) {
  const id = hash(`${title}#${seed}`);
  const Sticker = STICKERS[id % STICKERS.length];

  return (
    <span
      aria-hidden
      data-sticker
      className={cx(
        'pointer-events-none block select-none',
        'motion-safe:transition-transform motion-safe:duration-300 motion-safe:ease-out',
        'motion-safe:group-hover:rotate-0 motion-safe:group-hover:scale-[1.06]',
        TILTS[(id >>> 5) % TILTS.length],
        className,
      )}
    >
      <Sticker size={size} />
    </span>
  );
}
