import { Link } from 'react-router-dom';
import { GithubMark } from '@/components/icons/GithubMark';
import { buttonClasses } from '@/design/primitives';
import { LineHoverLink } from '@/components/vengeance';
import { ProsePage, ProseSection } from './staticParts';

const REPO_URL = 'https://github.com/PIYUSH-NEXTGEN/Manabi';

const linkClass = 'text-ink transition-colors';

export function AboutPage() {
  return (
    <ProsePage
      kicker="About"
      title="About MANABI"
      intro="MANABI is a free catalog of project ideas for students and developers. Each idea comes with a clear problem, scope, and suggested approach, whether you're building for learning, a hackathon, or your resume."
    >
      <ProseSection id="why" title="Why MANABI exists">
        <p>
          Finding a good project idea shouldn&apos;t take hours. Searching
          Google or asking AI often leads to the same basic projects, vague
          ideas, and no clear direction.
        </p>
        <p>
          MANABI brings useful project ideas into one place. Each brief explains
          the problem, who it affects, why it matters, and what it takes to
          build.
        </p>
      </ProseSection>

      <ProseSection id="curation" title="Where ideas come from">
        <p>The MANABI team curates every brief.</p>
        <p>
          There is no automated scraping or endless feed. Every idea is reviewed
          before it reaches the catalog.
        </p>
      </ProseSection>

      <ProseSection id="catalog" title="What the catalog covers">
        <p>The catalog currently covers:</p>
        <ul className="list-disc space-y-1.5 pl-5">
          <li>Web Development</li>
          <li>AI/ML</li>
        </ul>
        <p>
          App Development, Cybersecurity, Cloud &amp; DevOps, and Blockchain are
          coming soon.
        </p>
        <p>Each brief is tagged for one of three goals:</p>
        <ul className="list-disc space-y-2 pl-5">
          <li>
            <span className="font-semibold text-ink">Resume:</span> Projects that
            give you something concrete to discuss in interviews.
          </li>
          <li>
            <span className="font-semibold text-ink">Hackathon:</span> Ideas
            suited to short build timelines, sometimes with a pitch guide.
          </li>
          <li>
            <span className="font-semibold text-ink">Learning:</span> Projects
            sorted by beginner, intermediate, and advanced difficulty.
          </li>
        </ul>
      </ProseSection>

      <ProseSection id="brief" title="What's inside a brief">
        <p>
          Every brief gives you a starting point without hours of extra
          research.
        </p>
        <p>It can include:</p>
        <ul className="list-disc space-y-1.5 pl-5">
          <li>Problem summary and who it affects</li>
          <li>Difficulty and suggested tech stack</li>
          <li>Possible approaches and useful datasets</li>
          <li>Original problem statement and source</li>
          <li>A step-by-step build guide</li>
        </ul>
        <p>
          Some briefs also include learning outcomes, hackathon pitch guides,
          resume bullet templates, target roles, and interview questions.
        </p>
      </ProseSection>

      <ProseSection id="how" title="How it works">
        <ol className="list-decimal space-y-2 pl-5">
          <li>
            <span className="text-ink">Find a project.</span> Filter by field,
            difficulty, tech stack, or goal.
          </li>
          <li>
            <span className="text-ink">Claim a brief.</span> Sign in with GitHub
            when you&apos;re ready to build.
          </li>
          <li>
            <span className="text-ink">Build in public.</span> Work in a public
            repository you own. MANABI tracks your README, commits, and issues.
          </li>
          <li>
            <span className="text-ink">Submit your repo.</span> Share the
            repository URL and describe what you&apos;ve built.
          </li>
          <li>
            <span className="text-ink">Show your work.</span> Verified projects
            appear on the original brief page.
          </li>
        </ol>
      </ProseSection>

      <ProseSection id="verification" title="How verification works">
        <p>
          MANABI checks whether you have permission to work on the repository
          and whether the project meets the submission requirements.
        </p>
        <p>The repository must be:</p>
        <ul className="list-disc space-y-1.5 pl-5">
          <li>Public and not a fork or archived repository</li>
          <li>
            Owned by you, accessible through organisation permissions, or have
            at least three commits under your account
          </li>
          <li>Equipped with a README and at least five commits</li>
        </ul>
        <p>
          An automated check compares your submission with the brief and
          repository details.
        </p>
        <p>
          Unclear submissions go to manual review. Reports from three users can
          also send a published project back for review.
        </p>
        <p>
          Verification is a basic check, not an endorsement of the project&apos;s
          quality.
        </p>
      </ProseSection>

      <ProseSection id="chat" title="Ask MANABI">
        <p>
          Not sure what to build? Ask MANABI helps you find a suitable brief.
        </p>
        <p>
          Tell it what you know and how much time you have. It suggests projects
          from the existing catalog rather than making up new ones.
        </p>
        <p>
          You need a GitHub login to use it. The limit is 20 messages per account
          every 24 hours, and chat messages are not saved.
        </p>
      </ProseSection>

      <ProseSection id="scope" title="What MANABI doesn't do">
        <p>
          MANABI doesn&apos;t host your code, run your projects, or guarantee
          jobs.
        </p>
        <p>
          It helps you find a problem, build a project, and show your work in one
          place. A verified badge only means the submission passed MANABI&apos;s
          checks.
        </p>
      </ProseSection>

      <ProseSection id="free" title="Free and open source">
        <p>
          MANABI is free to use. There are no paid plans, premium briefs, or
          locked features.
        </p>
        <p>
          The platform is open source under the MIT license. You can explore the
          code, report bugs, suggest improvements, or contribute through the{' '}
          <LineHoverLink
            href={REPO_URL}
            target="_blank"
            rel="noreferrer"
            className={`inline-flex items-center gap-1.5 ${linkClass}`}
          >
            <GithubMark size={13} />
            GitHub repository
          </LineHoverLink>
          .
        </p>
        <p>
          See the{' '}
          <LineHoverLink to="/contribute" className={linkClass}>
            Contribute page
          </LineHoverLink>{' '}
          to get involved.
        </p>
      </ProseSection>

      <ProseSection id="account" title="Account and data">
        <p>
          You can browse the catalog without an account. A GitHub login is
          required to claim briefs, submit projects, use the dashboard, ask
          MANABI, and star projects.
        </p>
        <p>
          Your GitHub token stays on the server and is never sent to your
          browser. Chat messages are not stored.
        </p>
        <p>
          For details, see the{' '}
          <LineHoverLink to="/privacy" className={linkClass}>
            Privacy page
          </LineHoverLink>
          .
        </p>
      </ProseSection>

      <div className="flex flex-wrap gap-3 border-t border-line pt-8">
        <Link to="/problems" className={buttonClasses('primary')}>
          Browse problems
        </Link>
        <a
          href={REPO_URL}
          target="_blank"
          rel="noreferrer"
          className={`inline-flex items-center gap-2 ${buttonClasses('secondary')}`}
        >
          <GithubMark size={14} />
          GitHub repository
        </a>
        <Link to="/faq" className={buttonClasses('secondary')}>
          Read the FAQ
        </Link>
      </div>
    </ProsePage>
  );
}
