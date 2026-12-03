import {
  useEffect,
  useRef,
  type AnchorHTMLAttributes,
} from 'react';
import { Link } from 'react-router-dom';
import { cx } from '@/lib/cx';

const GLYPHS = '.,:-+=*!?#$%@0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const WAVE_MS = 900;
const TICK_MS = 40;

interface AsciiGlitchLinkProps
  extends Omit<AnchorHTMLAttributes<HTMLAnchorElement>, 'href' | 'children'> {
  text: string;
  to?: string;
  href?: string;
  duration?: number;
}

/**
 * Vengeance UI's AsciiGlitchRipple, adapted as a router-aware link. The text is
 * still the link's accessible name; only the visible characters scramble.
 */
export function AsciiGlitchLink({
  text,
  to,
  href,
  duration = WAVE_MS,
  className,
  ...rest
}: AsciiGlitchLinkProps) {
  const anchorRef = useRef<HTMLAnchorElement>(null);
  const stateRef = useRef({
    frame: 0,
    active: false,
    origin: Math.floor(text.length / 2),
    startedAt: 0,
    lastWaveAt: 0,
  });

  useEffect(() => {
    const element = anchorRef.current;
    if (!element) return;

    const chars = Array.from(text);
    const scramble = (origin: number, elapsed: number) => {
      const radius = (elapsed / duration) * (chars.length + 4);
      return chars
        .map((character, index) => {
          if (character === ' ') return ' ';
          const distance = Math.abs(index - origin);
          if (distance > radius) return character;
          const fade = Math.max(0, 1 - distance / Math.max(radius, 1));
          if (fade < 0.18) return character;
          const glyph = GLYPHS[
            (index * 3 + Math.floor(elapsed / TICK_MS)) % GLYPHS.length
          ];
          return glyph;
        })
        .join('');
    };

    const tick = () => {
      const state = stateRef.current;
      const elapsed = Date.now() - state.startedAt;
      if (elapsed >= duration) {
        element.textContent = text;
        state.active = false;
        state.frame = 0;
        return;
      }
      element.textContent = scramble(state.origin, elapsed);
      state.frame = window.requestAnimationFrame(tick);
    };

    const startWave = (clientX?: number) => {
      const state = stateRef.current;
      const rect = element.getBoundingClientRect();
      if (clientX != null && rect.width > 0) {
        const ratio = Math.min(
          Math.max((clientX - rect.left) / rect.width, 0),
          1,
        );
        state.origin = Math.round(ratio * (chars.length - 1));
      }
      state.startedAt = Date.now();
      state.lastWaveAt = state.startedAt;
      if (state.active) return;
      state.active = true;
      state.frame = window.requestAnimationFrame(tick);
    };

    const stop = () => {
      const state = stateRef.current;
      if (state.frame) window.cancelAnimationFrame(state.frame);
      state.frame = 0;
      state.active = false;
      element.textContent = text;
    };

    const onEnter = (event: MouseEvent) => startWave(event.clientX);
    const onMove = (event: MouseEvent) => {
      const now = Date.now();
      if (now - stateRef.current.lastWaveAt < 90) return;
      startWave(event.clientX);
    };

    element.addEventListener('mouseenter', onEnter);
    element.addEventListener('mousemove', onMove);
    element.addEventListener('mouseleave', stop);
    return () => {
      element.removeEventListener('mouseenter', onEnter);
      element.removeEventListener('mousemove', onMove);
      element.removeEventListener('mouseleave', stop);
      stop();
    };
  }, [duration, text]);

  const classes = cx('inline-block cursor-pointer select-none', className);
  const body = (
    <span aria-hidden>{text}</span>
  );

  if (to) {
    return (
      <Link
        ref={anchorRef}
        to={to}
        aria-label={text}
        className={classes}
        {...rest}
      >
        {body}
      </Link>
    );
  }

  return (
    <a
      ref={anchorRef}
      href={href}
      aria-label={text}
      className={classes}
      {...rest}
    >
      {body}
    </a>
  );
}
