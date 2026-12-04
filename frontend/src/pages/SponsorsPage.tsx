import { ArrowRight, ArrowUpRight, Check } from 'lucide-react';
import { motion, useReducedMotion } from 'motion/react';
import { cx } from '@/lib/cx';
import { EASE_SNAP } from '@/design/motion';
import {
  CopyButton,
  FaqAccordion,
  LineHoverLink,
} from '@/components/vengeance';
import {
  AUDIENCE,
  FAQ,
  GMAIL_COMPOSE_URL,
  HERO,
  HOW_IT_WORKS,
  MAILTO_URL,
  OFFER,
  SPONSOR_EMAIL,
  SPONSOR_PRICE,
  SPONSOR_PRICE_NOTE,
  SPONSOR_SLOTS,
} from './sponsors/sponsorContent';

const SECTION =
  'mx-auto w-full max-w-[1120px] px-5 py-12 sm:px-6 md:py-16';

const CTA =
  'press inline-flex items-center justify-center gap-2 rounded-full px-5 py-3.5 text-[0.875rem] font-semibold leading-none tracking-[-0.01em] transition-colors';

const CTA_SOLID = `${CTA} bg-ink text-paper hover:bg-ink/90`;
const CTA_OUTLINE = `${CTA} border border-line bg-paper text-ink hover:bg-ink/[0.04] dark:bg-transparent`;

export function SponsorsPage() {
  return (
    <main className="border-b border-line bg-paper">
      <section className="border-b border-line">
        <div className="mx-auto grid w-full max-w-[1120px] gap-10 px-5 py-14 sm:px-6 md:py-20 lg:grid-cols-[1.1fr_0.9fr] lg:items-center lg:gap-16">
          <div>
            <HeroTitle />
            <HeroSubline />

            <div className="mt-8 flex flex-wrap items-center gap-3">
              <a href="#offer" className={CTA_SOLID}>
                {HERO.cta}
                <ArrowRight aria-hidden size={14} strokeWidth={2.4} />
              </a>
            </div>
          </div>

          <RateCard />
        </div>
      </section>

      <section id="audience" className={SECTION}>
        <SectionHeader
          index={AUDIENCE.index}
          label={AUDIENCE.label}
          title={AUDIENCE.title}
        />

        <ul className="mt-7 grid gap-3 md:grid-cols-3">
          {AUDIENCE.cards.map((card, index) => (
            <li
              key={card.title}
              className="rounded-[18px] border border-line bg-paper p-5"
            >
              <span className="font-mono text-label font-bold tabular-nums tracking-[0.14em] text-muted">
                {String(index + 1).padStart(2, '0')}
              </span>
              <h3 className="mt-3 font-display text-[1.0625rem] leading-snug text-ink">
                {card.title}
              </h3>
              <p className="mt-2 text-body leading-relaxed text-ink-soft">
                {card.body}
              </p>
            </li>
          ))}
        </ul>
      </section>

      <section id="offer" className={cx(SECTION, 'scroll-mt-24 border-t border-line')}>
        <SectionHeader
          index={OFFER.index}
          label={OFFER.label}
          title={OFFER.title}
        />

        <div className="mt-7 grid gap-4 lg:grid-cols-[1.08fr_0.92fr] lg:gap-6">
          <div className="flex flex-col gap-4">
            <ul className="grid gap-3 sm:grid-cols-2">
              {OFFER.bullets.map((item) => (
                <li
                  key={item}
                  className="flex gap-2.5 rounded-[14px] border border-line bg-paper p-4 text-body leading-snug"
                >
                  <Check
                    aria-hidden
                    size={13}
                    strokeWidth={2.5}
                    className="mt-1 shrink-0 text-ink"
                  />
                  <span className="text-ink-soft">{item}</span>
                </li>
              ))}
            </ul>

            <div className="rounded-[18px] border border-line bg-[#f6f6f6] p-5 dark:bg-white/[0.035]">
              <p className="font-mono text-label font-bold uppercase tracking-[0.14em] text-muted">
                {OFFER.previewCaption}
              </p>
              <ul className="mt-3 grid grid-cols-5 gap-2 sm:gap-3">
                {Array.from({ length: SPONSOR_SLOTS }, (_, index) => (
                  <li key={index} className="flex min-w-0 flex-col">
                    <span
                      className={cx(
                        'flex aspect-square items-center justify-center rounded-[14px] border border-dashed px-1 text-center font-mono text-[0.5625rem] font-bold uppercase leading-tight tracking-[0.05em]',
                        index === 0
                          ? 'border-ink/30 bg-paper text-ink-soft'
                          : 'border-line bg-paper/70 text-muted',
                      )}
                    >
                      {index === 0
                        ? OFFER.previewFirstSlot
                        : OFFER.previewOtherSlot}
                    </span>
                    <span
                      className={cx(
                        'mt-2 truncate text-center font-display text-[0.75rem] leading-snug',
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
          </div>

          <div className="rounded-[24px] border border-ink bg-ink p-1.5 text-paper">
            <div className="rounded-[18px] border border-paper/15 p-6 md:p-7">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <h3 className="font-display text-[1.25rem] leading-snug text-paper">
                    {OFFER.cardTitle}
                  </h3>
                  <p className="mt-2 text-body leading-relaxed text-paper/65">
                    {OFFER.description}
                  </p>
                </div>
                <span className="shrink-0 rounded-full border border-paper/20 px-2.5 py-1 font-mono text-label font-bold uppercase leading-none tracking-[0.1em] text-paper/65">
                  {SPONSOR_PRICE_NOTE}
                </span>
              </div>

              <p className="mt-7 flex items-baseline gap-2">
                <span className="font-display text-[2.25rem] leading-none text-paper">
                  {SPONSOR_PRICE}
                </span>
                <span className="font-mono text-label font-bold uppercase tracking-[0.12em] text-paper/55">
                  / month
                </span>
              </p>

              <a href={MAILTO_URL} className={cx(CTA, 'mt-6 w-full bg-paper text-ink hover:bg-paper/90')}>
                {OFFER.cta}
                <ArrowUpRight aria-hidden size={13} strokeWidth={2.4} />
              </a>

              <div className="mt-3 flex items-center justify-between gap-3 rounded-[14px] border border-paper/15 bg-paper/[0.06] px-3 py-2.5">
                <div className="min-w-0">
                  <p className="font-mono text-[0.625rem] font-bold uppercase tracking-[0.12em] text-paper/45">
                    Direct email
                  </p>
                  <p className="truncate text-[0.75rem] leading-relaxed text-paper/75">
                    {SPONSOR_EMAIL}
                  </p>
                </div>
                <div className="flex shrink-0 items-center gap-1.5">
                  <span className="hidden font-mono text-[0.625rem] font-bold uppercase tracking-[0.1em] text-paper/50 sm:inline">
                    Copy email
                  </span>
                  <CopyButton value={SPONSOR_EMAIL} label="sponsor email" />
                </div>
              </div>

              <p className="mt-3 text-[0.75rem] leading-relaxed text-paper/55">
                Mail app not opening? Write to{' '}
                <LineHoverLink
                  href={MAILTO_URL}
                  className="text-paper underline decoration-paper/30 underline-offset-2 hover:decoration-paper"
                >
                  {SPONSOR_EMAIL}
                </LineHoverLink>{' '}
                or{' '}
                <a
                  href={GMAIL_COMPOSE_URL}
                  target="_blank"
                  rel="noreferrer"
                  className="underline decoration-paper/30 underline-offset-2 hover:decoration-paper"
                >
                  compose in Gmail
                </a>
                .
              </p>
            </div>
          </div>
        </div>
      </section>

      <section
        id="how-it-works"
        className={cx(SECTION, 'border-t border-line')}
      >
        <SectionHeader
          index={HOW_IT_WORKS.index}
          label={HOW_IT_WORKS.label}
          title={HOW_IT_WORKS.title}
        />

        <ol className="mt-7 grid gap-px overflow-hidden rounded-[18px] border border-line bg-line sm:grid-cols-2 lg:grid-cols-4">
          {HOW_IT_WORKS.steps.map((step, position) => (
            <li key={step.title} className="bg-paper p-5">
              <span className="font-mono text-label font-bold tabular-nums tracking-[0.16em] text-muted">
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
      </section>

      <section id="faq" className={cx(SECTION, 'border-t border-line')}>
        <div className="grid gap-8 lg:grid-cols-[0.34fr_0.66fr] lg:gap-14">
          <div>
            <p className="font-mono text-label font-bold uppercase tracking-[0.18em] text-muted">
              <span className="text-ink">{FAQ.index}</span> / {FAQ.label}
            </p>
            <h2 className="mt-2 font-display text-[1.75rem] leading-[1.15] tracking-[-0.02em] text-ink">
              {FAQ.title}
            </h2>
            <p className="mt-3 max-w-sm text-body leading-relaxed text-ink-soft">
              {FAQ.introPrefix}{' '}
              <LineHoverLink
                href={MAILTO_URL}
                className="break-words text-ink transition-colors"
              >
                {SPONSOR_EMAIL}
              </LineHoverLink>
              .
            </p>
          </div>

          <FaqAccordion
            items={FAQ.items.map((entry) => ({
              question: entry.question,
              answer: entry.answer,
            }))}
          />
        </div>
      </section>
    </main>
  );
}

function HeroTitle() {
  const reduced = useReducedMotion();

  return (
    <motion.h1
      aria-label={HERO.title}
      initial={reduced ? false : { y: 18 }}
      animate={{ y: 0 }}
      transition={reduced ? { duration: 0 } : { duration: 0.6, ease: EASE_SNAP }}
      className="max-w-3xl text-balance font-display text-display leading-[1.04] tracking-[-0.03em] text-ink"
    >
      {HERO.title}
    </motion.h1>
  );
}

function HeroSubline() {
  const parts = HERO.subline.split(/(students and developers)/g);

  return (
    <p className="mt-5 max-w-xl text-pretty text-lead leading-relaxed text-ink-soft">
      {parts.map((part, index) => {
        if (part === 'students and developers') {
          return (
            <span
              key={`${part}-${index}`}
              className="box-decoration-clone bg-ink/[0.1] px-0.5 font-medium text-ink"
            >
              {part}
            </span>
          );
        }

        return part;
      })}
    </p>
  );
}

function SectionHeader({
  index,
  label,
  title,
}: {
  index: string;
  label: string;
  title: string;
}) {
  return (
    <header className="border-b border-line pb-5">
      <p className="font-mono text-label font-bold uppercase tracking-[0.18em] text-muted">
        <span className="text-ink">{index}</span> / {label}
      </p>
      <h2 className="mt-2 text-balance font-display text-[1.75rem] leading-[1.15] tracking-[-0.02em] text-ink">
        {title}
      </h2>
    </header>
  );
}

function RateCard() {
  return (
    <div className="rounded-[24px] border border-line bg-[#f6f6f6] p-2 dark:bg-white/[0.035]">
      <div className="rounded-[18px] border border-line bg-paper p-6">
        <div className="flex items-center justify-between gap-3">
          <p className="font-mono text-label font-bold uppercase tracking-[0.14em] text-muted">
            Founding rate
          </p>
          <span aria-hidden className="size-2 rounded-full bg-ink" />
        </div>

        <p className="mt-6 font-display text-[2rem] leading-none tracking-[-0.04em] text-ink sm:text-[2.5rem]">
          {SPONSOR_PRICE} per month
        </p>
        <p className="mt-3 max-w-sm text-body leading-relaxed text-ink-soft">
          One labelled placement on the home page. Five slots in total.
        </p>

        <dl className="mt-6 divide-y divide-line border-y border-line text-[0.8125rem]">
          <div className="flex items-center justify-between gap-4 py-3">
            <dt className="text-muted">Go live</dt>
            <dd className="font-semibold text-ink">Within 2 days</dd>
          </div>
          <div className="flex items-center justify-between gap-4 py-3">
            <dt className="text-muted">Minimum term</dt>
            <dd className="font-semibold text-ink">1 month</dd>
          </div>
          <div className="flex items-center justify-between gap-4 py-3">
            <dt className="text-muted">Placement</dt>
            <dd className="font-semibold text-ink">Labelled sponsor</dd>
          </div>
        </dl>

        <a href="#offer" className={cx(CTA_OUTLINE, 'mt-5 w-full')}>
          See the offer
          <ArrowRight aria-hidden size={14} strokeWidth={2.4} />
        </a>
      </div>
    </div>
  );
}
