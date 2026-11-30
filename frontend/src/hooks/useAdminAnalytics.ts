import { useQuery } from '@tanstack/react-query';
import {
  ApiError,
  getAdminAnalytics,
  type AdminAnalyticsOut,
} from '@/api/client';

export function useAdminAnalytics(
  period: AdminAnalyticsOut['period'],
  enabled = true,
) {
  return useQuery<AdminAnalyticsOut, ApiError>({
    queryKey: ['admin', 'analytics', period],
    queryFn: () => getAdminAnalytics(period),
    enabled,
    retry: false,
    refetchInterval: 60_000,
    refetchOnWindowFocus: true,
  });
}
