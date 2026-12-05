/**
 * Cloudflare Pages middleware: one canonical address for the site.
 *
 * `manabi-bsh.pages.dev` stays reachable because Cloudflare always serves a
 * Pages project on its generated hostname, but it is not the address users
 * should see or share. Anything requested on the legacy host is answered with
 * a permanent redirect to the custom domain, path and query preserved, so old
 * links, bookmarks and search results converge on one origin.
 *
 * `/api/*` is deliberately not redirected. A tab that was already open on the
 * legacy host keeps calling relative `/api/...` URLs; rewriting those to
 * another origin would turn same-origin requests into cross-origin ones and
 * lose the session cookie, so the proxy keeps serving them untouched.
 */

const CANONICAL_ORIGIN = 'https://manabi.is-a.software';

/** Only the production hostname; preview and branch aliases are left alone. */
const LEGACY_HOSTNAMES = new Set(['manabi-bsh.pages.dev']);

interface MiddlewareContext {
  request: Request;
  next: () => Promise<Response>;
}

export const onRequest = async ({
  request,
  next,
}: MiddlewareContext): Promise<Response> => {
  const incoming = new URL(request.url);
  if (!LEGACY_HOSTNAMES.has(incoming.hostname.toLowerCase())) return next();
  if (incoming.pathname === '/api' || incoming.pathname.startsWith('/api/')) {
    return next();
  }

  const target = new URL(`${incoming.pathname}${incoming.search}`, CANONICAL_ORIGIN);
  // 301 lets browsers and crawlers keep the new address; unsafe methods get the
  // method-preserving 308 so a stray POST is not silently turned into a GET.
  const status = request.method === 'GET' || request.method === 'HEAD' ? 301 : 308;
  return Response.redirect(target.toString(), status);
};
