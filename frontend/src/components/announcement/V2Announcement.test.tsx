import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it, vi } from 'vitest';
import {
  openV2Announcement,
  V2_ANNOUNCEMENT_STORAGE_KEY,
  V2Announcement,
} from './V2Announcement';

afterEach(() => {
  vi.useRealTimers();
  window.localStorage.clear();
});

describe('V2Announcement', () => {
  it('auto-opens once and remembers the dismissal', async () => {
    vi.useFakeTimers();
    render(<V2Announcement autoOpen />);

    act(() => {
      vi.advanceTimersByTime(900);
    });

    expect(
      screen.getByRole('dialog', {
        name: /next version of manabi is on the way/i,
      }),
    ).toBeInTheDocument();

    vi.useRealTimers();
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));

    await waitFor(() => {
      expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    });
    expect(window.localStorage.getItem(V2_ANNOUNCEMENT_STORAGE_KEY)).toBe('1');
  });

  it('does not auto-open after the visitor has seen it', () => {
    vi.useFakeTimers();
    window.localStorage.setItem(V2_ANNOUNCEMENT_STORAGE_KEY, '1');
    render(<V2Announcement autoOpen />);

    act(() => {
      vi.advanceTimersByTime(900);
    });

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('reopens from the footer link event', async () => {
    render(<V2Announcement autoOpen={false} />);

    act(() => {
      openV2Announcement();
    });

    expect(
      await screen.findByRole('dialog', {
        name: /next version of manabi is on the way/i,
      }),
    ).toBeInTheDocument();

    const user = userEvent.setup();
    await user.click(
      screen.getByRole('button', { name: 'Close v2 announcement' }),
    );

    await waitFor(() => {
      expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    });
    expect(window.localStorage.getItem(V2_ANNOUNCEMENT_STORAGE_KEY)).toBe('1');
  });
});
