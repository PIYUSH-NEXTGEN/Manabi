import { Link } from 'react-router-dom';
import { motion } from 'motion/react';
import { ArrowUpRight } from 'lucide-react';
import { EASE_SNAP, slideUpReveal } from '@/design/motion';

const POINTS = [
  {
    title: 'Your own repo',
    copy: 'Use a public GitHub repo that belongs to you. Forks and other people’s repos do not count.',
  },
  {
    title: 'README and 5 commits',
    copy: 'Your README explains what you built. At least five commits show the work was done over time.',
  },
  {
    title: 'The project you claimed',
    copy: 'Build what the brief asks for. Do not rename an old project to match the description.',
  },
  {
    title: 'A demo anyone can open',
    copy: 'Share a working demo link and a public repo. Private or empty repos cannot pass.',
  },
  {
    title: 'A clear review',
    copy: 'We check the repo, the README, and how well it matches the brief. Unclear cases go to a person, and you get a clear answer.',
  },
];

const REVEAL = {
  hidden: {},
  show: { transition: { staggerChildren: 0.06, delayChildren: 0.04 } },
};

const ITEM = {
  hidden: { opacity: 0, y: 12 },
  show: { opacity: 1, y: 0, transition: { duration: 0.34, ease: EASE_SNAP } },
};

export function BuildInPublic() {
  return (
    <section className="border-b border-line bg-paper">
      <div className="mx-auto w-full max-w-[1280px] px-5 py-12 sm:px-6 sm:py-14 md:py-20 lg:px-8">
        <div className="grid gap-8 sm:gap-10 lg:grid-cols-[0.85fr_1.15fr] lg:items-start lg:gap-16">
          <motion.div
            variants={slideUpReveal}
            initial="hidden"
            whileInView="show"
            viewport={{ once: true, amount: 0.35 }}
            className="lg:sticky lg:top-24"
          >
            <p className="font-mono text-label font-bold uppercase tracking-[0.18em] text-muted">
              <span className="text-ink">03</span> / Submission &amp; review
            </p>
            <h2 className="mt-3 text-balance font-display text-display leading-[1.05] tracking-[-0.03em] text-ink">
              Submit your project.
              <br />
              <span className="text-ink/55">Here’s how we check it.</span>
            </h2>
            <p className="mt-4 max-w-md text-body leading-relaxed text-ink-soft sm:mt-5">
              Every project goes through the same five checks before it appears
              on the board. Read them once, then submit with confidence.
            </p>

            <div className="mt-6 sm:mt-8">
              <Link
                to="/about"
                className="group inline-flex items-center justify-center gap-1.5 rounded-full px-3 py-3 text-[0.875rem] font-semibold text-ink transition-colors hover:bg-[#e0e0e0]/60 dark:hover:bg-tint"
              >
                <span className="relative">
                  Read the review guide
                  <span
                    aria-hidden
                    className="absolute inset-x-0 -bottom-0.5 h-px origin-left scale-x-0 bg-current transition-transform duration-300 group-hover:scale-x-100 motion-reduce:transition-none"
                  />
                </span>
                <ArrowUpRight
                  aria-hidden
                  size={14}
                  strokeWidth={2.4}
                  className="transition-transform duration-300 group-hover:-translate-y-0.5 group-hover:translate-x-0.5 motion-reduce:transition-none"
                />
              </Link>
            </div>
          </motion.div>

          <motion.ol
            variants={REVEAL}
            initial="hidden"
            whileInView="show"
            viewport={{ once: true, amount: 0.15 }}
            className="border-t border-line"
          >
            {POINTS.map(({ title, copy }, index) => (
              <motion.li
                key={title}
                variants={ITEM}
                className="grid grid-cols-[1.75rem_1fr] gap-x-3 border-b border-line py-4 sm:grid-cols-[2.5rem_1fr] sm:gap-x-6 sm:py-6"
              >
                <span
                  aria-hidden
                  className="pt-0.5 font-mono text-label font-bold tabular-nums text-muted"
                >
                  {String(index + 1).padStart(2, '0')}
                </span>
                <div className="min-w-0">
                  <h3 className="font-display text-[1rem] font-semibold leading-snug tracking-[-0.01em] text-ink sm:text-[1.125rem]">
                    {title}
                  </h3>
                  <p className="mt-1.5 max-w-xl text-[0.875rem] leading-relaxed text-ink-soft sm:text-[0.9375rem]">
                    {copy}
                  </p>
                </div>
              </motion.li>
            ))}
          </motion.ol>
        </div>
      </div>
    </section>
  );
}
