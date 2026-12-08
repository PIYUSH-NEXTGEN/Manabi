import { screen } from '@testing-library/react';
import { http, HttpResponse } from 'msw';
import { describe, expect, it } from 'vitest';
import { server } from '@/api/mocks/server';
import { renderWithProviders } from '@/test/renderWithProviders';
import { GitHubStarButton } from './GitHubStarButton';

describe('GitHubStarButton', () => {
  it('links to the repository and shows the live star count', async () => {
    server.use(
      http.get('https://api.github.com/repos/PIYUSH-NEXTGEN/Manabi', () =>
        HttpResponse.json({ stargazers_count: 1234 }),
      ),
    );

    renderWithProviders(<GitHubStarButton />);

    const link = screen.getByRole('link', { name: /Star Manabi on GitHub/i });
    expect(link).toHaveAttribute(
      'href',
      'https://github.com/PIYUSH-NEXTGEN/Manabi',
    );
    expect(link).toHaveAttribute('target', '_blank');
    expect(await screen.findByText('1,234')).toBeInTheDocument();
  });
});
