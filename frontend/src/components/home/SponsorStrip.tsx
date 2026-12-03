import { ArrowUpRight } from 'lucide-react';
import { SPONSORS } from '@/lib/sponsors';
import { LineHoverLink } from '@/components/vengeance';

/**
 * A slim trust strip directly under the hero. It gives sponsors their earliest
 * and most visible placement without competing with the headline: a small icon,
 * the site name, and a quiet route to the sponsorship page.
 */
export function SponsorStrip() {
  if (SPONSORS.length === 0) return null;

  return (
    <section
      aria-labelledby="backed-by-label"
      className="border-b border-line bg-paper"
    >
      <div className="mx-auto flex w-full max-w-[1280px] flex-row items-center justify-between gap-2 px-4 py-4 sm:gap-8 sm:px-6 sm:py-6 lg:px-8">
        <p
          id="backed-by-label"
          className="shrink-0 whitespace-nowrap font-mono text-[0.5625rem] font-bold uppercase tracking-[0.12em] text-muted sm:text-label sm:tracking-[0.18em]"
        >
          Backed by
        </p>

        <ul className="flex flex-nowrap items-center justify-center gap-x-3 sm:gap-x-7">
          {SPONSORS.map((sponsor) => (
            <li key={sponsor.name} className="shrink-0">
              <a
                href={sponsor.href}
                target="_blank"
                rel="noreferrer noopener"
                aria-label={sponsor.name}
                className="group inline-flex items-center gap-2 whitespace-nowrap sm:gap-2.5"
              >
                <span className="flex size-8 shrink-0 items-center justify-center overflow-hidden rounded-[0.55rem] border border-line bg-white shadow-[0_1px_2px_rgba(10,11,13,0.06)] transition-[transform,box-shadow,border-color] duration-300 ease-out group-hover:-translate-y-0.5 group-hover:scale-105 group-hover:border-ink/20 group-hover:shadow-[0_6px_14px_-6px_rgba(10,11,13,0.25)] motion-reduce:transition-none motion-reduce:group-hover:transform-none sm:size-9 dark:bg-white">
                  {sponsor.icon ? (
                    <img
                      src={sponsor.icon}
                      alt=""
                      loading="eager"
                      decoding="async"
                      className="size-full scale-[1.2] object-contain transition-transform duration-300 ease-out group-hover:scale-[1.3] motion-reduce:transition-none"
                    />
                  ) : (
                    <span
                      aria-hidden
                      className="font-display text-[0.875rem] leading-none text-ink"
                    >
                      {sponsor.name.slice(0, 1)}
                    </span>
                  )}
                </span>
                <span className="hidden text-[0.8125rem] font-semibold tracking-[-0.01em] text-ink transition-colors group-hover:text-ink-soft sm:inline sm:text-[0.9375rem]">
                  {sponsor.name}
                </span>
              </a>
            </li>
          ))}
        </ul>

        <LineHoverLink
          to="/sponsors"
          className="group inline-flex shrink-0 items-center gap-1 whitespace-nowrap rounded-full text-[0.6875rem] font-semibold text-muted transition-colors hover:text-ink sm:gap-1.5 sm:text-[0.8125rem]"
        >
          Become a sponsor
          <ArrowUpRight
            aria-hidden
            size={13}
            strokeWidth={2.4}
            className="transition-transform duration-200 group-hover:-translate-y-0.5 group-hover:translate-x-0.5"
          />
        </LineHoverLink>
      </div>
    </section>
  );
}
