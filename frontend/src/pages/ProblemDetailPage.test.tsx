import { Routes, Route } from 'react-router-dom';
import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { describe, expect, it } from 'vitest';
import { server } from '@/api/mocks/server';
import { ToastProvider } from '@/design/primitives';
import { ProblemDetailPage } from './ProblemDetailPage';
import { renderWithProviders } from '@/test/renderWithProviders';

function renderDetail(route: string) {
  return renderWithProviders(
    <ToastProvider>
      <Routes>
        <Route path="/problems/:id" element={<ProblemDetailPage />} />
      </Routes>
    </ToastProvider>,
    { route },
  );
}

function textContent(text: string | RegExp) {
  return (_content: string, element: Element | null) => {
    if (!element) return false;
    const value = element.textContent ?? '';
    const matches = typeof text === 'string' ? value === text : text.test(value);
    if (!matches) return false;
    return !Array.from(element.children).some((child) => {
      const childValue = child.textContent ?? '';
      return typeof text === 'string'
        ? childValue === text
        : text.test(childValue);
    });
  };
}

describe('ProblemDetailPage', () => {
  const TECH_SECTION_TITLES = new Set([
    'Why it matters',
    "What concepts you'll learn",
    'Tech stack',
  ]);

  it('renders the problem title, fuller description and why it matters in one card', async () => {
    renderDetail('/problems/1');

    expect(
      await screen.findByRole('heading', {
        name: 'Crop disease triage for small farms',
        level: 1,
      }),
    ).toBeInTheDocument();
    expect(
      screen.getByText(/Farmers photograph leaf blight;/),
    ).toBeInTheDocument();
    expect(
      screen.getByText(/This project is for smallholder farmers/),
    ).toBeInTheDocument();
    expect(
      screen.getByText('Late detection destroys a season of income.'),
    ).toBeInTheDocument();
  });

  it('shows the tech stack as options, not a single rule', async () => {
    renderDetail('/problems/1');

    await screen.findByRole('heading', { level: 1 });

    expect(screen.getByText('python')).toBeInTheDocument();
    expect(
      screen.getByText(
        /These tools are a suggestion/i,
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByText(textContent(/Swap the language, database or frontend/i)),
    ).toBeInTheDocument();
  });

  it('gives every tech stack tag a hover description', async () => {
    const user = userEvent.setup();
    renderDetail('/problems/1');

    await screen.findByRole('heading', { level: 1 });

    await user.hover(screen.getByRole('button', { name: 'python' }));

    const tooltip = await screen.findByRole('tooltip');
    expect(tooltip).toHaveTextContent('python');
    expect(tooltip).toHaveTextContent(/general-purpose programming language/i);
  });

  it('derives build-guide phases from approaches when there is no curated guide', async () => {
    const user = userEvent.setup();
    renderDetail('/problems/1');

    await screen.findByRole('heading', { level: 1 });
    expect(
      await screen.findByRole('heading', { name: 'Build guide' }),
    ).toBeInTheDocument();
    await user.click(
      screen.getByRole('button', {
        name: 'See the build guide for this project',
      }),
    );
    expect(
      await screen.findByText(
        textContent('Fine-tune a small CNN on public leaf datasets'),
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        textContent('Build an offline-first mobile capture flow'),
      ),
    ).toBeInTheDocument();
  });

  it('renders the curated build guide with numbered phase steps', async () => {
    server.use(
      http.get('*/api/problems/:id', () =>
        HttpResponse.json({
          id: 1,
          title: 'Crop disease triage for small farms',
          summary: 'Farmers photograph leaf blight.',
          who_affected: 'Smallholder farmers',
          why_matters: 'Late detection destroys a season of income.',
          field: 'aiml',
          domain: 'agriculture',
          difficulty: 'beginner',
          est_hours: 20,
          tech_tags: ['python'],
          datasets: [],
          approaches: [],
          source_name: 'SIH 2026',
          source_id: 'SIH26017',
          source_url: null,
          source_note: null,
          project_count: 0,
          completed_count: 0,
          ai_fields: [],
          build_guide: [
            {
              title: 'Model the data',
              summary: 'Decide what a report and a case look like.',
              steps: ['List the fields a report needs', 'Design the log as append-only'],
            },
            {
              title: 'Build the scheduler',
              summary: '',
              steps: [],
            },
          ],
          projects: [],
        }),
      ),
    );

    const user = userEvent.setup();
    renderDetail('/problems/1');
    await screen.findByRole('heading', { level: 1 });
    expect(
      await screen.findByRole('heading', { name: 'Build guide' }),
    ).toBeInTheDocument();

    // The guide waits behind a button instead of showing on load.
    expect(screen.queryByText('Model the data')).not.toBeInTheDocument();
    await user.click(
      screen.getByRole('button', {
        name: 'See the build guide for this project',
      }),
    );

    expect(
      screen.getByText(textContent('Model the data')),
    ).toBeInTheDocument();
    expect(
      screen.getByText('Decide what a report and a case look like.'),
    ).toBeInTheDocument();
    expect(
      screen.getByText('Design the log as append-only'),
    ).toBeInTheDocument();
    expect(screen.getByText('Build the scheduler')).toBeInTheDocument();
    expect(
      screen.queryByText(/This brief does not have a step-by-step guide yet/i),
    ).not.toBeInTheDocument();
  });

  it('shows the no-guide fallback when there is neither a curated guide nor approaches', async () => {
    server.use(
      http.get('*/api/problems/:id', () =>
        HttpResponse.json({
          id: 1,
          title: 'Crop disease triage for small farms',
          summary: 'Farmers photograph leaf blight.',
          who_affected: 'Smallholder farmers',
          why_matters: 'Late detection destroys a season of income.',
          field: 'aiml',
          domain: 'agriculture',
          difficulty: 'beginner',
          est_hours: 20,
          tech_tags: ['python'],
          datasets: [],
          approaches: [],
          source_name: 'SIH 2026',
          source_id: 'SIH26017',
          source_url: null,
          source_note: null,
          project_count: 0,
          completed_count: 0,
          ai_fields: [],
          projects: [],
        }),
      ),
    );

    const user = userEvent.setup();
    renderDetail('/problems/1');
    await screen.findByRole('heading', { level: 1 });

    await user.click(
      screen.getByRole('button', {
        name: 'See the build guide for this project',
      }),
    );
    expect(
      await screen.findByText(/This brief does not have a step-by-step guide yet/i),
    ).toBeInTheDocument();
  });

  it('lists submitted projects with progress badges', async () => {
    renderDetail('/problems/1');

    expect(
      (
        await screen.findAllByRole('heading', {
          name: 'Projects in the wild',
        })
      ).length,
    ).toBeGreaterThan(0);
    expect((await screen.findAllByText(/active/i)).length).toBeGreaterThan(0);
  });

  it('shows the login CTA when logged out', async () => {
    renderDetail('/problems/1');

    const login = await screen.findByRole('link', {
      name: 'Log in with GitHub',
    });
    expect(login).toHaveAttribute('href', '/api/auth/github/login');
  });

  it('opens the submit panel from the description action', async () => {
    server.use(
      http.get('*/api/auth/me', () =>
        HttpResponse.json({
          id: 9,
          username: 'tester',
          name: 'Testa User',
          avatar_url: null,
        }),
      ),
    );

    const user = userEvent.setup();
    renderDetail('/problems/1');
    await screen.findByRole('heading', { level: 1 });

    await user.click(screen.getByRole('button', { name: 'Submit a project' }));

    const dialog = await screen.findByRole('dialog');
    expect(
      within(dialog).getByRole('heading', { name: 'Submit a project' }),
    ).toBeVisible();
    expect(within(dialog).getByLabelText('GitHub repo URL')).toBeInTheDocument();
  });

  it('renders a multi-paragraph description from the summary', async () => {
    server.use(
      http.get('*/api/problems/:id', () =>
        HttpResponse.json({
          id: 1,
          title: 'Crop disease triage for small farms',
          summary:
            'Farmers photograph leaf blight; a triage flow routes cases.\n\n' +
            'Wire the capture flow to the officer queue so nothing is retryped.',
          who_affected: 'Smallholder farmers',
          why_matters: 'Late detection destroys a season of income.',
          field: 'aiml',
          domain: 'agriculture',
          difficulty: 'beginner',
          est_hours: 20,
          tech_tags: ['python'],
          datasets: [],
          approaches: [],
          source_name: 'SIH 2026',
          source_id: 'SIH26017',
          source_url: null,
          source_note: null,
          project_count: 0,
          completed_count: 0,
          ai_fields: [],
          projects: [],
        }),
      ),
    );

    renderDetail('/problems/1');
    await screen.findByRole('heading', { level: 1 });

    expect(
      await screen.findByText(
        /Farmers photograph leaf blight; a triage flow routes cases\./,
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        textContent(
          /Wire the capture flow to the officer queue so nothing is retryped\./,
        ),
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByText(/This project is for smallholder farmers\./),
    ).toBeInTheDocument();
  });

  it('underlines a glossary word only once across the page', async () => {
    server.use(
      http.get('*/api/problems/:id', () =>
        HttpResponse.json({
          id: 1,
          title: 'Crop disease triage for small farms',
          summary: 'The API returns crop cases.',
          who_affected: 'Smallholder farmers',
          why_matters: 'This API helps officers act sooner.',
          field: 'aiml',
          domain: 'agriculture',
          difficulty: 'beginner',
          est_hours: 20,
          tech_tags: ['python'],
          datasets: [],
          approaches: [],
          source_name: 'SIH 2026',
          source_id: 'SIH26017',
          source_url: null,
          source_note: null,
          project_count: 0,
          completed_count: 0,
          ai_fields: [],
          projects: [],
        }),
      ),
    );

    renderDetail('/problems/1');
    await screen.findByRole('heading', { level: 1 });

    const terms = screen.getAllByRole('button', { name: 'API' });
    expect(terms.length).toBeGreaterThan(1);
    expect(terms[0].style.textDecorationLine).toBe('');
    for (const term of terms.slice(1)) {
      expect(term.style.textDecorationLine).toBe('none');
    }
  });

  it('does not render a building count line under the description', async () => {
    renderDetail('/problems/1');
    await screen.findByRole('heading', { level: 1 });

    expect(screen.queryByText(/0 building/i)).not.toBeInTheDocument();
  });

  it('replaces the description with problem-statement blocks for a hackathon brief', async () => {
    server.use(
      http.get('*/api/problems/:id', () =>
        HttpResponse.json({
          id: 42,
          title: 'Ambulance ETA board for a district control room',
          summary:
            'District control rooms see stale ambulance locations.\n\nThey need honest ETA bands even when a vehicle goes quiet.',
          who_affected: 'District emergency controllers',
          why_matters: 'Minutes decide outcomes in emergencies.',
          field: 'aiml',
          domain: 'disaster-management',
          difficulty: 'intermediate',
          est_hours: 35,
          tech_tags: ['python', 'leaflet', 'gtfs'],
          datasets: [],
          approaches: ['Blend last-known GPS with road speeds', 'Show ETA as a band'],
          source_name: 'OpenGov Data Challenge',
          source_id: null,
          source_url: null,
          source_note: null,
          project_count: 0,
          completed_count: 0,
          ai_fields: [],
          goal: 'hackathon',
          team_plan: null,
          pitch_guide: null,
          projects: [],
        }),
      ),
    );

    renderDetail('/problems/42');
    await screen.findByRole('heading', { level: 1 });

    expect(screen.queryByText('File no.')).not.toBeInTheDocument();
    expect(screen.queryByText('Track')).not.toBeInTheDocument();
    expect(await screen.findByText('The problem')).toBeInTheDocument();
    expect(screen.getByText('Who has this problem')).toBeInTheDocument();
    expect(
      screen.getByText('How does our project solve it'),
    ).toBeInTheDocument();
    expect(
      screen.getByText('District control rooms see stale ambulance locations.'),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        'They need honest ETA bands even when a vehicle goes quiet.',
      ),
    ).toBeInTheDocument();
    expect(
      screen.getAllByText(
        textContent('Blend last-known GPS with road speeds'),
      ).length,
    ).toBeGreaterThanOrEqual(1);
    expect(screen.queryByText(/This project is for/)).not.toBeInTheDocument();
    expect(
      screen.queryByRole('heading', { name: 'Why it matters' }),
    ).not.toBeInTheDocument();
    // Team plan is gone and the pitch guide stays hidden without curated data.
    expect(
      screen.queryByRole('heading', { name: 'Team plan' }),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByRole('heading', { name: 'Pitch guide' }),
    ).not.toBeInTheDocument();
    // Build guide is still there and comes after the tech stack.
    expect(
      screen.getByRole('heading', { name: 'Build guide' }),
    ).toBeInTheDocument();
  });

  it('hides the pitch guide and team plan for a hackathon brief', async () => {
    server.use(
      http.get('*/api/problems/:id', () =>
        HttpResponse.json({
          id: 42,
          title: 'Ambulance ETA board for a district control room',
          summary:
            'District control rooms see stale ambulance locations and need honest ETA bands.',
          who_affected: 'District emergency controllers',
          why_matters: 'Minutes decide outcomes in emergencies.',
          field: 'aiml',
          domain: 'disaster-management',
          difficulty: 'intermediate',
          est_hours: 35,
          tech_tags: ['python', 'leaflet', 'gtfs'],
          datasets: [],
          approaches: ['Blend last-known GPS with road speeds'],
          source_name: 'OpenGov Data Challenge',
          source_id: null,
          source_url: null,
          source_note: null,
          project_count: 0,
          completed_count: 0,
          ai_fields: [],
          goal: 'hackathon',
          team_plan: {
            note: '3 people, 24 hours.',
            roles: [
              { role: 'API', covers: 'ETA + unit statuses.' },
              { role: 'Dispatch board', covers: 'Map and ETA bands.' },
            ],
            milestones: ['Hour 8: demo path works.'],
          },
          pitch_guide: {
            one_liner: 'Stale ETAs become honest arrival bands.',
            beats: [
              {
                heading: 'Hook',
                text: 'What if the ETA board admitted when it was unsure?',
              },
              { heading: 'Demo', text: 'Track, estimate, hand off, live.' },
            ],
            judge_questions: [
              {
                question: 'Why would a control room adopt this?',
                answer: 'It replaces a whiteboard at zero cost to try.',
              },
            ],
          },
          projects: [],
        }),
      ),
    );

    renderDetail('/problems/42');
    await screen.findByRole('heading', { level: 1 });

    expect(
      screen.queryByRole('heading', { name: 'Team plan' }),
    ).not.toBeInTheDocument();
    expect(screen.queryByText('3 people, 24 hours.')).not.toBeInTheDocument();
    expect(screen.queryByText('ETA + unit statuses.')).not.toBeInTheDocument();
    expect(
      screen.queryByText('Hour 8: demo path works.'),
    ).not.toBeInTheDocument();

    expect(
      screen.queryByRole('heading', { name: 'Pitch guide' }),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByText('Stale ETAs become honest arrival bands.'),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByText(
        'What if the ETA board admitted when it was unsure?',
      ),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByText('Questions the judges may ask'),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByText('Why would a control room adopt this?'),
    ).not.toBeInTheDocument();

    // Build guide renders last among the numbered article sections.
    const headings = screen.getAllByRole('heading', { level: 2 });
    const numberedTitles = headings
      .map((heading) => heading.textContent ?? '')
      .filter((title) => TECH_SECTION_TITLES.has(title) || title === 'Build guide');
    expect(numberedTitles[numberedTitles.length - 1]).toBe('Build guide');
  });

  it('renders the resume kit sections for a resume brief in order', async () => {
    const user = userEvent.setup();
    server.use(
      http.get('*/api/problems/:id', () =>
        HttpResponse.json({
          id: 42,
          title: 'Attendance pipeline that fails loudly',
          summary:
            'Biometric attendance CSVs go silent when rows drop mid-way.',
          who_affected: 'School network administrators',
          why_matters: 'Silent data loss hides absent children.',
          field: 'aiml',
          domain: 'developer-tools',
          difficulty: 'advanced',
          est_hours: 90,
          tech_tags: ['python', 'alerting'],
          datasets: [],
          approaches: ['Row-count reconciliation'],
          source_name: 'MANABI Curated',
          source_id: 'manabi-ds-advanced-007',
          source_url: null,
          source_note: null,
          project_count: 0,
          completed_count: 0,
          ai_fields: [],
          goal: 'resume',
          resume_kit: {
            scope_levels: [
              {
                level: 'Good enough (MVP)',
                text: 'One pipeline wired to one alerts feed.',
                checks: ['Freshness check per table', 'Row counts stored per run'],
              },
              {
                level: 'Impressive',
                text: 'Baselines and named downstream impact.',
                checks: ['Distribution checks'],
              },
            ],
            target_roles: [
              { role: 'Data engineer', how_it_helps: 'Monitoring is the day job.' },
              { role: 'DevOps / SRE', how_it_helps: 'Alert fatigue, runbooks.' },
            ],
            resume_bullets: [
              {
                bullet: 'Built a monitor covering {N} feeds.',
                example: 'Built a monitor covering 5 feeds.',
              },
            ],
            interview_points: [
              {
                question: "How do you decide what counts as 'bad data'?",
                answer: 'Freshness, completeness, validity, distribution.',
              },
            ],
            differentiators: ['Write the runbook.'],
          },
          projects: [],
        }),
      ),
    );

    renderDetail('/problems/42');
    await screen.findByRole('heading', { level: 1 });

    // Section headings appear in the fixed resume order...
    const headline = await screen.findByText('Good enough (MVP)');
    expect(headline).toBeInTheDocument();

    expect(
      screen.getByRole('heading', { name: 'MVP vs standout' }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole('heading', { name: 'Resume bullet template' }),
    ).toBeInTheDocument();

    // Bullets wait behind a button, like the build guide.
    expect(
      screen.queryByText('Built a monitor covering 5 feeds.'),
    ).not.toBeInTheDocument();
    await user.click(
      screen.getByRole('button', {
        name: 'See resume bullet points for this project',
      }),
    );

    // ...nothing renders for the removed or non-resume sections...
    expect(
      screen.queryByRole('heading', { name: 'Roles it helps with' }),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByRole('heading', { name: 'Interview talking points' }),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByRole('heading', { name: 'How to stand out' }),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByRole('heading', { name: 'Why it matters' }),
    ).not.toBeInTheDocument();
    expect(
      screen.getByRole('heading', { name: 'Tech stack' }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole('heading', { name: 'Recommended technical scope' }),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByText('Monitoring is the day job.'),
    ).not.toBeInTheDocument();
    expect(screen.getByText('Built a monitor covering 5 feeds.')).toBeInTheDocument();

    // ...and Build guide is the last numbered section.
    const headings = screen.getAllByRole('heading', { level: 2 });
    const numberedTitles = headings
      .map((heading) => heading.textContent ?? '')
      .filter((title) => TECH_SECTION_TITLES.has(title) || title === 'Build guide');
    expect(numberedTitles[numberedTitles.length - 1]).toBe('Build guide');
  });

  it('stars a submitted project straight from the brief page', async () => {
    const user = userEvent.setup();
    let starCalls = 0;
    server.use(
      http.get('*/api/auth/me', () =>
        HttpResponse.json({
          id: 9,
          username: 'just-looking',
          name: 'Just Looking',
          avatar_url: null,
        }),
      ),
      http.get('*/api/problems/:id', () =>
        HttpResponse.json({
          id: 42,
          title: 'Attendance pipeline that fails loudly',
          summary: 'Biometric attendance CSVs go silent when rows drop.',
          who_affected: 'School network administrators',
          why_matters: 'Silent data loss hides absent children.',
          field: 'aiml',
          domain: 'developer-tools',
          difficulty: 'advanced',
          est_hours: 90,
          tech_tags: ['python'],
          datasets: [],
          approaches: ['Row-count reconciliation'],
          source_name: 'MANABI Curated',
          source_id: 'manabi-ds-advanced-007',
          source_url: null,
          source_note: null,
          project_count: 1,
          completed_count: 0,
          ai_fields: [],
          goal: null,
          projects: [
            {
              id: 11,
              problem_id: 42,
              problem_title: 'Attendance pipeline that fails loudly',
              repo_url: 'https://github.com/school-ops/attendance-loud',
              repo_owner: 'school-ops',
              repo_name: 'attendance-loud',
              open_for_contributors: true,
              owner: { username: 'school-ops', avatar_url: null },
              progress: null,
              progress_updated_at: null,
              verification_status: 'verified',
              solution_summary: null,
              completed_at: null,
              demo_url: null,
              reflection: null,
              relevance_reason: null,
              ownership_basis: null,
              review_note: null,
              star_count: 1,
              starred_by_me: false,
            },
          ],
          display_policy: 'summary_plus_excerpt',
          original_text: 'verbatim',
        }),
      ),
      http.post('*/api/projects/11/star', () => {
        starCalls += 1;
        return HttpResponse.json({ ok: true, star_count: 2 }, { status: 201 });
      }),
    );

    renderDetail('/problems/42');
    await screen.findByRole('heading', { level: 1 });

    const [button] = await screen.findAllByRole('button', {
      name: 'Like this project',
    });
    expect(screen.getAllByText('1').length).toBeGreaterThan(0);
    await user.click(button);

    expect(
      await screen.findByRole('status'),
    ).toHaveTextContent('Liked. Thanks for the signal.');
    expect(starCalls).toBe(1);
  });

  it('renders learning blocks, difficulty and concepts without pitch sections', async () => {
    server.use(
      http.get('*/api/problems/:id', () =>
        HttpResponse.json({
          id: 3,
          title: 'Pharmacy stock-out early warning',
          summary:
            'Weekly stock cards hide looming stock-outs.\n\nA small forecast can show which medicines need reordering now.',
          who_affected: 'Primary health centre pharmacists',
          why_matters: 'A stock-out means no treatment that day.',
          field: 'aiml',
          domain: 'healthcare',
          difficulty: 'intermediate',
          est_hours: 30,
          tech_tags: ['python', 'sql'],
          datasets: [],
          approaches: ['Two-week rolling consumption rate'],
          source_name: 'MANABI Curated',
          source_id: 'manabi-curated-002',
          source_url: null,
          source_note: null,
          project_count: 0,
          completed_count: 0,
          ai_fields: [],
          goal: 'learning',
          learning_concepts: [
            'Reading stock cards into a weekly table',
            'Forecasting demand from recent consumption',
          ],
          team_plan: {
            note: 'Should not show on learning briefs.',
            roles: [],
            milestones: [],
          },
          pitch_guide: {
            one_liner: 'Should not show on learning briefs.',
            beats: [],
            judge_questions: [],
          },
          build_guide: [
            { title: 'Model the data', summary: 'Three shapes.', steps: ['Card', 'Deck'] },
          ],
          projects: [],
        }),
      ),
    );

    const user = userEvent.setup();
    renderDetail('/problems/3');
    await screen.findByRole('heading', { level: 1 });

    expect(screen.queryByText('File no.')).not.toBeInTheDocument();
    expect(screen.queryByText('Track')).not.toBeInTheDocument();
    expect(screen.getByText('The project')).toBeInTheDocument();
    expect(
      screen.getByText('Weekly stock cards hide looming stock-outs.'),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        'A small forecast can show which medicines need reordering now.',
      ),
    ).toBeInTheDocument();
    expect(screen.getByText('Who it is for')).toBeInTheDocument();
    expect(
      screen.getByText('Primary health centre pharmacists'),
    ).toBeInTheDocument();
    expect(screen.getByText('Why it matters')).toBeInTheDocument();
    expect(
      screen.getByText('A stock-out means no treatment that day.'),
    ).toBeInTheDocument();
    expect(
      screen.queryByText(/This project is for/),
    ).not.toBeInTheDocument();
    expect(
      screen.getByRole('heading', { name: "What concepts you'll learn" }),
    ).toBeInTheDocument();
    expect(
      screen.getByText('Forecasting demand from recent consumption'),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole('heading', { name: 'Team plan' }),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByRole('heading', { name: 'Pitch guide' }),
    ).not.toBeInTheDocument();
    await user.click(
      screen.getByRole('button', {
        name: 'See the build guide for this project',
      }),
    );
    expect(
      screen.getByText(textContent('Model the data')),
    ).toBeInTheDocument();
  });

  it('rejects non-GitHub URLs on the client without a network call', async () => {
    let postCalls = 0;
    server.use(
      http.post('*/api/problems/:id/projects', () => {
        postCalls += 1;
        return HttpResponse.json({ detail: 'boom' }, { status: 500 });
      }),
      http.get('*/api/auth/me', () =>
        HttpResponse.json({
          id: 9,
          username: 'tester',
          name: 'Testa User',
          avatar_url: null,
        }),
      ),
    );

    const user = userEvent.setup();
    renderDetail('/problems/1');

    await screen.findByRole('heading', { name: 'Submit a project' });
    await user.type(
      screen.getByLabelText('GitHub repo URL'),
      'https://gitlab.com/owner/name',
    );
    await user.click(screen.getByRole('button', { name: 'Submit project' }));

    expect(
      await screen.findByText(/Use a GitHub repo URL like/i),
    ).toBeInTheDocument();
    expect(postCalls).toBe(0);
  });

  it('submits a valid repo URL and shows the submitted panel', async () => {
    let postCalls = 0;
    server.use(
      http.post('*/api/problems/:id/projects', () => {
        postCalls += 1;
        return HttpResponse.json({
          id: 11,
          problem_id: 1,
          problem_title: 'Crop disease triage for small farms',
          repo_url: 'https://github.com/tester/new-thing',
          repo_owner: 'tester',
          repo_name: 'new-thing',
          open_for_contributors: true,
          verification_status: 'verified',
          solution_summary: 'An offline capture flow that routes leaf cases to officers.',
          completed_at: null,
          demo_url: null,
          reflection: null,
          relevance_reason: null,
          ownership_basis: null,
          review_note: null,
          owner: { username: 'tester', avatar_url: null },
          progress: null,
          progress_updated_at: null,
        });
      }),
      http.get('*/api/auth/me', () =>
        HttpResponse.json({
          id: 9,
          username: 'tester',
          name: 'Testa User',
          avatar_url: null,
        }),
      ),
    );

    const user = userEvent.setup();
    renderDetail('/problems/1');

    await screen.findByRole('heading', { name: 'Submit a project' });
    await user.type(
      screen.getByLabelText('GitHub repo URL'),
      'https://github.com/tester/new-thing/',
    );
    await user.click(screen.getByLabelText('Open for contributors'));
    await user.click(screen.getByRole('button', { name: 'Submit project' }));

    expect(
      await screen.findByText(/added to the problem board with a progress badge/i),
    ).toBeInTheDocument();
    expect(postCalls).toBe(1);
    expect(
      screen.getByRole('link', { name: 'Open project page' }),
    ).toHaveAttribute('href', '/projects/11');
  }, 15_000);

  it('surfaces server-side 422 details', async () => {
    server.use(
      http.post('*/api/problems/:id/projects', () =>
        HttpResponse.json(
          { detail: 'You already claimed this problem' },
          { status: 422 },
        ),
      ),
      http.get('*/api/auth/me', () =>
        HttpResponse.json({
          id: 9,
          username: 'tester',
          name: 'Testa User',
          avatar_url: null,
        }),
      ),
    );

    const user = userEvent.setup();
    renderDetail('/problems/1');

    await screen.findByRole('heading', { name: 'Submit a project' });
    await user.type(
      screen.getByLabelText('GitHub repo URL'),
      'https://github.com/tester/again',
    );
    await user.click(screen.getByRole('button', { name: 'Submit project' }));

    expect(
      await screen.findByText(/You already claimed this problem/i),
    ).toBeInTheDocument();
  });

  it('asks a logged-out visitor to log in when they try to star the problem', async () => {
    renderDetail('/problems/1');

    expect(
      await screen.findByRole('heading', { level: 1 }),
    ).toBeInTheDocument();
    const loginLink = screen.getByRole('link', {
      name: 'Log in to like this problem',
    });
    expect(loginLink).toHaveAttribute('href', '/api/auth/github/login');
  });

  it('stars the problem from the brief header once logged in', async () => {
    const user = userEvent.setup();
    let starCalls = 0;
    server.use(
      http.get('*/api/auth/me', () =>
        HttpResponse.json({
          id: 9,
          username: 'just-looking',
          name: 'Just Looking',
          avatar_url: null,
        }),
      ),
      http.post('*/api/problems/1/star', () => {
        starCalls += 1;
        return HttpResponse.json({ ok: true, star_count: 1 }, { status: 201 });
      }),
    );
    renderDetail('/problems/1');

    await screen.findByRole('heading', { level: 1 });
    await user.click(
      await screen.findByRole('button', { name: 'Like this problem' }),
    );

    expect(
      await screen.findByRole('status'),
    ).toHaveTextContent('Liked. Thanks for the signal.');
    expect(starCalls).toBe(1);
  });

  it('renders the 404 page for a missing problem', async () => {
    renderDetail('/problems/999');

    expect(
      await screen.findByRole('heading', { name: /404/i, level: 1 }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole('link', { name: 'Browse problems' }),
    ).toBeInTheDocument();
  });
});
