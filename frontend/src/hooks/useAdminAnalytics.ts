import { useQuery } from '@tanstack/react-query';
import {
  ApiError,
  getAdminAnalytics,
  type AdminAnalyticsOut,
} from '@/api/client';

export function useAdminAnalytics(
  period: AdminAnalyticsOut['period'],
  pageLimit: number,
  includeInternal = false,
  enabled = true,
) {
  return useQuery<AdminAnalyticsOut, ApiError>({
    queryKey: ['admin', 'analytics', period, pageLimit, includeInternal],
    queryFn: () => getAdminAnalytics(period, pageLimit, includeInternal),
    enabled,
    retry: false,
    refetchInterval: period === 'all' ? 60_000 : 10_000,
    refetchOnWindowFocus: true,
  });
}
