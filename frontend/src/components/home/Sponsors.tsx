import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { Check, Plus } from 'lucide-react';
import { X_URL } from '@/lib/socials';
import { SPONSORS } from '@/lib/sponsors';
import { SPONSOR_PRICE, SPONSOR_SLOTS } from '@/pages/sponsors/sponsorContent';
import { LineHoverLink, StaggerText } from '@/components/vengeance';

const SLOT_COUNT = SPONSOR_SLOTS;

const PERKS: { id: string; content: ReactNode }[] = [
  {
    id: 'placement',
    content: 'Your logo and name on the MANABI home page',
  },
  {
    id: 'shoutout',
    content: (
      <>
        A shoutout on our LinkedIn,{' '}
        <LineHoverLink
          href={X_URL}
          target="_blank"
          rel="noreferrer"
          className="font-semibold text-ink transition-colors hover:text-sky-strong"
        >
          X
        </LineHoverLink>{' '}
        and our Discord community
      </>
    ),
  },
  {
    id: 'project',
    content: 'Suggest your own project - it will be featured on the MANABI projects page',
  },
];

// Sponsors appear in slot order. Add one in `@/lib/sponsors` and its tile shows
// the sponsor's icon and name; clicking it opens the sponsor's website.
export function Sponsors() {
  return (
    <section
      aria-labelledby="sponsors-heading"
      className="relative overflow-hidden border-b border-line bg-paper"
    >
      <div
        aria-hidden
        className="pointer-events-none absolute -right-28 top-6 size-[24rem] rounded-full bg-sky/20 blur-3xl dark:hidden"
      />
      <div
        aria-hidden
        className="pointer-events-none absolute -bottom-20 -left-32 size-[20rem] rounded-full bg-lime/15 blur-3xl dark:hidden"
      />

      <div className="relative mx-auto w-full max-w-[1280px] px-5 pt-16 pb-24 sm:px-6 sm:pb-16 md:py-20 lg:px-8">
        <div className="max-w-xl">
          <p className="font-mono text-label font-bold uppercase tracking-[0.18em] text-muted">
            <span className="text-ink">04</span> / Sponsors
          </p>
          <StaggerText
            as="h2"
            id="sponsors-heading"
            text="Sponsors."
            className="mt-3 font-display text-display leading-[1.03] tracking-[-0.03em] text-ink"
          />
          <p className="mt-4 text-body leading-relaxed text-ink-soft">
            MANABI is free to use, and it stays that way.
          </p>
        </div>

        <ul className="mt-9 grid max-w-4xl grid-cols-2 gap-6 sm:grid-cols-3 sm:gap-7 lg:grid-cols-5 lg:gap-8">
          {Array.from({ length: SLOT_COUNT }, (_, index) => {
            const sponsor = SPONSORS[index];

            return (
              <li key={sponsor?.name ?? `open-${index}`}>
                {sponsor ? (
                  <a
                    href={sponsor.href}
                    target="_blank"
                    rel="noreferrer noopener"
                    className="group flex flex-col"
                  >
                    <span className="sponsor-tile flex aspect-square items-center justify-center overflow-hidden rounded-[1.2rem] border border-line bg-paper shadow-soft transition-colors group-hover:border-ink/25 group-hover:bg-tint dark:bg-white dark:group-hover:bg-white">
                      {sponsor.icon ? (
                        <img
                          src={sponsor.icon}
                          alt=""
                          loading="lazy"
                          className="size-full scale-[1.35] object-contain"
                        />
                      ) : (
                        <span
                          aria-hidden
                          className="flex size-9 items-center justify-center rounded-[0.6rem] bg-tint font-display text-[1rem] leading-none text-ink"
                        >
                          {sponsor.name.slice(0, 1)}
                        </span>
                      )}
                    </span>
                    <span className="mt-3 block text-balance text-center font-display text-[0.875rem] font-medium leading-snug text-ink">
                      {sponsor.name}
                    </span>
                    {sponsor.blurb ? (
                      <span className="mt-1 block text-balance text-center text-[0.75rem] leading-snug text-muted">
                        {sponsor.blurb}
                      </span>
                    ) : null}
                  </a>
                ) : (
                  <Link
                    to="/sponsors"
                    aria-label={`Sponsor slot ${index + 1}, open, ${SPONSOR_PRICE}/month`}
                    className="group flex flex-col"
                  >
                    <span className="flex aspect-square items-center justify-center rounded-[1.2rem] border border-dashed border-line bg-tint/40 text-muted transition-colors group-hover:border-sky-strong group-hover:bg-sky/20 group-hover:text-ink dark:bg-sheet">
                      <Plus
                        aria-hidden
                        size={22}
                        strokeWidth={2}
                        className="transition-transform duration-200 group-hover:scale-110"
                      />
                    </span>
                    <span className="mt-2 block text-center font-mono text-label font-bold uppercase tracking-[0.12em] text-muted transition-colors group-hover:text-ink">
                      {SPONSOR_PRICE}/M
                    </span>
                  </Link>
                )}
              </li>
            );
          })}
        </ul>

        <div className="mt-10 max-w-md">
          <p className="font-mono text-label font-bold uppercase tracking-[0.16em] text-muted">
            What sponsors get
          </p>
          <ul className="mt-4 flex flex-col gap-2.5">
            {PERKS.map((perk) => (
              <li key={perk.id} className="flex gap-2.5 text-body leading-snug text-ink-soft">
                <Check
                  aria-hidden
                  size={13}
                  strokeWidth={2.6}
                  className="mt-0.5 shrink-0 text-accent"
                />
                <span>{perk.content}</span>
              </li>
            ))}
          </ul>
        </div>

        <p className="mt-6 text-body leading-relaxed text-ink-soft">
          Want your project here?{' '}
          <LineHoverLink
            to="/sponsors"
            className="font-semibold text-ink transition-colors hover:text-sky-strong"
          >
            See how sponsorship works
          </LineHoverLink>
          .
        </p>
      </div>
    </section>
  );
}
