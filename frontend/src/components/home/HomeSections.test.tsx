import { screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { BuildInPublic } from './BuildInPublic';
import { renderWithProviders } from '@/test/renderWithProviders';

describe('BuildInPublic', () => {
  it('renders the submission rules without the animated console', () => {
    renderWithProviders(<BuildInPublic />);

    expect(screen.getByText('Your own repo')).toBeInTheDocument();
    expect(screen.getByText('README and 5 commits')).toBeInTheDocument();
    expect(screen.getByText('A clear review')).toBeInTheDocument();
    expect(screen.queryByText('Verification console')).not.toBeInTheDocument();
    expect(screen.queryByText('Live sample')).not.toBeInTheDocument();
  });
});
