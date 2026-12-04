import { Link } from 'react-router-dom';
import { GithubMark } from '@/components/icons/GithubMark';
import { buttonClasses } from '@/design/primitives';
import { LineHoverLink } from '@/components/vengeance';
import { ProsePage, ProseSection } from './staticParts';

const REPO_URL = 'https://github.com/PIYUSH-NEXTGEN/Manabi';
const NEW_ISSUE_URL = `${REPO_URL}/issues/new`;

export function ContributePage() {
  return (
    <ProsePage
      kicker="Contribute"
      title="Contribute to MANABI"
      intro="MANABI grows with its community. You can suggest project ideas, build projects, contribute to existing ones, or help improve the platform."
    >
      <ProseSection id="ideas" title="Suggest a project idea">
        <p>Know a problem worth solving? Share it with us.</p>
        <p>
          Good sources include hackathon problem statements, open challenges,
          public programs, or problems you&apos;ve come across yourself.
        </p>
        <p>
          Include the source, who it affects, why it matters, and an estimate of
          the work involved. Submit it through the{' '}
          <LineHoverLink to="/contact" className="text-ink transition-colors">
            Contact page
          </LineHoverLink>{' '}
          or open an issue on{' '}
          <LineHoverLink
            href={NEW_ISSUE_URL}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 text-ink transition-colors"
          >
            <GithubMark size={13} />
            GitHub
          </LineHoverLink>
          .
        </p>
      </ProseSection>

      <ProseSection id="build" title="Build a project">
        <p>
          Pick a brief, build it in your own public GitHub repository, and submit
          it to MANABI.
        </p>
        <ol className="list-decimal space-y-2 pl-5">
          <li>
            <span className="text-ink">Claim a brief.</span> Sign in with GitHub
            and choose a problem.
          </li>
          <li>
            <span className="text-ink">Build in public.</span> Commit your
            progress. Your project should have a README, at least five commits,
            and a working demo.
          </li>
          <li>
            <span className="text-ink">Submit your repo.</span> Share the
            repository URL and a short description of what you built.
          </li>
        </ol>
        <p>
          MANABI reviews ownership, relevance, and activity before publishing
          your project.
        </p>
        <p>
          Once approved, your project appears on its brief page for others to
          explore.
        </p>
      </ProseSection>

      <ProseSection id="improve" title="Improve MANABI">
        <p>MANABI is open source under the MIT license.</p>
        <p>
          Bug fixes, better documentation, tests, and small improvements are
          always welcome.
        </p>
        <p>
          Check the{' '}
          <LineHoverLink
            href={REPO_URL}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 text-ink transition-colors"
          >
            <GithubMark size={13} />
            repository
          </LineHoverLink>{' '}
          for setup instructions for the FastAPI backend and Vite frontend,
          along with the contributing guide and code of conduct.
        </p>
        <p>
          Not sure where to start?{' '}
          <LineHoverLink
            href={NEW_ISSUE_URL}
            target="_blank"
            rel="noreferrer"
            className="text-ink transition-colors"
          >
            Open an issue
          </LineHoverLink>{' '}
          first.
        </p>
      </ProseSection>

      <div className="flex flex-wrap gap-3 border-t border-line pt-8">
        <Link to="/problems" className={buttonClasses('primary')}>
          Find a problem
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
