import { useLayoutEffect, useRef, useState, type ReactNode } from "react";
import { useParams } from "react-router-dom";
import { motion } from "motion/react";
import { ArrowUpRight } from "lucide-react";
import { cx } from "@/lib/cx";
import { EASE_SNAP, slideUpReveal } from "@/design/motion";
import { Button, buttonClasses } from "@/design/primitives";
import { LoadErrorPanel, PageSkeleton } from "@/pages/detailStates";
import { NotFoundPage } from "@/pages/NotFoundPage";
import { ProjectProgressBadge } from "@/components/problems/ProjectProgressBadge";
import { SubmitProjectDialog } from "@/components/problems/SubmitProjectDialog";
import { SubmitProjectPanel } from "@/components/problems/SubmitProjectPanel";
import { TechStackTag } from "@/components/problems/TechStackTag";
import {
  EmptyState,
  GlowBorderCard,
  LineHoverLink,
  StaggerText,
} from "@/components/vengeance";
import { GithubMark } from "@/components/icons/GithubMark";
import { LikeHeart } from "@/components/common/LikeHeart";
import { GlossaryHint } from "@/components/glossary/GlossaryHint";
import { GlossaryText } from "@/components/glossary/GlossaryText";
import { useProblem } from "@/hooks/useProblem";
import { useStarToggle } from "@/hooks/useStarToggle";
import { loginUrl, projectOwnerUsername } from "@/api/client";
import type { ProblemDetail, ProblemOut } from "@/api/client";

const panelHeading =
  "font-mono text-label font-bold uppercase tracking-[0.18em]";
const microLabel =
  "font-mono text-label font-bold uppercase tracking-[0.16em] text-muted";

const miniStarButton =
  "inline-flex items-center gap-1.5 rounded-full border border-line bg-transparent px-2.5 py-1 font-mono text-label font-bold uppercase tracking-[0.1em] text-ink transition-colors hover:border-ink/25 hover:text-accent disabled:opacity-45";

function MiniStarButton({
  project,
}: {
  project: NonNullable<ProblemDetail["projects"]>[number];
}) {
  const starredByMe = Boolean(project.starred_by_me);
  const count = project.star_count ?? 0;
  const { loggedIn, pending, toggle } = useStarToggle(
    'project',
    project.id,
    starredByMe,
  );
  const [pop, setPop] = useState(0);

  const label = (
    <>
      <LikeHeart filled={starredByMe} size={11} pop={pop} />
      {count > 0 ? count : "like"}
    </>
  );

  if (!loggedIn) {
    return (
      <a
        href={loginUrl()}
        title="Log in to like this project"
        aria-label="Log in to like this project"
        className={miniStarButton}
      >
        {label}
      </a>
    );
  }

  return (
    <button
      type="button"
      onClick={() => {
        setPop((value) => value + 1);
        toggle();
      }}
      disabled={pending}
      aria-pressed={starredByMe}
      aria-label={starredByMe ? "Unlike this project" : "Like this project"}
      title={starredByMe ? "Click to remove your like" : "Click to like this project"}
      className={miniStarButton}
    >
      {label}
    </button>
  );
}

function ProblemStarButton({
  problemId,
  starCount,
  starredByMe,
}: {
  problemId: number;
  starCount: number;
  starredByMe: boolean;
}) {
  const { loggedIn, pending, toggle } = useStarToggle(
    'problem',
    problemId,
    starredByMe,
  );
  const [pop, setPop] = useState(0);

  const label = (
    <>
      <LikeHeart filled={starredByMe} size={13} pop={pop} />
      {starCount > 0
        ? `${starCount} ${starCount === 1 ? "like" : "likes"}`
        : "Like the idea"}
    </>
  );

  if (!loggedIn) {
    return (
      <a
        href={loginUrl()}
        title="Log in to like this problem"
        aria-label="Log in to like this problem"
        className={cx(buttonClasses("secondary", "px-3 py-2"), "press")}
      >
        {label}
      </a>
    );
  }

  return (
    <Button
      variant="secondary"
      size="small"
      onClick={() => {
        setPop((value) => value + 1);
        toggle();
      }}
      disabled={pending}
      aria-pressed={starredByMe}
      aria-label={starredByMe ? "Unlike this problem" : "Like this problem"}
      title={starredByMe ? "Click to remove your like" : "Click to like this problem"}
    >
      {label}
    </Button>
  );
}

function ProjectsInTheWild({
  projects,
}: {
  projects: ProblemDetail["projects"];
}) {
  return (
    <section>
      <h2
        className={cx(
          panelHeading,
          "border-b border-line pb-2.5 text-ink-soft",
        )}
      >
        Projects in the wild
      </h2>
      <ul className="flex list-none flex-col">
        {projects.map((project) => {
          const owner = projectOwnerUsername(project.owner);
          const completed = project.completed_at != null;
          return (
            <li
              key={project.id}
              className="flex flex-col gap-2 border-b border-line py-3.5"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <span className="flex min-w-0 flex-wrap items-center gap-2">
                  <GithubMark size={13} className="shrink-0 text-muted" />
                  <span className="truncate font-mono text-label font-bold">
                    {project.repo_name}
                  </span>
                  {completed ? (
                    <span
                      title={
                        project.demo_url != null
                          ? `Demo: ${project.demo_url}`
                          : "Marked as completed"
                      }
                      className="font-mono text-label font-bold uppercase tracking-widest text-accent"
                    >
                      ✓ Completed
                    </span>
                  ) : null}
                </span>
                <span className="flex flex-wrap items-center gap-2">
                  <MiniStarButton project={project} />
                  <ProjectProgressBadge progress={project.progress} />
                </span>
              </div>
              {owner ? (
                <p
                  className={cx(
                    microLabel,
                    "normal-case tracking-normal",
                  )}
                >
                  by {owner}
                  {project.open_for_contributors
                    ? " · open to contributors"
                    : null}
                </p>
              ) : null}
              <LineHoverLink
                to={`/projects/${project.id}`}
                className="group inline-flex w-fit items-center gap-1 font-mono text-label font-bold uppercase tracking-[0.16em] text-accent hover:text-ink"
              >
                Open project
                <ArrowUpRight
                  aria-hidden
                  size={11}
                  strokeWidth={2.6}
                  className="transition-transform group-hover:-translate-y-0.5 group-hover:translate-x-0.5"
                />
              </LineHoverLink>
            </li>
          );
        })}
        {projects.length === 0 ? (
          <li className="border-b border-line py-3">
            <EmptyState
              role="note"
              title="No projects linked yet"
              description="Be the first to build this brief."
              className="border-0 bg-transparent px-0 py-2"
            />
          </li>
        ) : null}
      </ul>
    </section>
  );
}

type BuildGuidePhase = NonNullable<ProblemOut["build_guide"]>[number];

function summaryParagraphs(summary: string): string[] {
  return summary
    .split(/\n\s*\n/)
    .map((paragraph) => paragraph.trim().replace(/\s+/g, " "))
    .filter(Boolean);
}

function descriptionParagraphs(
  summary: string,
  whoAffected: string,
  whyMatters: string,
): string[] {
  const paragraphs = summaryParagraphs(summary);
  paragraphs.push(
    `This project is for ${whoAffected.toLowerCase()}. ${whyMatters}`,
  );
  return paragraphs;
}

// Briefs without a curated guide get a stack-agnostic phase roadmap built
// from the existing approaches steps.
function guideFromApproaches(approaches: string[]): BuildGuidePhase[] {
  return approaches.map((step, index) => ({
    title: `Phase ${index + 1}`,
    summary: step,
    steps: [],
  }));
}

function Section({
  number,
  title,
  children,
}: {
  number: string;
  title: string;
  children: ReactNode;
}) {
  return (
    <motion.section
      variants={slideUpReveal}
      initial="hidden"
      whileInView="show"
      viewport={{ once: true, amount: 0.2 }}
      className="border-t border-line py-9 first:border-t-0 first:pt-0"
    >
      <div className="flex items-baseline gap-3">
        <span className="font-mono text-label font-bold tracking-[0.16em] text-accent">
          {number}
        </span>
        <h2 className={panelHeading}>{title}</h2>
      </div>
      <div className="mt-4">{children}</div>
    </motion.section>
  );
}

// The build guide is long, so it stays behind a button until the reader asks
// for it. Showing it up front buried the work that comes after it.
function BuildGuideSection({
  number,
  guide,
}: {
  number: string;
  guide: BuildGuidePhase[];
}) {
  const [open, setOpen] = useState(false);

  return (
    <Section number={number} title="Build guide">
      <Button
        variant="secondary"
        size="default"
        onClick={() => setOpen((current) => !current)}
        aria-expanded={open}
        aria-controls="build-guide-panel"
      >
        {open ? "Hide build guide" : "See the build guide for this project"}
      </Button>
      {open ? (
        <div id="build-guide-panel" className="mt-5">
          <p className="max-w-3xl text-body leading-relaxed text-ink-soft">
            <GlossaryText
              text="Work through the phases in order. Each one should leave you with something that works. Use any language, framework or database, and swap tools whenever you want."
            />
          </p>
          {guide.length > 0 ? (
            <ol className="mt-5 flex list-none flex-col gap-6">
              {guide.map((phase, index) => (
                <li
                  key={`${phase.title}-${index}`}
                  className="rounded-panel border border-line bg-sheet p-5"
                >
                  <p className="flex items-baseline gap-3">
                    <span className="font-mono text-label font-bold tracking-[0.16em] text-accent">
                      {String(index + 1).padStart(2, "0")}
                    </span>
                    <span className="font-display text-[1.0625rem] tracking-[-0.01em] text-ink">
                      <GlossaryText text={phase.title} />
                    </span>
                  </p>
                  {phase.summary ? (
                    <p className="mt-2.5 max-w-2xl text-body leading-relaxed text-ink-soft">
                      <GlossaryText text={phase.summary} />
                    </p>
                  ) : null}
                  {(phase.steps ?? []).length > 0 ? (
                    <ol className="mt-4 flex list-none flex-col gap-2.5">
                      {(phase.steps ?? []).map((step, stepIndex) => (
                        <li
                          key={step}
                          className="flex gap-3 text-body leading-relaxed text-ink-soft"
                        >
                          <span className="shrink-0 font-mono text-label font-bold leading-relaxed text-accent">
                            {index + 1}.{stepIndex + 1}
                          </span>
                          <GlossaryText text={step} />
                        </li>
                      ))}
                    </ol>
                  ) : null}
                </li>
              ))}
            </ol>
          ) : (
            <p className="mt-4 max-w-3xl text-body leading-relaxed text-ink-soft">
              This brief does not have a step-by-step guide yet. Start with the
              smallest version where one core flow works from start to finish.
              Then improve the part that bothers you most.
            </p>
          )}
        </div>
      ) : null}
    </Section>
  );
}

// Bullet templates are reference material, not the main read, so they wait
// behind a button the same way the build guide does.
function ResumeBulletsSection({
  number,
  bullets,
}: {
  number: string;
  bullets: NonNullable<NonNullable<ProblemDetail["resume_kit"]>["resume_bullets"]>;
}) {
  const [open, setOpen] = useState(false);

  return (
    <Section number={number} title="Resume bullet template">
      <Button
        variant="secondary"
        size="default"
        onClick={() => setOpen((current) => !current)}
        aria-expanded={open}
        aria-controls="resume-bullets-panel"
      >
        {open
          ? "Hide resume bullet points"
          : "See resume bullet points for this project"}
      </Button>
      {open ? (
        <div id="resume-bullets-panel" className="mt-5">
          <p className="max-w-3xl text-body leading-relaxed text-ink-soft">
            Replace the braces with numbers from your own build. Do not make
            them up. The example shows what a finished bullet looks like.
          </p>
          <ul className="mt-4 max-w-3xl space-y-4">
            {bullets.map((resumeBullet) => (
              <li
                key={resumeBullet.bullet}
                className="rounded-panel border border-line bg-sheet p-4"
              >
                <p className="font-mono text-body leading-relaxed text-ink">
                  <GlossaryText text={resumeBullet.bullet} />
                </p>
                {resumeBullet.example ? (
                  <p className="mt-2.5 text-body leading-relaxed text-ink-soft">
                    <span className={cx(microLabel, "mr-2 text-muted")}>
                      Example
                    </span>
                    <GlossaryText text={resumeBullet.example} />
                  </p>
                ) : null}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
    </Section>
  );
}

export function ProblemDetailPage() {
  const { id } = useParams();
  const problemId = Number(id);

  if (!Number.isInteger(problemId) || problemId <= 0) {
    return <NotFoundPage />;
  }

  return <DetailView problemId={problemId} />;
}

function DetailView({ problemId }: { problemId: number }) {
  const problem = useProblem(problemId);
  const pageRef = useRef<HTMLElement>(null);

  // Glossary words appear in several sections. Keep the dotted underline on
  // the first occurrence of each word in the page and drop it from repeats.
  useLayoutEffect(() => {
    const root = pageRef.current;
    if (!root) return;

    const seen = new Set<string>();
    root
      .querySelectorAll<HTMLElement>("[data-glossary-term]")
      .forEach((term) => {
        if (term.dataset.glossaryAlways === "true") return;
        const id = term.dataset.glossaryTerm;
        if (!id) return;
        if (seen.has(id)) {
          term.style.textDecorationLine = "none";
        } else {
          seen.add(id);
          term.style.textDecorationLine = "";
        }
      });
  }, [problem.data]);

  if (problem.isPending) {
    return (
      <main className="border-b border-line bg-paper">
        <PageSkeleton width="w-full max-w-[1280px] px-5 sm:px-6 lg:px-8" />
      </main>
    );
  }

  if (problem.isError) {
    if (problem.error.status === 404) {
      return <NotFoundPage />;
    }
    return (
      <LoadErrorPanel
        title="Could not load this problem"
        message={problem.error.message}
        backTo="/problems"
        backLabel="Back to the board"
      />
    );
  }

  const data = problem.data;
  const isHackathon = data.goal === "hackathon";
  const isResume = data.goal === "resume";
  const isLearning = data.goal === "learning";
  const techCategory =
    data.field === "aiml" ? "AI & data" : "Web & code";
  const paragraphs = descriptionParagraphs(
    data.summary,
    data.who_affected,
    data.why_matters,
  );
  const learningConcepts = data.learning_concepts ?? [];
  const guide = data.build_guide?.length
    ? data.build_guide
    : guideFromApproaches(data.approaches);
  const resumeKit = isResume ? data.resume_kit : undefined;

  // Section numbers are assigned in render order, so the optional "what
  // you'll learn" section never leaves a gap in the numbering.
  let sectionCounter = 0;
  const nextSectionNumber = () =>
    String((sectionCounter += 1)).padStart(2, "0");

  return (
    <main ref={pageRef} className="border-b border-line bg-paper">
      <div className="mx-auto w-full max-w-[1280px] px-5 py-10 sm:px-6 md:py-14 lg:px-8">
        <motion.header
          variants={slideUpReveal}
          initial="hidden"
          animate="show"
          transition={{ duration: 0.35, ease: EASE_SNAP }}
          className="grid gap-8 border-b border-line py-9 md:grid-cols-[minmax(0,1fr)_290px] md:gap-12"
        >
          <div>
            <StaggerText
              as="h1"
              text={data.title}
              className="text-balance font-display text-display leading-[1.05] tracking-[-0.03em]"
            />

            {/* On mobile the side column stacks below the whole brief, so the
                reading tip sits here instead. Desktop keeps it in the column. */}
            <div className="mt-5 md:hidden">
              <GlossaryHint />
            </div>

            {isHackathon ? (
              <div className="mt-6 max-w-3xl space-y-6 border-l-2 border-accent/50 pl-5 text-body leading-relaxed text-ink-soft ">
                <div>
                  <p className={cx(microLabel, "text-accent")}>The problem</p>
                  <div className="mt-2 space-y-3">
                    {summaryParagraphs(data.summary).map((paragraph) => (
                      <p key={paragraph}>
                        <GlossaryText text={paragraph} />
                      </p>
                    ))}
                  </div>
                </div>
                <div>
                  <p className={cx(microLabel, "text-accent")}>
                    Who has this problem
                  </p>
                  <div className="mt-2 space-y-2">
                    <p>
                      <GlossaryText text={data.who_affected} />
                    </p>
                    <p>
                      <GlossaryText text={data.why_matters} />
                    </p>
                  </div>
                </div>
                {data.approaches.length > 0 ? (
                  <div>
                    <p className={cx(microLabel, "text-accent")}>
                      How does our project solve it
                    </p>
                    <ul className="mt-2 space-y-2">
                      {data.approaches.map((approach) => (
                        <li key={approach} className="flex gap-3">
                          <span
                            aria-hidden
                            className="mt-[0.7em] block size-1.5 shrink-0 bg-accent/70"
                          />
                          <GlossaryText text={approach} />
                        </li>
                      ))}
                    </ul>
                  </div>
                ) : null}
              </div>
            ) : isLearning ? (
              <div className="mt-6 max-w-3xl space-y-6 border-l-2 border-accent/50 pl-5 text-body leading-relaxed text-ink-soft ">
                <div>
                  <p className={cx(microLabel, "text-accent")}>The project</p>
                  <div className="mt-2 space-y-3">
                    {summaryParagraphs(data.summary).map((paragraph) => (
                      <p key={paragraph}>
                        <GlossaryText text={paragraph} />
                      </p>
                    ))}
                  </div>
                </div>
                <div>
                  <p className={cx(microLabel, "text-accent")}>
                    Who it is for
                  </p>
                  <p className="mt-2">
                    <GlossaryText text={data.who_affected} />
                  </p>
                </div>
                <div>
                  <p className={cx(microLabel, "text-accent")}>
                    Why it matters
                  </p>
                  <p className="mt-2">
                    <GlossaryText text={data.why_matters} />
                  </p>
                </div>
              </div>
            ) : (
              <div className="mt-6 max-w-3xl space-y-4 border-l-2 border-accent/50 pl-5 text-body leading-relaxed text-ink-soft ">
                {paragraphs.map((paragraph) => (
                  <p key={paragraph}>
                    <GlossaryText text={paragraph} />
                  </p>
                ))}
              </div>
            )}

            <div className="mt-6">
              <ProblemStarButton
                problemId={data.id}
                starCount={data.star_count ?? 0}
                starredByMe={Boolean(data.starred_by_me)}
              />
            </div>

            <div className="mt-6 md:hidden">
              <GlowBorderCard className="rounded-card">
                <div className="rounded-card border border-line bg-sheet p-5 shadow-soft">
                  <SubmitProjectDialog problemId={data.id} />
                  <div className="mt-5 border-t border-line pt-5">
                    <ProjectsInTheWild projects={data.projects} />
                  </div>
                </div>
              </GlowBorderCard>
            </div>
          </div>

          <div className="hidden flex-col gap-4 self-start md:flex">
            <GlossaryHint />
          </div>
        </motion.header>

        <div className="mt-10 grid gap-12 md:grid-cols-[minmax(0,1fr)_320px] lg:gap-16">
          <article>
            {isHackathon || isResume || isLearning ? null : (
              <Section number={nextSectionNumber()} title="Why it matters">
                <p className="max-w-3xl border-l-2 border-line pl-5 text-body leading-relaxed text-ink-soft">
                  <GlossaryText text={data.why_matters} />
                </p>
              </Section>
            )}

            {isLearning && learningConcepts.length > 0 ? (
              <Section
                number={nextSectionNumber()}
                title="What concepts you'll learn"
              >
                <ul className="max-w-3xl space-y-2.5 text-body leading-relaxed text-ink-soft">
                  {learningConcepts.map((concept) => (
                    <li key={concept} className="flex gap-3">
                      <span
                        aria-hidden
                        className="mt-2 block size-1.5 shrink-0 bg-accent"
                      />
                      <GlossaryText text={concept} />
                    </li>
                  ))}
                </ul>
              </Section>
            ) : null}

            {isResume ? null : (
              <Section number={nextSectionNumber()} title="Tech stack">
                <p className="max-w-3xl text-body leading-relaxed text-ink-soft">
                  <GlossaryText
                    text="These tools are a suggestion. Swap the language, database or frontend for whatever you work with best. The project matters more than the exact stack."
                  />
                </p>
                {data.tech_tags.length > 0 ? (
                  <div className="mt-4 flex flex-wrap gap-1.5">
                    {data.tech_tags.map((tag) => (
                      <TechStackTag
                        key={tag}
                        tag={tag}
                        category={techCategory}
                      />
                    ))}
                  </div>
                ) : (
                  <p className="mt-3 text-body">No stack listed.</p>
                )}
              </Section>
            )}

            {resumeKit ? (
              <>
                <Section number={nextSectionNumber()} title="MVP vs standout">
                  <p className="max-w-3xl text-body leading-relaxed text-ink-soft">
                    There are two levels here. The first is a clean, honest MVP.
                    The second is the extra work that makes the project stand out.
                  </p>
                  <div className="mt-5 grid gap-4 md:grid-cols-2">
                    {(resumeKit.scope_levels ?? []).map((scopeLevel) => (
                      <div
                        key={scopeLevel.level}
                        className="rounded-card border border-line bg-sheet p-5 shadow-soft"
                      >
                        <p className={cx(microLabel, "text-accent")}>
                          {scopeLevel.level}
                        </p>
                        <p className="mt-2.5 text-body leading-relaxed text-ink-soft">
                          <GlossaryText text={scopeLevel.text} />
                        </p>
                        {(scopeLevel.checks ?? []).length > 0 ? (
                          <ul className="mt-4 max-w-2xl space-y-2">
                            {(scopeLevel.checks ?? []).map((check) => (
                              <li
                                key={check}
                                className="flex gap-3 text-body leading-relaxed text-ink-soft"
                              >
                                <span
                                  aria-hidden
                                  className="mt-2 block size-1.5 shrink-0 bg-accent"
                                />
                                <GlossaryText text={check} />
                              </li>
                            ))}
                          </ul>
                        ) : null}
                      </div>
                    ))}
                  </div>
                </Section>

                <Section number={nextSectionNumber()} title="Tech stack">
                  <p className="max-w-3xl text-body leading-relaxed text-ink-soft">
                    <GlossaryText text="These tools are a suggestion. Swap the language, database or frontend for whatever you work with best. The project matters more than the exact stack." />
                  </p>
                  {data.tech_tags.length > 0 ? (
                    <div className="mt-4 flex flex-wrap gap-1.5">
                      {data.tech_tags.map((tag) => (
                        <TechStackTag
                          key={tag}
                          tag={tag}
                          category={techCategory}
                        />
                      ))}
                    </div>
                  ) : (
                    <p className="mt-3 text-body">No stack listed.</p>
                  )}
                </Section>

                <ResumeBulletsSection
                  number={nextSectionNumber()}
                  bullets={resumeKit.resume_bullets ?? []}
                />
              </>
            ) : null}

            <BuildGuideSection number={nextSectionNumber()} guide={guide} />
          </article>

          <aside className="flex flex-col gap-9 md:sticky md:top-24 md:self-start">
            <div className="hidden md:block">
              <GlowBorderCard className="rounded-card">
                <SubmitProjectPanel problemId={data.id} />
              </GlowBorderCard>
            </div>

            <div className="hidden md:block">
              <ProjectsInTheWild projects={data.projects} />
            </div>
          </aside>
        </div>
      </div>
    </main>
  );
}
