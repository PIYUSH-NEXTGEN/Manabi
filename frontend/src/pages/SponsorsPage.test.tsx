import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { renderWithProviders } from '@/test/renderWithProviders';
import { SponsorsPage } from './SponsorsPage';
import {
  FAQ,
  HOW_IT_WORKS,
  OFFER,
  SPONSOR_EMAIL,
  SPONSOR_EMAIL_BODY,
  SPONSOR_EMAIL_SUBJECT,
  SPONSOR_PRICE,
} from './sponsors/sponsorContent';

function renderPage() {
  return renderWithProviders(<SponsorsPage />, { route: '/sponsors' });
}

describe('SponsorsPage', () => {
  it('renders the hero with a call to action aimed at the offer', () => {
    renderPage();

    expect(
      screen.getByRole('heading', { level: 1, name: 'Partner with MANABI.' }),
    ).toBeInTheDocument();

    const cta = screen.getByRole('link', { name: 'Become a sponsor' });
    expect(cta).toHaveAttribute('href', '#offer');
    expect(document.getElementById('offer')).not.toBeNull();
  });

  it('shows the three audience cards and drops the old four-card copy', () => {
    renderPage();

    for (const title of [
      'Students and resume builders',
      'Hackathon participants',
      'Beginners and early-career developers',
    ]) {
      expect(screen.getByRole('heading', { name: title })).toBeInTheDocument();
    }

    expect(screen.queryByText('Final-year students')).not.toBeInTheDocument();
    expect(
      screen.queryByText('Resume and hackathon builders'),
    ).not.toBeInTheDocument();
  });

  it('renders the offer, preview slots and price', () => {
    renderPage();

    expect(
      screen.getByRole('heading', { name: 'One placement. Five slots.' }),
    ).toBeInTheDocument();
    expect(screen.getByText(SPONSOR_PRICE)).toBeInTheDocument();
    expect(screen.getByText('/ month')).toBeInTheDocument();
    expect(screen.getByText('Founding price')).toBeInTheDocument();
    expect(screen.queryByText(/on request/i)).not.toBeInTheDocument();

    for (const bullet of OFFER.bullets) {
      expect(screen.getByText(bullet)).toBeInTheDocument();
    }

    expect(screen.getByText(OFFER.previewCaption)).toBeInTheDocument();
    expect(screen.getByText('Your logo here')).toBeInTheDocument();
    expect(screen.getAllByText('Available')).toHaveLength(4);
  });

  it('does not render the removed filler copy', () => {
    renderPage();

    expect(
      screen.queryByRole('link', { name: 'Email the team' }),
    ).not.toBeInTheDocument();
    expect(screen.queryByText('Today on MANABI')).not.toBeInTheDocument();
    expect(
      screen.queryByText('Our promise to students'),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByText(/founding sponsor price/i),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByText(/helps students, developers and beginners pick/i),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByText(/pricing and period are agreed before we invoice/i),
    ).not.toBeInTheDocument();
  });

  it('offers a copy-email control in the sponsor card', () => {
    renderPage();

    expect(
      screen.getByRole('button', { name: 'Copy sponsor email' }),
    ).toBeInTheDocument();
  });

  it('renders all four steps and all nine questions', () => {
    renderPage();

    expect(
      screen.getByRole('heading', { name: HOW_IT_WORKS.title }),
    ).toBeInTheDocument();
    for (const step of HOW_IT_WORKS.steps) {
      expect(screen.getByRole('heading', { name: step.title })).toBeInTheDocument();
    }

    expect(FAQ.items).toHaveLength(9);
    for (const item of FAQ.items) {
      expect(
        screen.getByRole('button', { name: item.question }),
      ).toBeInTheDocument();
    }
  });

  it('reveals an answer on click and with the keyboard', async () => {
    const user = userEvent.setup();
    renderPage();

    const first = FAQ.items[0];
    const trigger = screen.getByRole('button', { name: first.question });
    const panel = document.getElementById(
      trigger.getAttribute('aria-controls') ?? '',
    );

    expect(trigger).toHaveAttribute('aria-expanded', 'false');
    expect(panel).not.toBeNull();
    expect(panel).not.toBeVisible();

    await user.click(trigger);
    expect(trigger).toHaveAttribute('aria-expanded', 'true');
    expect(panel).toBeVisible();
    expect(within(panel as HTMLElement).getByText(first.answer)).toBeVisible();

    const second = FAQ.items[1];
    const keyboardTrigger = screen.getByRole('button', {
      name: second.question,
    });
    keyboardTrigger.focus();
    await user.keyboard('{Enter}');

    expect(keyboardTrigger).toHaveAttribute('aria-expanded', 'true');
    expect(trigger).toHaveAttribute('aria-expanded', 'false');
  });

  it('uses the sponsor email for every contact link', () => {
    renderPage();

    const mailtoLinks = screen
      .getAllByRole('link')
      .filter((link) => link.getAttribute('href')?.startsWith('mailto:'));

    expect(mailtoLinks.length).toBeGreaterThan(0);
    for (const link of mailtoLinks) {
      const href = link.getAttribute('href') ?? '';
      expect(href.startsWith(`mailto:${SPONSOR_EMAIL}?subject=`)).toBe(true);
      expect(href).toContain(encodeURIComponent(SPONSOR_EMAIL_SUBJECT));
      expect(href).toContain(encodeURIComponent(SPONSOR_EMAIL_BODY));
      expect(href).toContain('%0A');
    }

    expect(document.body.textContent).not.toContain('piyush.intech@gmail.com');
  });

  it('makes no traffic or reporting promises', () => {
    renderPage();

    const text = document.body.textContent ?? '';
    expect(text).not.toMatch(/monthly report/i);
    expect(text).not.toMatch(
      /\b\d[\d,.]*\s*\+?\s*(views|clicks|impressions|visitors)\b/i,
    );
  });
});
