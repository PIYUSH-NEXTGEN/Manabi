import { useState, type ReactNode } from 'react';
import { ArrowRight } from 'lucide-react';
import {
  Button,
  buttonClasses,
  Dialog,
  IndexCard,
  Input,
  Marquee,
  Skeleton,
  Stamp,
  Tabs,
  Tag,
  useToast,
  type StampTone,
} from '@/design/primitives';
import {
  AsciiGlitchLink,
  CopyButton,
  EmptyState,
  FaqAccordion,
  FlipText,
  GlowBorderCard,
  GlowLink,
  HighlightGrid,
  InteractiveLink,
  LineHoverLink,
  MagneticButton,
  PixelatedImageTrail,
  StaggerText,
  StatsCounter,
  TapReveal,
} from '@/components/vengeance';

const STAMP_TONES: StampTone[] = [
  'open',
  'closed',
  'ai-suggested',
  'new',
  'active',
  'stale',
  'not-started',
];

const MARQUEE_ITEMS = ['Source one', 'Source two', 'Source three', 'Source four'];
const TRAIL_IMAGES = ['/ansimuz.png', '/footer.webp'];

function Section({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  return (
    <section className="flex flex-col gap-3">
      <h2 className="border-b border-line pb-2 font-mono text-label font-bold uppercase tracking-[0.16em] text-ink-soft">
        {title}
      </h2>
      {children}
    </section>
  );
}

export function KitPage() {
  const pushToast = useToast();
  const [name, setName] = useState('');
  const [track, setTrack] = useState('learning');

  return (
    <main className="mx-auto flex w-[min(960px,92vw)] flex-col gap-10 py-10">
      <header className="flex flex-col gap-2">
        <p className="font-mono text-label font-bold uppercase tracking-[0.14em] text-muted">
          Design system / dawn editorial
        </p>
        <StaggerText
          as="h1"
          text="MANABI /_kit"
          className="font-display text-display leading-[1.02] tracking-[-0.03em]"
        />
      </header>

      <Section title="Button">
        <div className="flex flex-wrap items-center gap-4">
          <Button>Primary</Button>
          <Button variant="secondary">Secondary</Button>
          <Button variant="danger">Danger</Button>
          <Button variant="link">Link</Button>
          <Button disabled>Disabled</Button>
        </div>
      </Section>

      <Section title="Stamp">
        <div className="flex flex-wrap items-center gap-4">
          {STAMP_TONES.map((tone) => (
            <Stamp key={tone} tone={tone} />
          ))}
        </div>
      </Section>

      <Section title="Tag">
        <div className="flex flex-wrap items-center gap-3">
          <Tag>python</Tag>
          <Tag>ml</Tag>
          <Tag>governance</Tag>
        </div>
      </Section>

      <Section title="Input">
        <div className="max-w-md">
          <Input
            label="Search problems"
            placeholder="e.g. crop disease"
            value={name}
            onChange={(event) => setName(event.target.value)}
          />
        </div>
        <div className="max-w-md">
          <Input label="Repo URL" defaultValue="not-a-url" error="Enter a valid repo URL" />
        </div>
      </Section>

      <Section title="IndexCard">
        <div className="grid gap-6 md:grid-cols-2">
          <GlowBorderCard className="rounded-card">
            <IndexCard
              sourceId="SIH26017"
              field="web-dev"
              title="Crop disease triage"
              summary="Sample card for the design kit. Real cards come from the API."
              difficulty="beginner"
            />
          </GlowBorderCard>
          <GlowBorderCard className="rounded-card" animationDuration={11}>
            <IndexCard
              sourceId="OGDC-04"
              field="aiml"
              title="Ambulance ETA board"
              difficulty="intermediate"
            />
          </GlowBorderCard>
        </div>
      </Section>

      <Section title="Vengeance motion">
        <div className="flex flex-wrap items-center gap-6">
          <StaggerText
            as="p"
            text="Motion, without the weight."
            className="font-display text-[1.25rem] text-ink"
          />
          <FlipText
            text="KIT"
            className="font-display text-[2rem] leading-none tracking-[-0.03em] text-accent"
          />
          <span className="font-display text-[1.5rem] text-ink">
            <StatsCounter value={1250} suffix="+" duration={0.6} />
          </span>
        </div>
        <div className="max-w-xl">
          <HighlightGrid
            label="Sample tracks"
            columns={3}
            items={[
              { id: 'resume', label: 'Resume', meta: '12 briefs', active: track === 'resume', onSelect: () => setTrack('resume') },
              { id: 'hackathon', label: 'Hackathon', meta: '08 briefs', active: track === 'hackathon', onSelect: () => setTrack('hackathon') },
              { id: 'learning', label: 'Learning', meta: '16 briefs', active: track === 'learning', onSelect: () => setTrack('learning') },
            ]}
          />
        </div>
      </Section>

      <Section title="Vengeance actions">
        <div className="flex flex-wrap items-center gap-4">
          <MagneticButton className={buttonClasses('primary')}>
            Magnetic primary
          </MagneticButton>
          <InteractiveLink href="/problems" tone="outline">
            Interactive link
          </InteractiveLink>
          <GlowLink href="/sponsors" icon={<ArrowRight aria-hidden size={14} strokeWidth={2.4} />}>
            Glow link
          </GlowLink>
          <AsciiGlitchLink
            href="/problems"
            text="ASCII ripple"
            className="font-mono text-label font-bold uppercase tracking-[0.14em] text-ink"
          />
        </div>
        <div className="flex flex-wrap items-center gap-4">
          <span className="rounded-full border border-line bg-sheet px-4 py-2 font-mono text-label">
            npm run dev
          </span>
          <CopyButton value="npm run dev" label="dev command" />
          <LineHoverLink href="/problems" className="text-body font-semibold text-ink">
            Browse the board
          </LineHoverLink>
        </div>
        <FaqAccordion
          items={[
            {
              question: 'Does the accordion move focus?',
              answer:
                'No. It keeps the trigger in place and only reveals the answer, so keyboard users never lose their spot.',
            },
            {
              question: 'Does the line link work externally?',
              answer: 'Yes. The same underline treatment works for internal and external URLs.',
            },
          ]}
          className="max-w-xl"
        />
      </Section>

      <Section title="Empty state">
        <EmptyState
          role="note"
          title="Nothing here yet"
          description="A quiet placeholder for lists that have no records."
          className="max-w-xl"
        />
      </Section>

      <Section title="Tap reveal">
        <TapReveal className="max-w-xl" label="Tap to reveal the note">
          <p className="font-mono text-label font-bold uppercase tracking-[0.16em] text-muted">
            Sealed note
          </p>
          <p className="mt-2 text-body leading-relaxed text-ink">
            The pixel field dissolves from the point you tap, then leaves the
            content in place with a quiet way to seal it again.
          </p>
        </TapReveal>
      </Section>

      <Section title="Pixelated image trail">
        <div className="relative h-44 overflow-hidden rounded-card border border-line bg-tint/40">
          <PixelatedImageTrail
            images={TRAIL_IMAGES}
            imageSize={110}
            spawnThreshold={44}
            smoothing={0.24}
          />
          <p className="relative z-10 max-w-xs p-5 font-mono text-label font-bold uppercase tracking-[0.14em] text-muted">
            Move the pointer across this panel
          </p>
        </div>
      </Section>

      <Section title="Difficulty squares">
        <div className="flex flex-wrap items-center gap-4 font-mono text-body font-bold uppercase tracking-widest">
          <span>
            <span aria-hidden>■□□</span> beginner
          </span>
          <span>
            <span aria-hidden>■■□</span> intermediate
          </span>
          <span>
            <span aria-hidden>■■■</span> advanced
          </span>
        </div>
      </Section>

      <Section title="Tabs">
        <div className="max-w-xl">
          <Tabs
            tabs={[
              { value: 'url', label: 'From URL', content: 'Paste a source URL. The backend fetches and drafts a problem.' },
              { value: 'text', label: 'Paste text', content: 'Paste the raw problem statement text instead.' },
            ]}
          />
        </div>
      </Section>

      <Section title="Skeleton">
        <div className="flex flex-col gap-3">
          <Skeleton className="h-16" />
          <Skeleton className="h-16 w-2/3" />
        </div>
      </Section>

      <Section title="Marquee">
        <Marquee items={MARQUEE_ITEMS} label="Sample sources" />
      </Section>

      <Section title="Dialog">
        <Dialog title="Sample dialog" triggerLabel="Open dialog">
          A soft floating sheet over a dimmed page. Esc or the × closes it.
        </Dialog>
      </Section>

      <Section title="Toast">
        <div className="flex flex-wrap gap-4">
          <Button onClick={() => pushToast('Saved to the board')}>Fire info toast</Button>
          <Button variant="danger" onClick={() => pushToast('Something broke', 'error')}>
            Fire error toast
          </Button>
        </div>
      </Section>

      <Section title="Divider stripes">
        <div className="bg-stripes h-8" />
      </Section>
    </main>
  );
}
