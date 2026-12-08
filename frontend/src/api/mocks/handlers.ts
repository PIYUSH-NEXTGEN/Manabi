import { http, HttpResponse } from 'msw';
import { GITHUB_REPO_URL_PATTERN, stripGitSuffix } from '@/lib/repoUrl';
import { SOLUTION_SUMMARY_MAX } from '@/lib/limits';

// E2E-only session switch. The smoke build runs with MSW, so a Playwright
// test opts into a logged-in or admin session by seeding this key before the
// app loads. Unit tests never set it, so they keep the logged-out default.
const MOCK_USER_KEY = 'manabi-e2e-user';

interface MockUser {
  id: number;
  username: string;
  name: string;
  avatar_url: string | null;
  is_admin?: boolean;
}

function mockUser(): MockUser | null {
  if (typeof window === 'undefined') return null;
  try {
    const raw = window.localStorage.getItem(MOCK_USER_KEY);
    return raw ? (JSON.parse(raw) as MockUser) : null;
  } catch {
    return null;
  }
}

const stats = {
  problems: 5,
  sources: 3,
  fields: 2,
  projects: 1,
};

const problems = [
  {
    id: 1,
    title: 'Crop disease triage for small farms',
    summary:
      'Farmers photograph leaf blight; a phone-first triage flow routes cases to the right extension officer.',
    who_affected: 'Smallholder farmers',
    why_matters: 'Late detection destroys a season of income.',
    field: 'aiml',
    domain: 'agriculture',
    difficulty: 'beginner',
    est_hours: 20,
    tech_tags: ['python', 'pytorch', 'mobile'],
    datasets: [],
    approaches: [
      'Fine-tune a small CNN on public leaf datasets',
      'Build an offline-first mobile capture flow',
    ],
    source_name: 'SIH 2026',
    source_id: 'SIH26017',
    source_url: null,
    source_note: null,
    project_count: 1,
    completed_count: 0,
    ai_fields: ['approaches'],
    goal: null,
    star_count: 0,
    starred_by_me: false,
  },
  {
    id: 3,
    title: 'Fraud pattern walkthrough for UPI micro-transactions',
    summary:
      'A payment ops team samples 40k daily micro-transactions and needs a reproducible drift and rule-tuning notebook.',
    who_affected: 'Payment ops analysts',
    why_matters: 'Rule drift silently lets fraud through.',
    field: 'aiml',
    domain: 'fintech',
    difficulty: 'advanced',
    est_hours: 60,
    tech_tags: ['python', 'pandas', 'scikit-learn'],
    datasets: [],
    approaches: [
      'Start with per-merchant z-score baselines',
      'Log rule precision weekly to catch drift',
    ],
    source_name: 'SIH 2026',
    source_id: 'SIH26104',
    source_url: null,
    source_note: null,
    project_count: 0,
    completed_count: 0,
    ai_fields: ['approaches'],
    goal: 'learning',
    star_count: 0,
    starred_by_me: false,
  },
  {
    id: 4,
    title: 'Ambulance ETA board for a district control room',
    summary:
      'District control rooms see stale ambulance locations; a live ETA board with honest uncertainty bands.',
    who_affected: 'District emergency controllers',
    why_matters: 'Minutes decide outcomes in emergencies.',
    field: 'web-dev',
    domain: 'disaster-management',
    difficulty: 'intermediate',
    est_hours: 35,
    tech_tags: ['python', 'leaflet', 'gtfs'],
    datasets: [],
    approaches: [
      'Blend last-known GPS with road-network speed priors',
      'Show ETA as a band, not a single number',
    ],
    source_name: 'OpenGov Data Challenge',
    source_id: null,
    source_url: null,
    source_note: 'Submission window closed 5 Oct 2026',
    project_count: 0,
    completed_count: 0,
    ai_fields: ['approaches', 'est_hours'],
    goal: null,
    star_count: 0,
    starred_by_me: false,
  },
  {
    id: 5,
    title: 'Attendance pipeline that fails loudly',
    summary:
      'A school network imports biometric attendance CSVs; silent row drops must become alerts with a dry-run mode.',
    who_affected: 'School network administrators',
    why_matters: 'Silent data loss hides absent children.',
    field: 'web-dev',
    domain: 'education',
    difficulty: 'beginner',
    est_hours: 24,
    tech_tags: ['python', 'airflow', 'pytest'],
    datasets: [],
    approaches: [
      'Row-count reconciliation at every hop',
      'Quarantine bad rows with a human-readable report',
    ],
    source_name: 'TCOE',
    source_id: 'TCOE PS03',
    source_url: null,
    source_note: null,
    project_count: 0,
    completed_count: 0,
    ai_fields: ['approaches'],
    goal: null,
    star_count: 2,
    starred_by_me: false,
  },
  {
    id: 6,
    title: 'Pharmacy stock-out early warning',
    summary:
      'Primary health centres report weekly stock cards; predict stock-outs two weeks out with a rules-first baseline.',
    who_affected: 'Primary health centre pharmacists',
    why_matters: 'A stock-out means no treatment that day.',
    field: 'aiml',
    domain: 'healthcare',
    difficulty: 'intermediate',
    est_hours: 30,
    tech_tags: ['python', 'timeseries', 'sql'],
    datasets: [],
    approaches: [
      'Two-week rolling consumption rate per item',
      'Only escalate when forecast drops below safety stock',
    ],
    source_name: 'SIH 2026',
    source_id: 'SIH26088',
    source_url: null,
    source_note: null,
    project_count: 0,
    completed_count: 0,
    ai_fields: ['approaches'],
    goal: 'resume',
    star_count: 0,
    starred_by_me: false,
    resume_kit: {
      scope_levels: [
        {
          level: 'Good enough (MVP)',
          text: 'One pipeline wired to one alerts feed that says whether yesterday import is trustworthy.',
          checks: ['Freshness check per table', 'Row counts stored per run'],
        },
        {
          level: 'Impressive',
          text: 'The monitor knows what normal looks like and names downstream impact.',
          checks: ['Distribution checks', 'Schema-change detection'],
        },
      ],
      target_roles: [
        { role: 'Data engineer', how_it_helps: 'Monitoring and alerting is the day job.' },
        { role: 'DevOps / SRE', how_it_helps: 'Alert fatigue and runbooks transfer directly.' },
      ],
      resume_bullets: [
        {
          bullet: 'Built a pipeline monitor covering {N} feeds, cutting time-to-detect from {days} to {minutes}.',
          example: 'Built a pipeline monitor covering 5 feeds, cutting time-to-detect from 2 days to 10 minutes.',
        },
      ],
      interview_points: [
        {
          question: "How do you decide what counts as 'bad data'?",
          answer: 'Freshness, completeness, validity, distribution - each has its own thresholds.',
        },
      ],
      differentiators: [
        'Write the runbook for what on-call does when each check fires.',
      ],
    },
  },
];

const facets = {
  fields: [
    { value: 'aiml', count: 3 },
    { value: 'web-dev', count: 2 },
  ],
  domains: [
    { value: 'agriculture', count: 1 },
    { value: 'fintech', count: 1 },
    { value: 'disaster-management', count: 1 },
    { value: 'education', count: 1 },
    { value: 'healthcare', count: 1 },
  ],
  difficulties: [
    { value: 'beginner', count: 2 },
    { value: 'intermediate', count: 2 },
    { value: 'advanced', count: 1 },
  ],
  goals: [
    { value: 'resume', count: 1 },
    { value: 'learning', count: 1 },
  ],
  tech_tags: [
    { value: 'python', count: 5 },
    { value: 'pandas', count: 1 },
    { value: 'mobile', count: 1 },
  ],
  sources: [
    { value: 'SIH 2026', count: 3 },
    { value: 'TCOE', count: 1 },
    { value: 'OpenGov Data Challenge', count: 1 },
  ],
};

const searchStopwords = new Set([
  'a',
  'an',
  'and',
  'build',
  'create',
  'for',
  'from',
  'idea',
  'ideas',
  'in',
  'of',
  'on',
  'or',
  'project',
  'projects',
  'the',
  'to',
  'using',
  'with',
]);

function searchTerms(query: string): string[] {
  const terms: string[] = [];
  for (const match of query.toLowerCase().matchAll(/[a-z0-9][a-z0-9.+#_-]*/g)) {
    const token = match[0].replace(/^-+|-+$/g, '');
    if (token.length < 2 || searchStopwords.has(token) || terms.includes(token)) {
      continue;
    }
    terms.push(token);
    if (terms.length === 8) break;
  }
  return terms;
}

function matchesSearch(problem: (typeof problems)[number], query: string): boolean {
  const terms = searchTerms(query);
  if (terms.length === 0) return true;
  const haystack = [
    problem.title,
    problem.summary,
    problem.who_affected,
    problem.why_matters,
    ...problem.tech_tags,
    problem.source_id ?? '',
  ]
    .join(' ')
    .toLowerCase();
  return terms.every((term) => haystack.includes(term));
}

const sampleProject = {
  id: 1,
  problem_id: 1,
  problem_title: 'Crop disease triage for small farms',
  repo_url: 'https://github.com/demo-farmer/crop-triage',
  repo_owner: 'demo-farmer',
  repo_name: 'crop-triage',
  open_for_contributors: true,
  verification_status: 'verified',
  solution_summary:
    'A phone-first triage flow with an offline capture queue that routes leaf-blight cases to the right extension officer.',
  completed_at: null,
  demo_url: null,
  reflection: null,
  relevance_reason: null,
  ownership_basis: null,
  review_note: null,
  owner: { username: 'demo-farmer', avatar_url: null },
  progress: {
    status: 'active',
    commit_count: 14,
    last_commit_at: '2026-10-16T09:24:00Z',
    has_readme: true,
    recent_commits: [
      { sha: 'a1b2c3d', message: 'Add offline capture queue', date: '2026-10-16' },
      { sha: 'e4f5a6b', message: 'Leaf classifier v0', date: '2026-10-14' },
    ],
    open_issues: [
      {
        number: 7,
        title: 'Handle low-light photos',
        url: 'https://github.com/demo-farmer/crop-triage/issues/7',
        labels: ['good first issue'],
      },
    ],
  },
  progress_updated_at: '2026-10-16T10:00:00Z',
  star_count: 2,
  starred_by_me: false,
};

const adminSubmissions: Record<string, Array<{ [key: string]: unknown }>> = {
  needs_review: [
    {
      id: 11,
      problem_id: 3,
      problem_title: 'Fraud pattern walkthrough for UPI micro-transactions',
      repo_url: 'https://github.com/demo-farmer/crop-triage',
      repo_owner: 'demo-farmer',
      repo_name: 'crop-triage',
      submitter: 'demo-farmer',
      submitter_avatar_url: null,
      verification_status: 'needs_review',
      ownership_basis: 'contributor',
      relevance_score: 0.42,
      relevance_reason: 'Linked to the problem by keywords?',
      solution_summary:
        'Drift baselines notebook for micro-transaction fraud with weekly precision logging.',
      review_note: null,
      demo_url: null,
      reflection: null,
      open_for_contributors: true,
      report_count: 0,
      created_at: '2026-11-04T08:00:00Z',
      completed_at: null,
    },
  ],
  rejected: [],
  verified: [],
};

function discoverKey(id: number, seed: number): number {
  const prime = 2_147_483_647;
  const mixedIdSeed = (id * seed) % 1_000_003;
  return (
    (id * 1_103_515_245 +
      seed * 97_531 +
      mixedIdSeed * 2_654_435_761) %
    prime
  );
}

function adminSubmissionsOf(status: string): Array<{ [key: string]: unknown }> {
  return (adminSubmissions[status] ?? []).map((item) => ({ ...item }));
}

function adminSubmissionsResponse(request: Request): { items: Array<{ [key: string]: unknown }>; total: number } {
  const url = new URL(request.url);
  const status = url.searchParams.get('status') ?? 'needs_review';
  const items = adminSubmissionsOf(status);
  return { items, total: items.length };
}

function changeSubmissionStatus(id: number, status: string) {
  // Move the candidate across queues so a later GET reflects the action.
  for (const [fromStatus, queue] of Object.entries(adminSubmissions)) {
    const found = queue.find((item) => item.id === id);
    if (found) {
      adminSubmissions[fromStatus] = queue.filter((item) => item.id !== id);
      found.verification_status = status;
      adminSubmissions[status] = [...(adminSubmissions[status] ?? []), found];
      return;
    }
  }
}

export const handlers = [
  http.get('https://api.github.com/repos/PIYUSH-NEXTGEN/Manabi', () =>
    HttpResponse.json({ stargazers_count: 128 }),
  ),
  http.get('*/api/health', () => HttpResponse.json({ status: 'ok' })),
  http.get('*/api/auth/me', () => {
    const user = mockUser();
    return user
      ? HttpResponse.json(user)
      : HttpResponse.json({ detail: 'Not authenticated' }, { status: 401 });
  }),
  http.post('*/api/auth/logout', () => HttpResponse.json({})),
  http.get('*/api/stats', () => HttpResponse.json(stats)),
  http.post('*/api/visitors/heartbeat', () =>
    HttpResponse.json({ online: 1, total: 12 }),
  ),
  http.post('*/api/views', () => new HttpResponse(null, { status: 204 })),
  http.get('*/api/problems/facets', ({ request }) => {
    const url = new URL(request.url);
    const q = url.searchParams.get('q');
    const field = url.searchParams.get('field');
    const source = url.searchParams.get('source');
    const goal = url.searchParams.get('goal');

    let scoped = problems;
    if (q) scoped = scoped.filter((p) => matchesSearch(p, q));
    if (field) scoped = scoped.filter((p) => p.field === field);
    if (source) scoped = scoped.filter((p) => p.source_name === source);

    const goals = ['resume', 'hackathon', 'learning'].map((value) => ({
      value,
      count: scoped.filter((p) => p.goal === value).length,
    }));

    if (goal) scoped = scoped.filter((p) => p.goal === goal);
    const difficulties = ['beginner', 'intermediate', 'advanced'].map((value) => ({
      value,
      count: scoped.filter((p) => p.difficulty === value).length,
    }));

    return HttpResponse.json({ ...facets, difficulties, goals });
  }),
  http.get('*/api/problems', ({ request }) => {
    const url = new URL(request.url);
    const limit = Number(url.searchParams.get('limit') ?? '20');
    const offset = Number(url.searchParams.get('offset') ?? '0');
    const q = url.searchParams.get('q');
    const field = url.searchParams.get('field');
    const domain = url.searchParams.get('domain');
    const difficulty = url.searchParams.get('difficulty');
    const goal = url.searchParams.get('goal');
    const source = url.searchParams.get('source');
    const tech = url.searchParams.getAll('tech');
    const sort = url.searchParams.get('sort');
    const seed = Number(url.searchParams.get('seed') ?? '0');

    let filtered = problems;
    if (q) filtered = filtered.filter((p) => matchesSearch(p, q));
    if (field) filtered = filtered.filter((p) => p.field === field);
    if (domain) filtered = filtered.filter((p) => p.domain === domain);
    if (difficulty) {
      filtered = filtered.filter((p) => p.difficulty === difficulty);
    }
    if (goal) filtered = filtered.filter((p) => p.goal === goal);
    if (source) filtered = filtered.filter((p) => p.source_name === source);
    if (tech.length > 0) {
      filtered = filtered.filter((p) => tech.every((t) => p.tech_tags.includes(t)));
    }
    if (sort === 'discover') {
      const submitted = filtered.filter((p) => (p.project_count ?? 0) > 0);
      const rest = filtered
        .filter((p) => (p.project_count ?? 0) === 0)
        .sort(
          (a, b) =>
            discoverKey(a.id, seed) - discoverKey(b.id, seed) || a.id - b.id,
        );
      filtered = [...submitted, ...rest];
    }

    return HttpResponse.json({
      items: filtered.slice(offset, offset + limit),
      total: filtered.length,
    });
  }),
  http.get('*/api/problems/:id', ({ params }) => {
    const found = problems.find((p) => p.id === Number(params.id));
    if (!found) {
      return HttpResponse.json({ detail: 'Problem not found' }, { status: 404 });
    }
    const detailProjects = found.id === 1 ? [sampleProject] : [];
    return HttpResponse.json({
      ...found,
      original_text: `${found.title}\n\n${found.summary}`,
      projects: detailProjects,
    });
  }),
  http.post('*/api/problems/:id/star', ({ params }) => {
    const found = problems.find((p) => p.id === Number(params.id));
    if (!found) {
      return HttpResponse.json({ detail: 'Problem not found' }, { status: 404 });
    }
    return HttpResponse.json(
      { ok: true, star_count: (found.star_count ?? 0) + 1 },
      { status: 201 },
    );
  }),
  http.delete('*/api/problems/:id/star', () =>
    new HttpResponse(null, { status: 204 }),
  ),
  http.post('*/api/problems/:id/projects', async ({ request, params }) => {
    const problem = problems.find((p) => p.id === Number(params.id));
    if (!problem) {
      return HttpResponse.json({ detail: 'Problem not found' }, { status: 404 });
    }

    const body = (await request.json()) as {
      repo_url?: string;
      solution_summary?: string;
      demo_url?: string;
      open_for_contributors?: boolean;
    };
    const repoUrl = body.repo_url ?? '';
    if (!GITHUB_REPO_URL_PATTERN.test(repoUrl)) {
      return HttpResponse.json(
        { detail: { code: 'invalid_repo_url', message: 'Use a GitHub repo URL like https://github.com/owner/name' } },
        { status: 422 },
      );
    }
    const summary = (body.solution_summary ?? '').trim();
    if (summary.length > SOLUTION_SUMMARY_MAX) {
      return HttpResponse.json(
        { detail: { code: 'invalid_summary', message: 'Keep the description to at most 400 characters.' } },
        { status: 422 },
      );
    }
    if (/bad-demo-link/.test(repoUrl)) {
      return HttpResponse.json(
        { detail: { code: 'invalid_demo_url', message: 'Demo link must be a plain http(s) URL.' } },
        { status: 422 },
      );
    }
    if (/demo-only-not-owner/.test(repoUrl)) {
      return HttpResponse.json(
        { detail: { code: 'not_repo_owner', message: 'You can only submit repositories you own' } },
        { status: 403 },
      );
    }
    if (/already-used/.test(repoUrl)) {
      return HttpResponse.json(
        { detail: { code: 'already_submitted', message: 'You already linked this repository to this problem.' } },
        { status: 409 },
      );
    }

    const clean = stripGitSuffix(repoUrl);
    const parts = clean.split('/');
    const owner = parts[3];
    const name = parts[4];
    const nextId = Math.max(...problems.map((p) => p.id), 1) + 10;

    return HttpResponse.json(
      {
        id: nextId,
        problem_id: problem.id,
        problem_title: problem.title,
        repo_url: repoUrl,
        repo_owner: owner,
        repo_name: name,
        open_for_contributors: body.open_for_contributors === true,
        verification_status: 'needs_review',
        solution_summary: summary,
        completed_at: null,
        demo_url: body.demo_url?.trim() ? body.demo_url.trim() : null,
        reflection: null,
        relevance_reason: 'Automatic check could not fully confirm relevance',
        ownership_basis: 'push_access',
        review_note: null,
        owner: { username: owner, avatar_url: null },
        progress: {
          status: 'not_started',
          commit_count: 0,
          last_commit_at: null,
          has_readme: false,
          recent_commits: [],
          open_issues: [],
        },
        progress_updated_at: null,
      },
      { status: 201 },
    );
  }),
  http.post('*/api/chat', async ({ request }) => {
    const body = (await request.json()) as {
      messages?: Array<{ role: string; content: string }>;
      page_context?: { problem_id?: number };
    };
    const messages = body.messages ?? [];
    if (
      messages.length === 0 ||
      messages[messages.length - 1].role !== 'user' ||
      messages[messages.length - 1].content.trim().length === 0
    ) {
      return HttpResponse.json(
        { detail: 'messages must end with a non-empty user message' },
        { status: 422 },
      );
    }

    const problemMatches = body.page_context?.problem_id != null
      ? [problems.find((p) => p.id === body.page_context?.problem_id)]
      : [];

    return HttpResponse.json({
      reply:
        'Based on what you told me, the closest problems from the catalog are linked under this reply. Nothing here was invented. Both are already in the index.',
      problems: [
        ...problemMatches,
        problems.find((p) => p.id === 5),
        problems.find((p) => p.id === 1),
      ]
        .filter((problem) => problem != null)
        .map((problem) => ({
          id: problem.id,
          title: problem.title,
          field: problem.field,
          difficulty: problem.difficulty,
        })),
    });
  }),
  http.get('*/api/me/projects', () => {
    const user = mockUser();
    return user
      ? HttpResponse.json([])
      : HttpResponse.json({ detail: 'Not logged in' }, { status: 401 });
  }),
  http.get('*/api/admin/submissions', ({ request }) =>
    HttpResponse.json(adminSubmissionsResponse(request)),
  ),
  http.post('*/api/admin/submissions/:id/approve', ({ params }) => {
    changeSubmissionStatus(Number(params.id), 'verified');
    return HttpResponse.json({
      ok: true,
      project_id: Number(params.id),
      verification_status: 'verified',
    });
  }),
  http.post('*/api/admin/submissions/:id/reject', ({ params }) => {
    changeSubmissionStatus(Number(params.id), 'rejected');
    return HttpResponse.json({
      ok: true,
      project_id: Number(params.id),
      verification_status: 'rejected',
    });
  }),
  http.delete('*/api/projects/:id', () =>
    new HttpResponse(null, { status: 204 }),
  ),
  http.patch('*/api/projects/:id', async ({ request, params }) => {
    const body = (await request.json()) as {
      demo_url?: string;
      open_for_contributors?: boolean;
    };
    if (typeof body.demo_url === 'string' && !/^https?:\/\//.test(body.demo_url)) {
      return HttpResponse.json(
        { detail: { code: 'invalid_demo_url', message: 'Demo link must be a plain http(s) URL.' } },
        { status: 422 },
      );
    }
    return HttpResponse.json({ ...sampleProject, ...body, id: Number(params.id) });
  }),
  http.post('*/api/projects/:id/report', async ({ request }) => {
    const body = (await request.json()) as { reason?: string };
    const reason = typeof body.reason === 'string' ? body.reason : '';
    if (reason.trim().length === 0) {
      return HttpResponse.json(
        { detail: { code: 'invalid_report', message: 'Add a short reason so the maintainers know what is wrong.' } },
        { status: 422 },
      );
    }
    return HttpResponse.json({ ok: true, report_count: 1 }, { status: 201 });
  }),
  http.get('*/api/projects/:id', ({ params }) => {
    const id = Number(params.id);
    if (id === sampleProject.id) {
      return HttpResponse.json(sampleProject);
    }
    return HttpResponse.json({ detail: 'Project not found' }, { status: 404 });
  }),
  http.post('*/api/projects/:id/star', ({ params }) => {
    const id = Number(params.id);
    if (id !== sampleProject.id) {
      return HttpResponse.json({ detail: 'Project not found' }, { status: 404 });
    }
    return HttpResponse.json({ ok: true, star_count: 3 }, { status: 201 });
  }),
  http.delete('*/api/projects/:id/star', () => new HttpResponse(null, { status: 204 })),
  http.get('*/api/projects/:id/progress', ({ params, request }) => {
    const id = Number(params.id);
    const refresh = new URL(request.url).searchParams.get('refresh') === 'true';
    if (id !== sampleProject.id) {
      return HttpResponse.json({ detail: 'Project not found' }, { status: 404 });
    }
    if (refresh) {
      return HttpResponse.json({
        ...sampleProject.progress,
        commit_count: 15,
      });
    }
    return HttpResponse.json(sampleProject.progress);
  }),
];

const adminSubmissionSeed: string = JSON.stringify(adminSubmissions);

/** Tests mutate the module-level admin queues via the approve/reject
 * endpoints; restore the pristine fixture so state never leaks between
 * tests. Call from the global afterEach alongside server.resetHandlers(). */
export function resetMockHandlersState() {
  for (const key of Object.keys(adminSubmissions)) {
    delete adminSubmissions[key];
  }
  const restored = JSON.parse(adminSubmissionSeed) as Record<
    string,
    Array<{ [key: string]: unknown }>
  >;
  for (const [key, queue] of Object.entries(restored)) {
    adminSubmissions[key] = queue;
  }
}
