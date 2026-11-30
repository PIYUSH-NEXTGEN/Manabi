import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';

async function loadBanner(configured: boolean) {
  vi.stubEnv('VITE_POSTHOG_KEY', configured ? 'phc_test' : '');
  vi.stubEnv('VITE_POSTHOG_HOST', configured ? 'https://us.i.posthog.com' : '');
  vi.resetModules();
  const [{ ConsentBanner }, analytics] = await Promise.all([
    import('@/components/analytics/ConsentBanner'),
    import('@/lib/analytics'),
  ]);
  return { ConsentBanner, analytics };
}

afterEach(() => {
  vi.unstubAllEnvs();
  window.localStorage.clear();
});

describe('ConsentBanner', () => {
  it('stays hidden when PostHog is not configured', async () => {
    const { ConsentBanner } = await loadBanner(false);

    render(
      <MemoryRouter>
        <ConsentBanner />
      </MemoryRouter>,
    );

    expect(screen.queryByRole('region', { name: 'Analytics choice' })).not.toBeInTheDocument();
  });

  it('asks once, and "No thanks" is remembered', async () => {
    const { ConsentBanner, analytics } = await loadBanner(true);
    const user = userEvent.setup();

    render(
      <MemoryRouter>
        <ConsentBanner />
      </MemoryRouter>,
    );

    const banner = await screen.findByRole('region', { name: 'Analytics choice' });
    expect(banner).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'No thanks' }));

    await waitFor(() => {
      expect(
        screen.queryByRole('region', { name: 'Analytics choice' }),
      ).not.toBeInTheDocument();
    });
    expect(window.localStorage.getItem(analytics.ANALYTICS_CONSENT_KEY)).toBe('denied');
  });

  it('does not ask again after a stored decision', async () => {
    window.localStorage.setItem('manabi-analytics-consent', 'granted');
    const { ConsentBanner } = await loadBanner(true);

    render(
      <MemoryRouter>
        <ConsentBanner />
      </MemoryRouter>,
    );

    expect(screen.queryByRole('region', { name: 'Analytics choice' })).not.toBeInTheDocument();
  });
});
