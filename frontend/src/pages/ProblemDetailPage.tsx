import { useLayoutEffect, useRef, type ReactNode } from "react";
import { useParams } from "react-router-dom";
import { motion } from "motion/react";
import { ArrowUpRight, Star } from "lucide-react";
import { cx } from "@/lib/cx";
import { EASE_SNAP, slideUpReveal } from "@/design/motion";
import { Button, buttonClasses, Tag } from "@/design/primitives";
import { LoadErrorPanel, PageSkeleton } from "@/pages/detailStates";
import { NotFoundPage } from "@/pages/NotFoundPage";
import { ProjectProgressBadge } from "@/components/problems/ProjectProgressBadge";
import { SubmitProjectDialog } from "@/components/problems/SubmitProjectDialog";
import { SubmitProjectPanel } from "@/components/problems/SubmitProjectPanel";
import {
  EmptyState,
  GlowBorderCard,
  LineHoverLink,
  StaggerText,
} from "@/components/vengeance";
import { GithubMark } from "@/components/icons/GithubMark";
import { GlossaryHint } from "@/components/glossary/GlossaryHint";
import { GlossaryText } from "@/components/glossary/GlossaryText";
import { useProblem } from "@/hooks/useProblem";
import { useStarToggle } from "@/hooks/useStarToggle";
import { fieldLabel } from "@/lib/fields";
import { goalLabel } from "@/lib/goals";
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

  const label = (
    <>
      <Star
        aria-hidden
        size={11}
        strokeWidth={2.6}
        className={cx(starredByMe && "fill-accent text-accent")}
      />
      {count > 0 ? count : "star"}
    </>
  );

  if (!loggedIn) {
    return (
      <a
        href={loginUrl()}
        title="Log in to star this project"
        aria-label="Log in to star this project"
        className={miniStarButton}
      >
        {label}
      </a>
    );
  }

  return (
    <button
      type="button"
      onClick={toggle}
      disabled={pending}
      aria-pressed={starredByMe}
      aria-label={starredByMe ? "Un-star this project" : "Star this project"}
      title={starredByMe ? "Click to remove your star" : "Click to star this project"}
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

  const label = (
    <>
      <Star
        aria-hidden
        size={13}
        strokeWidth={2.6}
        className={cx(starredByMe && "fill-accent text-accent")}
      />
      {starCount > 0 ? starCount : "star"}
    </>
  );

  if (!loggedIn) {
    return (
      <a
        href={loginUrl()}
        title="Log in to star this problem"
        aria-label="Log in to star this problem"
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
      onClick={toggle}
      disabled={pending}
      aria-pressed={starredByMe}
      aria-label={starredByMe ? "Un-star this problem" : "Star this problem"}
      title={starredByMe ? "Click to remove your star" : "Click to star this problem"}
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

function SpecRow({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex items-baseline justify-between gap-4 border-t border-line py-2.5 first:border-t-0">
      <dt className={microLabel}>{label}</dt>
      <dd className="text-right font-mono text-label font-bold uppercase tracking-widest">
        {children}
      </dd>
    </div>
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
  const paragraphs = descriptionParagraphs(
    data.summary,
    data.who_affected,
    data.why_matters,
  );
  const learningConcepts = data.learning_concepts ?? [];
  const guide = data.build_guide?.length
    ? data.build_guide
    : guideFromApproaches(data.approaches);
  const pitchGuide = isHackathon ? data.pitch_guide : undefined;
  const resumeKit = isResume ? data.resume_kit : undefined;
  const track = goalLabel(data.goal);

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
            <p className="flex flex-wrap items-center gap-2 font-mono text-label font-bold uppercase tracking-[0.2em] text-accent">
              <span aria-hidden className="block size-1.5 rounded-full bg-accent" />
              Problem brief / {data.source_id ?? `NO. ${data.id}`}
            </p>
            <StaggerText
              as="h1"
              text={data.title}
              className="mt-4 text-balance font-display text-display leading-[1.05] tracking-[-0.03em]"
            />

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

          <div className="flex flex-col gap-4 self-start">
            <dl className="rounded-card border border-line bg-sheet px-5 py-4 shadow-soft">
              <div className="flex items-center justify-between border-b border-line pb-2.5">
                <dt className={microLabel}>File no.</dt>
                <dd className="font-mono text-body font-bold tracking-[0.08em]">
                  M-{String(data.id).padStart(3, "0")}
                </dd>
              </div>
              <SpecRow label="Field">{fieldLabel(data.field)}</SpecRow>
              {isLearning ? (
                <SpecRow label="Difficulty">{data.difficulty}</SpecRow>
              ) : null}
              {track ? <SpecRow label="Track">{track}</SpecRow> : null}
            </dl>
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
                      <Tag key={tag}>
                        <GlossaryText text={tag} />
                      </Tag>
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
                        <Tag key={tag}>
                          <GlossaryText text={tag} />
                        </Tag>
                      ))}
                    </div>
                  ) : (
                    <p className="mt-3 text-body">No stack listed.</p>
                  )}
                </Section>

                <Section number={nextSectionNumber()} title="Roles it helps with">
                  <dl className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                    {(resumeKit.target_roles ?? []).map((targetRole) => (
                      <div
                        key={targetRole.role}
                        className="rounded-panel border border-line bg-sheet p-4"
                      >
                        <dt className="font-display text-[1.0625rem] leading-snug text-ink">
                          {targetRole.role}
                        </dt>
                        <dd className="mt-2 text-body leading-relaxed text-ink-soft">
                          <GlossaryText text={targetRole.how_it_helps} />
                        </dd>
                      </div>
                    ))}
                  </dl>
                </Section>

                <Section
                  number={nextSectionNumber()}
                  title="Resume bullet template"
                >
                  <p className="max-w-3xl text-body leading-relaxed text-ink-soft">
                    Replace the braces with numbers from your own build. Do not
                    make them up. The example shows what a finished bullet looks
                    like.
                  </p>
                  <ul className="mt-4 max-w-3xl space-y-4">
                    {(resumeKit.resume_bullets ?? []).map((resumeBullet) => (
                      <li
                        key={resumeBullet.bullet}
                        className="rounded-panel border border-line bg-sheet p-4"
                      >
                        <p className="font-mono text-body leading-relaxed text-ink">
                          <GlossaryText text={resumeBullet.bullet} />
                        </p>
                        {resumeBullet.example ? (
                          <p className="mt-2.5 text-body leading-relaxed text-ink-soft">
                            <span
                              className={cx(microLabel, "mr-2 text-muted")}
                            >
                              Example
                            </span>
                            <GlossaryText text={resumeBullet.example} />
                          </p>
                        ) : null}
                      </li>
                    ))}
                  </ul>
                </Section>

                <Section
                  number={nextSectionNumber()}
                  title="Interview talking points"
                >
                  <ul className="max-w-3xl space-y-4">
                    {(resumeKit.interview_points ?? []).map((interviewPoint) => (
                      <li
                        key={interviewPoint.question}
                        className="border-t border-line pt-4 first:border-t-0 first:pt-0"
                      >
                        <p className="text-body font-bold leading-snug text-ink">
                          <GlossaryText text={interviewPoint.question} />
                        </p>
                        <p className="mt-1.5 text-body leading-relaxed text-ink-soft">
                          <GlossaryText text={interviewPoint.answer} />
                        </p>
                      </li>
                    ))}
                  </ul>
                </Section>
              </>
            ) : null}

            {pitchGuide ? (
              <Section number={nextSectionNumber()} title="Pitch guide">
                {pitchGuide.one_liner ? (
                  <p className="max-w-3xl border-l-2 border-accent/60 pl-5 text-body font-bold leading-relaxed ">
                    <GlossaryText text={pitchGuide.one_liner} />
                  </p>
                ) : null}
                {(pitchGuide.beats ?? []).length > 0 ? (
                  <ol className="mt-5 flex list-none flex-col gap-4">
                    {(pitchGuide.beats ?? []).map((beat, index) => (
                      <li
                        key={`${beat.heading}-${index}`}
                        className="rounded-panel border border-line bg-sheet p-5"
                      >
                        <p className="flex items-baseline gap-3">
                          <span className="font-mono text-label font-bold tracking-[0.16em] text-accent">
                            {String(index + 1).padStart(2, "0")}
                          </span>
                          <span className="font-display text-[1.0625rem] tracking-[-0.01em] text-ink">
                            <GlossaryText text={beat.heading} />
                          </span>
                        </p>
                        <p className="mt-2.5 max-w-2xl text-body leading-relaxed text-ink-soft">
                          <GlossaryText text={beat.text} />
                        </p>
                      </li>
                    ))}
                  </ol>
                ) : null}
                {(pitchGuide.judge_questions ?? []).length > 0 ? (
                  <div className="mt-6">
                    <p className={panelHeading}>Questions the judges may ask</p>
                    <ul className="mt-4 max-w-3xl space-y-4">
                      {(pitchGuide.judge_questions ?? []).map(
                        (judgeQuestion) => (
                          <li
                            key={judgeQuestion.question}
                            className="border-t border-line pt-4 first:border-t-0 first:pt-0"
                          >
                            <p className="text-body font-bold leading-snug text-ink">
                              <GlossaryText text={judgeQuestion.question} />
                            </p>
                            <p className="mt-1.5 text-body leading-relaxed text-ink-soft">
                              <GlossaryText text={judgeQuestion.answer} />
                            </p>
                          </li>
                        ),
                      )}
                    </ul>
                  </div>
                ) : null}
              </Section>
            ) : null}

            <Section number={nextSectionNumber()} title="Build guide">
              <p className="max-w-3xl text-body leading-relaxed text-ink-soft">
                <GlossaryText
                  text="Work through the phases in order. Each one should leave you with something that works. Use any language, framework or database, and swap tools whenever you want."
                />
              </p>
              {guide.length > 0 ? (
                <ol className="mt-5 flex list-none flex-col gap-6">
                  {guide.map((phase, index) => (
                    <li
                      key={`${phase.title}-${index}`}                              className="rounded-panel border border-line bg-sheet p-5"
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
                  This brief does not have a step-by-step guide yet. Start with
                  the smallest version where one core flow works from start to
                  finish. Then improve the part that bothers you most.
                </p>
              )}
            </Section>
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
