import { StatsCounter } from '@/components/vengeance';

export function CountUp({ value }: { value: number }) {
  return <StatsCounter value={value} duration={0.7} />;
}
