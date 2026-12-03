import type { ElementType, ReactNode } from 'react';
import { motion, useReducedMotion } from 'motion/react';

const EASE = [0.22, 1, 0.36, 1] as const;

const container = (delay: number, stagger: number) => ({
  hidden: {},
  show: {
    transition: {
      delayChildren: delay,
      staggerChildren: stagger,
    },
  },
});

const item = {
  hidden: { y: '110%' },
  show: {
    y: '0%',
    transition: { duration: 0.55, ease: EASE },
  },
};

interface StaggerTextProps {
  text: string;
  as?: ElementType;
  className?: string;
  id?: string;
  delay?: number;
  stagger?: number;
  children?: ReactNode;
}

/**
 * Vengeance UI's StaggerText, adapted to preserve a clean accessible name and
 * to fall back to plain text under reduced motion.
 */
export function StaggerText({
  text,
  as: Component = 'span',
  className,
  id,
  delay = 0,
  stagger = 0.035,
}: StaggerTextProps) {
  const reduced = useReducedMotion();
  const words = text.split(' ');

  if (reduced) {
    return (
      <Component id={id} className={className}>
        {text}
      </Component>
    );
  }

  return (
    <Component id={id} className={className} aria-label={text}>
      <motion.span
        variants={container(delay, stagger)}
        initial="hidden"
        whileInView="show"
        viewport={{ once: true, amount: 0.5 }}
        className="inline-block"
      >
        {words.map((word, index) => (
          <span
            key={`${word}-${index}`}
            aria-hidden
            className="inline-block overflow-hidden align-bottom"
          >
            <motion.span variants={item} className="inline-block will-change-transform">
              {word}
            </motion.span>
            {index < words.length - 1 ? '\u00A0' : null}
          </span>
        ))}
      </motion.span>
    </Component>
  );
}
