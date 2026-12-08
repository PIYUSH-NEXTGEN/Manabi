import { useQuery } from '@tanstack/react-query';

export const GITHUB_REPO_URL = 'https://github.com/PIYUSH-NEXTGEN/Manabi';

const GITHUB_REPO_API =
  'https://api.github.com/repos/PIYUSH-NEXTGEN/Manabi';
const REFRESH_MS = 5 * 60_000;

interface GitHubRepo {
  stargazers_count?: number;
}

async function fetchGitHubStars(): Promise<number> {
  const response = await fetch(GITHUB_REPO_API, {
    headers: { Accept: 'application/vnd.github+json' },
  });

  if (!response.ok) {
    throw new Error(`GitHub stars request failed: ${response.status}`);
  }

  const repo = (await response.json()) as GitHubRepo;
  if (typeof repo.stargazers_count !== 'number') {
    throw new Error('GitHub response did not include stargazers_count');
  }

  return repo.stargazers_count;
}

export function useGitHubStars() {
  return useQuery({
    queryKey: ['github-stars', 'PIYUSH-NEXTGEN/Manabi'],
    queryFn: fetchGitHubStars,
    staleTime: REFRESH_MS,
    refetchInterval: REFRESH_MS,
    refetchOnWindowFocus: true,
    retry: 1,
  });
}
