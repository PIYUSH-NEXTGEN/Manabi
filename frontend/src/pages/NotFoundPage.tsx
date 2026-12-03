import { Link } from 'react-router-dom';
import { buttonClasses } from '@/design/primitives';
import { FlipText, InteractiveLink } from '@/components/vengeance';

export function NotFoundPage() {
  return (
    <main className="dawn-field border-b border-line">
      <div className="mx-auto flex w-full max-w-[800px] flex-col gap-6 px-5 py-20 sm:px-6">
        <h1
          aria-label="404. Page not found"
          className="font-display text-hero leading-none tracking-[-0.04em] text-danger"
        >
          <span aria-hidden>
            <FlipText text="4" decorative duration={3.2} />
          </span>
          <span aria-hidden className="inline-block align-top text-ink">
            <FlipText text="0" decorative duration={3.2} delay={0.12} />
          </span>
          <span aria-hidden>
            <FlipText text="4" decorative duration={3.2} delay={0.24} />
          </span>
        </h1>
        <p className="max-w-md text-lead leading-relaxed text-muted">
          This page does not exist. The board, though, is very real.
        </p>
        <div className="flex flex-wrap gap-4">
          <InteractiveLink to="/problems">Browse problems</InteractiveLink>
          <Link to="/" className={buttonClasses('secondary')}>
            Back home
          </Link>
        </div>
      </div>
    </main>
  );
}
