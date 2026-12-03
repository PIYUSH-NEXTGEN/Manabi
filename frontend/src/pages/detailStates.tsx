import { Link } from 'react-router-dom';

import { Skeleton } from '@/design/primitives';
import { KineticTextLoader, StaggerText } from '@/components/vengeance';

/** Loading and load-error blocks shared by the problem/project detail pages. */

export function PageSkeleton({ width }: { width: string }) {
  return (
    <div className={`mx-auto ${width} space-y-4 py-16`}>
      <KineticTextLoader text="Loading page" />
      <Skeleton className="h-3 w-40" />
      <Skeleton className="h-16 w-2/3" />
      <Skeleton className="h-40 w-full" />
    </div>
  );
}

export function LoadErrorPanel({
  title,
  message,
  backTo,
  backLabel,
}: {
  title: string;
  message: string;
  backTo: string;
  backLabel: string;
}) {
  return (
    <main className="border-b border-line">
      <div className="mx-auto w-full max-w-[800px] space-y-4 px-5 py-16 sm:px-6">
        <StaggerText
          as="h1"
          text={title}
          className="font-display text-display leading-tight text-ink"
        />
        <p className="text-body leading-relaxed text-ink-soft">{message}</p>
        <Link
          to={backTo}
          className="inline-flex rounded-full border border-line bg-sheet px-4 py-2.5 text-[0.875rem] font-semibold text-ink hover:border-ink/25"
        >
          {backLabel}
        </Link>
      </div>
    </main>
  );
}
