import {
  useEffect,
  useRef,
  useState,
  type MouseEvent,
  type ReactNode,
} from 'react';
import { ArrowDown, ArrowUpRight, Check } from 'lucide-react';
import { useStats } from '@/hooks/useStats';
import { cx } from '@/lib/cx';
import { usePrefersReducedMotion } from '@/lib/usePrefersReducedMotion';
import {
  FaqAccordion,
  GlowBorderCard,
  GlowLink,
  LineHoverLink,
  StaggerText,
  StatsCounter,
} from '@/components/vengeance';
import {
  AUDIENCE,
  FAQ,
  GMAIL_COMPOSE_URL,
  HERO,
  HOW_IT_WORKS,
  MAILTO_URL,
  OFFER,
  PROMISE,
  SPONSOR_EMAIL,
  SPONSOR_PRICE,
  SPONSOR_PRICE_NOTE,
  SPONSOR_SLOTS,
} from './sponsors/sponsorContent';

export function SponsorsPage() {
  const reduced = usePrefersReducedMotion();

  const jumpToOffer = (event: MouseEvent<HTMLAnchorElement>) => {
    const target = document.getElementById('offer');
    if (!target) return;
    event.preventDefault();
    target.scrollIntoView({
      behavior: reduced ? 'auto' : 'smooth',
      block: 'start',
    });
  };

  return (
    <main className="border-b border-line bg-paper">
      <section className="relative overflow-hidden border-b border-line bg-tint/40">
        <div
          aria-hidden
          className="pointer-events-none absolute -right-32 top-0 size-[26rem] rounded-full bg-sky/25 blur-3xl dark:hidden"
        />
        <div
          aria-hidden
          className="pointer-events-none absolute -bottom-32 -left-24 size-[22rem] rounded-full bg-lime/20 blur-3xl dark:hidden"
        />

        <div className="relative mx-auto w-full max-w-[1160px] px-5 py-14 sm:px-6 md:py-20">
          <StaggerText
            as="h1"
            text={HERO.title}
            className="max-w-3xl text-balance font-display text-display leading-[1.03] tracking-[-0.03em] text-ink"
          />
          <p className="mt-5 max-w-2xl text-lead leading-relaxed text-ink-soft">
            {HERO.subline}
          </p>

          <div className="mt-8">
            <GlowLink
              href="#offer"
              onClick={jumpToOffer}
              icon={<ArrowDown aria-hidden size={13} strokeWidth={2.6} />}
            >
              {HERO.cta}
            </GlowLink>
          </div>

          <p className="mt-4 max-w-md text-label leading-relaxed text-muted">
            {HERO.note}
          </p>
        </div>
      </section>

      <div className="mx-auto w-full max-w-[1160px] px-5 sm:px-6">
        <Section
          id="audience"
          index={AUDIENCE.index}
          label={AUDIENCE.label}
          title={AUDIENCE.title}
          intro={AUDIENCE.intro}
        >
          <ul className="grid gap-px overflow-hidden rounded-card border border-line bg-line md:grid-cols-3">
            {AUDIENCE.cards.map((card) => (
              <li key={card.title} className="bg-paper p-5">
                <h3 className="font-display text-[1.0625rem] leading-snug text-ink">
                  {card.title}
                </h3>
                <p className="mt-2 text-body leading-relaxed text-ink-soft">
                  {card.body}
                </p>
              </li>
            ))}
          </ul>

          <TodayOnManabi />
        </Section>

        <Section
          id="offer"
          index={OFFER.index}
          label={OFFER.label}
          title={OFFER.title}
          intro={OFFER.intro}
        >
          <GlowBorderCard className="rounded-card">
            <div className="rounded-card border border-line-strong bg-ink p-6 text-paper shadow-lift md:p-8 dark:border-line dark:bg-sheet dark:text-ink dark:shadow-soft">
              <div className="flex flex-wrap items-start justify-between gap-5">
              <div className="max-w-sm">
                <h3 className="font-display text-[1.25rem] leading-snug text-paper dark:text-ink">
                  {OFFER.cardTitle}
                </h3>
                <p className="mt-1.5 text-body leading-relaxed text-paper/70 dark:text-ink-soft">
                  {OFFER.description}
                </p>
              </div>

              <div className="text-left sm:text-right">
                <p className="flex items-baseline gap-1.5 sm:justify-end">
                  <span className="font-display text-[1.5rem] leading-none text-paper dark:text-ink">
                    {SPONSOR_PRICE}
                  </span>
                  <span className="font-mono text-label font-bold uppercase tracking-[0.12em] text-paper/60 dark:text-muted">
                    / month
                  </span>
                </p>
                <p className="mt-2 flex sm:justify-end">
                  <span className="rounded-full border border-paper/25 px-2.5 py-1 font-mono text-[0.625rem] font-bold uppercase tracking-[0.12em] text-paper/75 dark:border-line dark:text-ink-soft">
                    {SPONSOR_PRICE_NOTE}
                  </span>
                </p>
              </div>
            </div>

            <ul className="mt-6 flex flex-col gap-2.5">
              {OFFER.bullets.map((item) => (
                <li key={item} className="flex gap-2.5 text-body leading-snug">
                  <Check
                    aria-hidden
                    size={13}
                    strokeWidth={2.6}
                    className="mt-0.5 shrink-0 text-paper dark:text-ink"
                  />
                  <span className="text-paper/80 dark:text-ink-soft">{item}</span>
                </li>
              ))}
            </ul>

            <a
              href={MAILTO_URL}
              className="press mt-7 inline-flex items-center justify-center gap-2 rounded-full border border-transparent bg-paper px-5 py-3 text-[0.875rem] font-semibold leading-none text-ink transition-colors hover:bg-tint dark:bg-ink dark:text-paper dark:hover:bg-ink/90"
            >
              {OFFER.cta}
              <ArrowUpRight aria-hidden size={13} strokeWidth={2.6} />
            </a>
            <SponsorEmailFallback />
            </div>
          </GlowBorderCard>

          <div className="mt-8">
            <p className="font-mono text-label font-bold uppercase tracking-[0.14em] text-muted">
              {OFFER.previewCaption}
            </p>
            <ul className="mt-3 grid max-w-md grid-cols-5 gap-2 sm:gap-3">
              {Array.from({ length: SPONSOR_SLOTS }, (_, index) => (
                <li key={index} className="flex flex-col">
                  <span
                    className={cx(
                      'flex aspect-square items-center justify-center rounded-[1.2rem] border border-dashed border-line px-1 text-center font-mono text-[0.5625rem] font-bold uppercase leading-tight tracking-[0.05em] dark:bg-sheet',
                      index === 0
                        ? 'bg-tint/40 text-ink-soft'
                        : 'bg-paper text-muted',
                    )}
                  >
                    {index === 0
                      ? OFFER.previewFirstSlot
                      : OFFER.previewOtherSlot}
                  </span>
                  <span
                    className={cx(
                      'mt-2 text-balance text-center font-display text-[0.75rem] leading-snug',
                      index === 0 ? 'font-medium text-ink' : 'text-muted',
                    )}
                  >
                    {index === 0
                      ? OFFER.previewFirstName
                      : OFFER.previewOtherName}
                  </span>
                </li>
              ))}
            </ul>
          </div>

          <div className="mt-8 rounded-card border border-line bg-tint/50 p-6">
            <h3 className="font-display text-[1.0625rem] leading-snug text-ink">
              {PROMISE.title}
            </h3>
            <p className="mt-2 text-body leading-relaxed text-ink-soft">
              {PROMISE.text}
            </p>
          </div>
        </Section>

        <Section
          id="how-it-works"
          index={HOW_IT_WORKS.index}
          label={HOW_IT_WORKS.label}
          title={HOW_IT_WORKS.title}
        >
          <ol className="grid gap-px overflow-hidden rounded-card border border-line bg-line sm:grid-cols-2">
            {HOW_IT_WORKS.steps.map((step, position) => (
              <li key={step.title} className="bg-paper p-5">
                <span
                  aria-hidden
                  className="font-mono text-label font-bold tabular-nums tracking-[0.16em] text-accent"
                >
                  {String(position + 1).padStart(2, '0')}
                </span>
                <h3 className="mt-2 font-display text-[1.0625rem] leading-snug text-ink">
                  {step.title}
                </h3>
                <p className="mt-1.5 text-body leading-relaxed text-ink-soft">
                  {step.body}
                </p>
              </li>
            ))}
          </ol>
        </Section>

        <Section
          id="faq"
          index={FAQ.index}
          label={FAQ.label}
          title={FAQ.title}
          intro={
            <>
              {FAQ.introPrefix}{' '}
              <LineHoverLink
                href={MAILTO_URL}
                className="break-words text-ink transition-colors"
              >
                {SPONSOR_EMAIL}
              </LineHoverLink>
              .
            </>
          }
        >
          <FaqAccordion
            items={FAQ.items.map((entry) => ({
              question: entry.question,
              answer: entry.answer,
            }))}
          />
        </Section>
      </div>
    </main>
  );
}

/**
 * Laptops without a registered mail app ignore the mailto CTA with no error,
 * so keep a visible address (click to copy) and a pre-filled Gmail compose
 * link next to it. Mobile users simply never need this line.
 */
function SponsorEmailFallback() {
  const [copied, setCopied] = useState(false);
  const timer = useRef<number | undefined>(undefined);

  useEffect(() => () => window.clearTimeout(timer.current), []);

  const copyEmail = async () => {
    try {
      await navigator.clipboard.writeText(SPONSOR_EMAIL);
      setCopied(true);
      window.clearTimeout(timer.current);
      timer.current = window.setTimeout(() => setCopied(false), 2500);
    } catch {
      // Clipboard access blocked: the address is printed right here anyway.
    }
  };

  const linkClass =
    'font-semibold underline decoration-paper/45 underline-offset-4 transition-colors hover:text-paper dark:decoration-line dark:hover:text-ink';

  return (
    <p className="mt-4 max-w-md rounded-xl border border-paper/15 bg-paper/10 px-4 py-3 text-[0.875rem] leading-relaxed text-paper/80 dark:border-line dark:bg-tint/70 dark:text-ink-soft">
      Button not opening your mail app? Email{' '}
      <button
        type="button"
        onClick={copyEmail}
        title="Copy email address"
        className={linkClass}
      >
        <span aria-live="polite">
          {copied ? 'address copied' : SPONSOR_EMAIL}
        </span>
      </button>{' '}
      or{' '}
      <a
        href={GMAIL_COMPOSE_URL}
        target="_blank"
        rel="noreferrer"
        className={linkClass}
      >
        compose in Gmail
      </a>
      .
    </p>
  );
}

/**
 * Live counts only. Nothing renders while the stats are loading, withholding
 * numbers, or missing, so the page never shows a figure we cannot back up.
 */
function TodayOnManabi() {
  const stats = useStats();
  const problems = stats.data?.problems;
  const fields = stats.data?.fields;

  if (!problems || !fields) return null;

  return (
    <p className="mt-4 flex flex-wrap items-center gap-x-3 gap-y-1 font-mono text-label font-bold uppercase tracking-[0.14em] text-muted">
      <span>{AUDIENCE.statsLabel}</span>
      <span aria-hidden>·</span>
      <span className="text-ink-soft">
        <StatsCounter value={problems} duration={0.4} suffix=" project ideas" />
      </span>
      <span aria-hidden>·</span>
      <span className="text-ink-soft">
        <StatsCounter value={fields} duration={0.4} suffix=" fields" />
      </span>
    </p>
  );
}

function Section({
  id,
  index,
  label,
  title,
  intro,
  children,
}: {
  id: string;
  index: string;
  label: string;
  title: string;
  intro?: ReactNode;
  children: ReactNode;
}) {
  return (
    <section id={id} className="scroll-mt-24 border-t border-line py-12 md:py-16">
      <div className="grid gap-8 lg:grid-cols-[minmax(0,260px)_minmax(0,1fr)] lg:gap-14">
        <div>
          <p className="font-mono text-label font-bold uppercase tracking-[0.18em] text-muted">
            <span className="text-accent">{index}</span> / {label}
          </p>
          <StaggerText
            as="h2"
            text={title}
            className="mt-3 text-balance font-display text-[1.75rem] leading-[1.15] tracking-[-0.02em] text-ink"
          />
          {intro ? (
            <p className="mt-3 text-body leading-relaxed text-ink-soft">{intro}</p>
          ) : null}
        </div>
        <div className="min-w-0">{children}</div>
      </div>
    </section>
  );
}
