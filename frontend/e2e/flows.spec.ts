import { expect, test, type Page } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

const TESTER = {
  id: 9,
  username: 'tester',
  name: 'Testa User',
  avatar_url: null,
  is_admin: false,
};

const ADMIN = {
  id: 1,
  username: 'admin',
  name: 'Admin',
  avatar_url: null,
  is_admin: true,
};

async function signIn(page: Page, user: typeof TESTER | typeof ADMIN): Promise<void> {
  await page.addInitScript((value) => {
    window.localStorage.setItem('manabi-e2e-user', JSON.stringify(value));
  }, user);
}

/**
 * `vite preview` serves index.html at `/` but not at deep links. Enter through
 * the app shell, then navigate client-side the way a real visitor does.
 */
async function openRoute(page: Page, path: string): Promise<void> {
  await page.goto('/');
  if (path === '/') return;
  await page.evaluate((target) => {
    window.history.pushState({}, '', target);
    window.dispatchEvent(new PopStateEvent('popstate'));
  }, path);
}

function seriousViolations(results: Awaited<ReturnType<AxeBuilder['analyze']>>) {
  return results.violations
    .filter((violation) => violation.impact === 'critical' || violation.impact === 'serious')
    .map(
      (violation) =>
        `${violation.id}: ${violation.help} -> ${violation.nodes
          .map((node) => node.target.join(' '))
          .join(', ')}`,
    );
}

test('a logged-in visitor can submit a repo and see the review state', async ({ page }) => {
  await signIn(page, TESTER);
  await openRoute(page, '/problems/1');

  await expect(page.getByRole('heading', { name: 'Submit a project' })).toBeVisible();
  await page.getByLabel('GitHub repo URL').fill('https://github.com/tester/new-thing');
  await page.getByLabel('Open for contributors').check();
  await page.getByRole('button', { name: 'Submit project' }).click();

  await expect(
    page.getByText(/added to the problem board with a progress badge/i),
  ).toBeVisible();
  await expect(page.getByRole('link', { name: 'Open project page' })).toHaveAttribute(
    'href',
    /^\/projects\/\d+$/,
  );
});

test('the dashboard opens for a logged-in visitor with no projects', async ({ page }) => {
  await signIn(page, TESTER);
  await openRoute(page, '/me');

  await expect(page.getByRole('heading', { name: 'Dashboard', level: 1 })).toBeVisible();
  await expect(page.getByText('Logged in as Testa User')).toBeVisible();
  await expect(page.getByText('No projects yet.')).toBeVisible();
});

test('an admin can approve a submission from the review queue', async ({ page }) => {
  await signIn(page, ADMIN);
  await openRoute(page, '/admin/review');

  await expect(
    page.getByRole('heading', {
      name: 'Fraud pattern walkthrough for UPI micro-transactions',
    }),
  ).toBeVisible();
  await page.getByRole('button', { name: 'Approve' }).click();

  await expect(page.getByText('Nothing in this queue.')).toBeVisible();
});

test('a visitor can report a published project', async ({ page }) => {
  await signIn(page, TESTER);
  await openRoute(page, '/projects/1');

  await page
    .getByLabel('Something wrong with this submission?')
    .fill('The repository is no longer public and cannot be reviewed.');
  await page.getByRole('button', { name: 'Report submission' }).click();

  await expect(
    page.getByText('Report sent. Thanks. A maintainer will take a look.'),
  ).toBeVisible();
});

test('home, board, and problem detail have no serious accessibility violations', async ({
  page,
}) => {
  // Scan the settled UI, not a mid-animation opacity state.
  await page.emulateMedia({ reducedMotion: 'reduce' });

  for (const path of ['/', '/problems', '/problems/1']) {
    await openRoute(page, path);
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    // The board fades its cards in over ~360ms. Axe blends text against the
    // current opacity, so scan after the entrance animation settles.
    await page.waitForTimeout(600);

    const results = await new AxeBuilder({ page })
      .withTags(['wcag2a', 'wcag2aa'])
      .analyze();

    expect(seriousViolations(results), `accessibility violations on ${path}`).toEqual([]);
  }
});
