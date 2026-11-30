import { Route, Routes } from 'react-router-dom';
import { screen } from '@testing-library/react';
import { http, HttpResponse } from 'msw';
import { describe, expect, it } from 'vitest';
import { server } from '@/api/mocks/server';
import { ToastProvider } from '@/design/primitives';
import { renderWithProviders } from '@/test/renderWithProviders';
import { RequireAuth } from './RequireAuth';

function renderGuard() {
  return renderWithProviders(
    <ToastProvider>
      <Routes>
        <Route path="/" element={<div>Home marker</div>} />
        <Route
          path="/me"
          element={
            <RequireAuth>
              <div>Private dashboard</div>
            </RequireAuth>
          }
        />
      </Routes>
    </ToastProvider>,
    { route: '/me' },
  );
}

describe('RequireAuth', () => {
  it('renders the protected page for a logged-in visitor', async () => {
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

    renderGuard();

    expect(await screen.findByText('Private dashboard')).toBeInTheDocument();
  });

  it('redirects a logged-out visitor home and explains why', async () => {
    renderGuard();

    expect(await screen.findByText('Home marker')).toBeInTheDocument();
    expect(
      await screen.findByText('Log in with GitHub to reach your dashboard.'),
    ).toBeInTheDocument();
    expect(screen.queryByText('Private dashboard')).not.toBeInTheDocument();
  });
});
