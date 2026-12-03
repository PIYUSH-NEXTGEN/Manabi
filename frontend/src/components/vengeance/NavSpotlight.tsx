import { useEffect, useRef } from 'react';

/**
 * Vengeance UI's SpotlightNav, adapted to decorate the existing navigation
 * instead of replacing it. The component owns only the pointer tracking and
 * sets CSS variables on its parent nav.
 */
export function NavSpotlight() {
  const anchorRef = useRef<HTMLSpanElement>(null);

  useEffect(() => {
    const nav = anchorRef.current?.parentElement;
    if (!nav) return;

    nav.classList.add('nav-spotlight');

    const onMove = (event: PointerEvent) => {
      const rect = nav.getBoundingClientRect();
      nav.style.setProperty('--nav-spotlight-x', `${event.clientX - rect.left}px`);
      nav.style.setProperty('--nav-spotlight-y', `${event.clientY - rect.top}px`);
      nav.style.setProperty('--nav-spotlight-opacity', '1');
    };

    const onLeave = () => {
      nav.style.setProperty('--nav-spotlight-opacity', '0');
    };

    nav.addEventListener('pointermove', onMove);
    nav.addEventListener('pointerleave', onLeave);

    return () => {
      nav.removeEventListener('pointermove', onMove);
      nav.removeEventListener('pointerleave', onLeave);
      nav.classList.remove('nav-spotlight');
      nav.style.removeProperty('--nav-spotlight-x');
      nav.style.removeProperty('--nav-spotlight-y');
      nav.style.removeProperty('--nav-spotlight-opacity');
    };
  }, []);

  return <span ref={anchorRef} aria-hidden className="hidden" />;
}
