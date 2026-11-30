import { afterEach, describe, expect, it, vi } from 'vitest';
import worker from './index';

function createContext(): { ctx: ExecutionContext; pending: Promise<unknown>[] } {
  const pending: Promise<unknown>[] = [];
  const ctx = {
    waitUntil(promise: Promise<unknown>) {
      pending.push(promise);
    },
    passThroughOnException() {},
  } as unknown as ExecutionContext;
  return { ctx, pending };
}

function scheduledCron(cron: string): ScheduledController {
  return { cron, scheduledTime: 0 } as unknown as ScheduledController;
}

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe('keepalive worker', () => {
  it('answers a manual visit with a 200 status page', async () => {
    const response = await worker.fetch();

    expect(response.status).toBe(200);
    expect(await response.text()).toBe('manabi-keepalive: ok\n');
  });

  it('pings only liveness every ten minutes', async () => {
    const fetchMock = vi.fn((_url: string, _init?: RequestInit) =>
      Promise.resolve(new Response('ok')),
    );
    vi.stubGlobal('fetch', fetchMock);
    const { ctx, pending } = createContext();

    await worker.scheduled(scheduledCron('*/10 * * * *'), { TARGET_URL: 'https://api.example' }, ctx);
    await Promise.all(pending);

    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(fetchMock.mock.calls[0][0]).toBe('https://api.example/api/health/live');
    expect(fetchMock.mock.calls[0][1]).toEqual({
      headers: { 'user-agent': 'manabi-keepalive/1.0' },
    });
  });

  it('pings readiness for the daily job and trims trailing slashes', async () => {
    const fetchMock = vi.fn((_url: string, _init?: RequestInit) =>
      Promise.resolve(new Response('ok')),
    );
    vi.stubGlobal('fetch', fetchMock);
    const { ctx, pending } = createContext();

    await worker.scheduled(scheduledCron('17 6 * * *'), { TARGET_URL: 'https://api.example///' }, ctx);
    await Promise.all(pending);

    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(fetchMock.mock.calls[0][0]).toBe('https://api.example/api/health/ready');
  });

  it('logs the upstream status', async () => {
    vi.stubGlobal('fetch', vi.fn(() => Promise.resolve(new Response('down', { status: 503 }))));
    const log = vi.spyOn(console, 'log').mockImplementation(() => {});
    const { ctx, pending } = createContext();

    await worker.scheduled(scheduledCron('17 6 * * *'), { TARGET_URL: 'https://api.example' }, ctx);
    await Promise.all(pending);

    expect(log).toHaveBeenCalledWith('/api/health/ready -> 503');
  });
});
