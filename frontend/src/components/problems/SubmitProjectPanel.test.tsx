import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { describe, expect, it, vi } from 'vitest';
import { server } from '@/api/mocks/server';
import { ToastProvider } from '@/design/primitives';
import { SubmitProjectPanel } from './SubmitProjectPanel';
import { renderWithProviders } from '@/test/renderWithProviders';

const LOGGED_IN = {
  id: 9,
  username: 'demo-farmer',
  name: 'Demo Farmer',
  avatar_url: null,
};

function renderPanel() {
  return renderWithProviders(
    <ToastProvider>
      <SubmitProjectPanel problemId={1} />
    </ToastProvider>,
  );
}

const REPO_LABEL = /GitHub repo URL/i;

describe('SubmitProjectPanel', () => {
  it('asks logged-out visitors to log in with GitHub', async () => {
    renderPanel();

    expect(
      await screen.findByRole('link', { name: 'Log in with GitHub' }),
    ).toHaveAttribute('href', '/api/auth/github/login');
    expect(screen.queryByRole('button', { name: 'Submit project' })).not.toBeInTheDocument();
  });

  it('blocks non-GitHub URLs before touching the network', async () => {
    const user = userEvent.setup();
    let networkCalled = false;
    server.use(
      http.post('*/api/problems/1/projects', () => {
        networkCalled = true;
        return HttpResponse.json({ ok: true }, { status: 201 });
      }),
    );
    server.use(
      http.get('*/api/auth/me', () => HttpResponse.json(LOGGED_IN)),
    );
    renderPanel();

    const repoInput = await screen.findByLabelText(REPO_LABEL);
    await user.type(repoInput, 'https://gitlab.com/owner/name');
    await user.click(screen.getByRole('button', { name: 'Submit project' }));

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Use a GitHub repo URL like https://github.com/owner/name',
    );
    expect(repoInput).toHaveAttribute('aria-invalid', 'true');
    expect(repoInput).toHaveAttribute('aria-describedby');
    await waitFor(() => expect(networkCalled).toBe(false));
  });

  it('blocks invalid demo links before touching the network', async () => {
    const user = userEvent.setup();
    let networkCalled = false;
    server.use(
      http.get('*/api/auth/me', () => HttpResponse.json(LOGGED_IN)),
      http.post('*/api/problems/1/projects', () => {
        networkCalled = true;
        return HttpResponse.json({ ok: true }, { status: 201 });
      }),
    );
    renderPanel();

    await screen.findByLabelText(REPO_LABEL);
    await user.type(screen.getByLabelText(REPO_LABEL), 'https://github.com/owner/name');
    const demoInput = screen.getByLabelText(/Deployed link/i);
    await user.type(demoInput, 'not-a-url');
    await user.click(screen.getByRole('button', { name: 'Submit project' }));

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'The deployed link must start with http:// or https://',
    );
    expect(demoInput).toHaveAttribute('aria-invalid', 'true');
    expect(demoInput).toHaveAttribute('aria-describedby');
    await waitFor(() => expect(networkCalled).toBe(false));
  });

  it('scrolls itself into view when a submission is rejected', async () => {
    const user = userEvent.setup();
    const scrollIntoView = vi
      .spyOn(Element.prototype, 'scrollIntoView')
      .mockImplementation(() => {});
    server.use(
      http.get('*/api/auth/me', () => HttpResponse.json(LOGGED_IN)),
      http.post('*/api/problems/1/projects', () =>
        HttpResponse.json(
          {
            detail: {
              code: 'not_relevant',
              message: 'Your project was rejected by the automatic relevance check.',
              reasons: ['No README found'],
            },
          },
          { status: 422 },
        ),
      ),
    );
    renderPanel();

    await screen.findByLabelText(REPO_LABEL);
    await user.type(screen.getByLabelText(REPO_LABEL), 'https://github.com/owner/name');
    await user.click(screen.getByRole('button', { name: 'Submit project' }));

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Your project was rejected',
    );
    await waitFor(() => expect(scrollIntoView).toHaveBeenCalled());
    scrollIntoView.mockRestore();
  });

  it('maps the backend error codes to plain language per case', async () => {
    const user = userEvent.setup();
    let attempts = 0;
    server.use(
      http.get('*/api/auth/me', () => HttpResponse.json(LOGGED_IN)),
      http.post('*/api/problems/1/projects', () => {
        attempts += 1;
        const cases: Array<[number, { detail: { code: string; message: string } }]> = [
          [403, { detail: { code: 'not_repo_owner', message: 'You can only submit repositories you own' } }],
          [409, { detail: { code: 'already_submitted', message: 'You already linked this repository to this problem.' } }],
          [409, { detail: { code: 'invalid_demo_url', message: 'Demo link must be a plain http(s) URL.' } }],
        ];
        const next = cases[(attempts - 1) % cases.length]!;
        return HttpResponse.json(next[1], { status: next[0] });
      }),
    );
    renderPanel();

    await screen.findByLabelText(REPO_LABEL);
    await user.type(screen.getByLabelText(REPO_LABEL), 'https://github.com/owner/name');
    await user.click(await screen.findByRole('button', { name: 'Submit project' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'You can only submit repositories you own',
    );

    // The form is swapped for the progress card while pending, so the button
    // is remounted each time the panel returns to the submission state.
    await user.click(
      await screen.findByRole('button', { name: 'Submit project' }),
    );
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'You already linked this repository to this problem.',
    );

    await user.click(
      await screen.findByRole('button', { name: 'Submit project' }),
    );
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'The deployed link must be a plain http(s) URL, at most 500 characters.',
    );
  });

  it('shows the backend 429 message plus a live retry countdown', async () => {
    const user = userEvent.setup();
    server.use(
      http.get('*/api/auth/me', () => HttpResponse.json(LOGGED_IN)),
      http.post('*/api/problems/1/projects', () =>
        HttpResponse.json(
          {
            detail: {
              code: 'rate_limited',
              message:
                'You have made 10 submit attempts this hour. Fix the reported issues, then try again in about 37 minutes.',
            },
          },
          { status: 429, headers: { 'Retry-After': '2220' } },
        ),
      ),
    );
    renderPanel();

    await screen.findByLabelText(REPO_LABEL);
    await user.type(screen.getByLabelText(REPO_LABEL), 'https://github.com/owner/name');
    await user.click(screen.getByRole('button', { name: 'Submit project' }));

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'try again in about 37 minutes',
    );
    expect(await screen.findByText(/Try again in/)).toHaveTextContent(
      'Try again in 37:00',
    );
  });

  it('offers GitHub re-login when the stored authorization has expired', async () => {
    const user = userEvent.setup();
    server.use(
      http.get('*/api/auth/me', () => HttpResponse.json(LOGGED_IN)),
      http.post('*/api/problems/1/projects', () =>
        HttpResponse.json(
          {
            detail: {
              code: 'github_reauth_required',
              message: 'Your GitHub authorization has expired. Sign in with GitHub again, then retry.',
            },
          },
          { status: 401 },
        ),
      ),
    );
    renderPanel();

    await screen.findByLabelText(REPO_LABEL);
    await user.type(screen.getByLabelText(REPO_LABEL), 'https://github.com/owner/name');
    await user.click(screen.getByRole('button', { name: 'Submit project' }));

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Your GitHub authorization has expired',
    );
    expect(
      screen.getByRole('link', { name: 'Sign in with GitHub again' }),
    ).toHaveAttribute('href', '/api/auth/github/login');
  });

  it('shows the accepted panel with a link to the project page', async () => {
    const user = userEvent.setup();
    server.use(
      http.get('*/api/auth/me', () => HttpResponse.json(LOGGED_IN)),
      http.post('*/api/problems/1/projects', () =>
        HttpResponse.json(
          {
            id: 77,
            problem_id: 1,
            problem_title: 'Crop disease triage for small farms',
            repo_url: 'https://github.com/demo-farmer/crop-triage',
            repo_owner: 'demo-farmer',
            repo_name: 'crop-triage',
            open_for_contributors: false,
            verification_status: 'needs_review',
            solution_summary: null,
            completed_at: null,
            demo_url: null,
            reflection: null,
            relevance_reason: 'Automatic check could not fully confirm relevance',
            ownership_basis: 'push_access',
            review_note: null,
            owner: { username: 'demo-farmer', avatar_url: null },
            progress: null,
            progress_updated_at: null,
          },
          { status: 201 },
        ),
      ),
    );
    renderPanel();

    await screen.findByLabelText(REPO_LABEL);
    await user.type(screen.getByLabelText(REPO_LABEL), 'https://github.com/demo-farmer/crop-triage');
    await user.click(screen.getByRole('button', { name: 'Submit project' }));

    expect(await screen.findByRole('heading', { name: 'Submitted' })).toBeInTheDocument();
    expect(
      screen.getByText(/awaiting review and will go public once the check confirms it/i),
    ).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Open project page' })).toHaveAttribute(
      'href',
      '/projects/77',
    );
    expect(await screen.findByRole('status')).toHaveTextContent('Submission received.');
  });

  it('tells the owner when the offline keyword check was used', async () => {
    const user = userEvent.setup();
    server.use(
      http.get('*/api/auth/me', () => HttpResponse.json(LOGGED_IN)),
      http.post('*/api/problems/1/projects', () =>
        HttpResponse.json(
          {
            id: 78,
            problem_id: 1,
            problem_title: 'Crop disease triage for small farms',
            repo_url: 'https://github.com/demo-farmer/crop-triage',
            repo_owner: 'demo-farmer',
            repo_name: 'crop-triage',
            open_for_contributors: false,
            verification_status: 'needs_review',
            solution_summary: null,
            completed_at: null,
            demo_url: null,
            reflection: null,
            relevance_offline: true,
            relevance_reason:
              'Our AI reviewer is temporarily unavailable, so we used our offline keyword system for this check.',
            ownership_basis: 'push_access',
            review_note: null,
            owner: { username: 'demo-farmer', avatar_url: null },
            progress: null,
            progress_updated_at: null,
          },
          { status: 201 },
        ),
      ),
    );
    renderPanel();

    await screen.findByLabelText(REPO_LABEL);
    await user.type(screen.getByLabelText(REPO_LABEL), 'https://github.com/demo-farmer/crop-triage');
    await user.click(screen.getByRole('button', { name: 'Submit project' }));

    expect(await screen.findByText(/offline keyword system/i)).toHaveTextContent(
      /AI reviewer is temporarily offline/i,
    );
    expect(screen.getByText(/re-checked automatically/i)).toBeInTheDocument();
  });
});
