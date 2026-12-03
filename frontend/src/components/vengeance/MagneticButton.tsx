import { forwardRef, type ButtonHTMLAttributes } from 'react';
import { motion, type HTMLMotionProps } from 'motion/react';
import { usePrefersReducedMotion } from '@/lib/usePrefersReducedMotion';

/**
 * Vengeance UI's AnimatedButton, reduced to the motion contract so Manabi's
 * pill surface and typography stay in the design primitives.
 */
export const MagneticButton = forwardRef<
  HTMLButtonElement,
  ButtonHTMLAttributes<HTMLButtonElement>
>(function MagneticButton({ disabled, ...rest }, ref) {
  const reduced = usePrefersReducedMotion();
  const canMove = !reduced && !disabled;
  const motionProps = rest as HTMLMotionProps<'button'>;

  return (
    <motion.button
      ref={ref}
      disabled={disabled}
      whileHover={canMove ? { scale: 1.015 } : undefined}
      whileTap={canMove ? { scale: 0.97 } : undefined}
      transition={{ type: 'spring', stiffness: 500, damping: 30, mass: 0.5 }}
      {...motionProps}
    />
  );
});
