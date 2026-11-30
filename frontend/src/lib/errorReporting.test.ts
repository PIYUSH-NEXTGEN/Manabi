import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

const fetchMock = vi.fn((_url: string, _init?: RequestInit) =>
  Promise.resolve(new Response(null, { status: 204 })),
);
const beaconMock = vi.fn(() => true);

function installBrowserStubs() {
  vi.stubGlobal('fetch', fetchMock);
  Object.defineProperty(window.navigator, 'sendBeacon', {
    configurable: true,
    value: beaconMock,
  });
}

async function loadReporting(production = true) {
  vi.stubEnv('PROD', production);
  vi.resetModules();
  return import('@/lib/errorReporting');
}

function lastPayload(): Record<string, unknown> {
  const body = fetchMock.mock.calls.at(-1)?.[1] as RequestInit | undefined;
  return JSON.parse(String(body?.body)) as Record<string, unknown>;
}

beforeEach(() => {
  window.history.pushState({}, '', '/');
  installBrowserStubs();
  // Force the fetch fallback so assertions can read a plain JSON body.
  beaconMock.mockReturnValue(false);
});

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
  vi.clearAllMocks();
});

describe('reportClientError', () => {
  it('does nothing outside a production build', async () => {
    const { reportClientError } = await loadReporting(false);

    reportClientError('error', new Error('boom'));

    expect(beaconMock).not.toHaveBeenCalled();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it('sends a bounded payload with the route ids collapsed', async () => {
    const { reportClientError } = await loadReporting();
    window.history.pushState({}, '', '/problems/42');

    reportClientError('error', new TypeError('cannot read x'));

    expect(beaconMock).toHaveBeenCalledTimes(1);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const payload = lastPayload();
    expect(payload.event).toBe('error');
    expect(payload.error_name).toBe('TypeError');
    expect(payload.message).toBe('cannot read x');
    expect(payload.route).toBe('/problems/:id');
    expect(payload.app_version).toBe('web');
  });

  it('truncates oversized messages and stacks', async () => {
    const { reportClientError } = await loadReporting();
    const error = new Error('x'.repeat(1200));
    error.stack = `Error: ${'y'.repeat(5000)}`;

    reportClientError('error', error);

    const payload = lastPayload();
    expect(String(payload.message)).toHaveLength(1000);
    expect(String(payload.stack).length).toBeLessThanOrEqual(4000);
  });

  it('deduplicates the same error on the same route', async () => {
    const { reportClientError } = await loadReporting();

    reportClientError('error', new Error('boom'));
    reportClientError('error', new Error('boom'));

    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it('falls back to fetch when sendBeacon is unavailable or refuses', async () => {
    beaconMock.mockReturnValue(false);
    const { reportClientError } = await loadReporting();

    reportClientError('unhandledrejection', new Error('later'));

    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(lastPayload().event).toBe('unhandledrejection');
  });

  it('uses sendBeacon when the browser accepts it', async () => {
    beaconMock.mockReturnValue(true);
    const { reportClientError } = await loadReporting();

    reportClientError('error', new Error('beacon'));

    expect(beaconMock).toHaveBeenCalledTimes(1);
    expect(fetchMock).not.toHaveBeenCalled();
  });
});

describe('installGlobalErrorReporting', () => {
  it('reports uncaught errors and installs listeners only once', async () => {
    const { installGlobalErrorReporting } = await loadReporting();

    installGlobalErrorReporting();
    installGlobalErrorReporting();
    window.dispatchEvent(
      new ErrorEvent('error', { error: new Error('uncaught'), message: 'uncaught' }),
    );

    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(lastPayload().event).toBe('error');
  });

  it('ignores resource-load error events without a message', async () => {
    const { installGlobalErrorReporting } = await loadReporting();

    installGlobalErrorReporting();
    window.dispatchEvent(new Event('error'));

    expect(fetchMock).not.toHaveBeenCalled();
  });
});
