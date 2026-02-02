/** Type-safe API client for backend communication. */
import { User, Scenario, ScoreSubmission, ScoreResponse, LeaderboardEntry } from "@/types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:5000";

class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public data?: any
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function fetchWithAuth<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  // Get access token from session (will be handled by server-side)
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new ApiError(
      errorData.message || `HTTP error! status: ${response.status}`,
      response.status,
      errorData
    );
  }

  return response.json();
}

// Server-side API client (for use in server components/API routes)
export async function getApiClient(accessToken: string) {
  return {
    async get<T>(endpoint: string): Promise<T> {
      return fetchWithAuth<T>(endpoint, {
        headers: {
          Authorization: `Bearer ${accessToken}`,
        },
      });
    },

    async post<T>(endpoint: string, data?: any): Promise<T> {
      return fetchWithAuth<T>(endpoint, {
        method: "POST",
        body: data ? JSON.stringify(data) : undefined,
        headers: {
          Authorization: `Bearer ${accessToken}`,
        },
      });
    },
  };
}

// Client-side API functions (for use in client components)
export const api = {
  async getMe(accessToken: string): Promise<User> {
    const client = await getApiClient(accessToken);
    return client.get<User>("/api/me");
  },

  async getScenarios(accessToken: string): Promise<Scenario[]> {
    const client = await getApiClient(accessToken);
    return client.get<Scenario[]>("/api/scenarios");
  },

  async submitScore(
    accessToken: string,
    submission: ScoreSubmission
  ): Promise<ScoreResponse> {
    const client = await getApiClient(accessToken);
    return client.post<ScoreResponse>("/api/score", submission);
  },

  async getLeaderboard(
    accessToken: string,
    limit: number = 20
  ): Promise<LeaderboardEntry[]> {
    const client = await getApiClient(accessToken);
    return client.get<LeaderboardEntry[]>(`/api/leaderboard?limit=${limit}`);
  },
};

export { ApiError };
