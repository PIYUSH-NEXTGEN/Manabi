import { lazy, Suspense, useEffect } from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import { MotionConfig } from 'motion/react';
import { Nav } from './Nav';
import { Footer } from './Footer';
import { GitHubStarButton } from '@/components/home/GitHubStarButton';
import { ConsentBanner } from '@/components/analytics/ConsentBanner';
import { MascotArcade } from '@/components/mascot';
import { clearDiscoverSeeds } from '@/lib/discoverSeed';
import { usePresence } from '@/hooks/usePresence';

// The chat panel carries the markdown renderer (react-markdown and its parser
// chain, ~36 kB gzipped). Nobody needs it until they ask a question, so it is
// loaded on demand rather than with the page. The trade is that the floating
// trigger shows up a moment after first paint instead of with it.
const ChatWidget = lazy(() =>
  import('@/components/chat/ChatWidget').then((m) => ({
    default: m.ChatWidget,
  })),
);

export function AppLayout() {
  const { pathname } = useLocation();
  // The homepage hero runs edge to edge behind the navigation.
  const overlayNav = pathname === '/';
  // Keep the presence heartbeat running on every page so the online and
  // all-time visitor counters describe the whole site, not just the home page.
  usePresence();

  useEffect(() => {
    if (!pathname.startsWith('/problems')) clearDiscoverSeeds();
  }, [pathname]);

  return (
    <MotionConfig reducedMotion="user">
      <div className="relative flex min-h-screen flex-col bg-paper text-ink">
        <Nav overlay={overlayNav} />
        {overlayNav ? (
          <div className="pointer-events-none absolute inset-x-0 top-6 z-40 hidden px-5 sm:px-6 lg:block lg:px-8">
            <div className="mx-auto flex w-full max-w-[1220px] justify-end lg:h-14 lg:items-center">
              <GitHubStarButton className="pointer-events-auto" />
            </div>
          </div>
        ) : null}
        <div className="flex-1">
          <Outlet />
        </div>
        <div className="relative">
          <Footer />
          {pathname === '/' ? (
            <div className="pointer-events-none absolute inset-x-0 top-0 z-10 flex justify-end pr-[4%]">
              <MascotArcade className="pointer-events-auto w-24 -translate-y-full sm:w-32 md:w-36" />
            </div>
          ) : null}
        </div>
        <ConsentBanner />
        <Suspense fallback={null}>
          <ChatWidget />
        </Suspense>
      </div>
    </MotionConfig>
  );
}
