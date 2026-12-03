import { useEffect, useRef, useState } from 'react';
import {
  useInView,
  useMotionValue,
  useReducedMotion,
  useSpring,
} from 'motion/react';
import { cx } from '@/lib/cx';

interface StatsCounterProps {
  value: number;
  duration?: number;
  prefix?: string;
  suffix?: string;
  decimals?: number;
  className?: string;
}

/**
 * Vengeance UI's StatsCounter, adapted to the Manabi motion setup.
 * The number springs up once when it scrolls into view.
 */
export function StatsCounter({
  value,
  duration = 1.1,
  prefix = '',
  suffix = '',
  decimals = 0,
  className,
}: StatsCounterProps) {
  const reduced = useReducedMotion();
  const ref = useRef<HTMLSpanElement>(null);
  const inView = useInView(ref, { once: true, amount: 0.5 });
  const motionValue = useMotionValue(0);
  const springValue = useSpring(motionValue, {
    duration: Math.max(0.2, duration) * 1000,
    bounce: 0,
  });
  const [displayValue, setDisplayValue] = useState(0);

  useEffect(() => {
    if (inView) motionValue.set(value);
  }, [inView, motionValue, value]);

  useEffect(() => {
    if (reduced) {
      setDisplayValue(value);
      return;
    }
    return springValue.on('change', (latest) => {
      setDisplayValue(latest);
    });
  }, [reduced, springValue, value]);

  return (
    <span ref={ref} className={cx('tabular-nums', className)}>
      <span className="sr-only">
        {prefix}
        {value.toFixed(decimals)}
        {suffix}
      </span>
      <span aria-hidden>
        {prefix}
        {displayValue.toFixed(decimals)}
        {suffix}
      </span>
    </span>
  );
}
