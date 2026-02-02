/** Leaderboard page. */
"use client";

import { useEffect, useState } from "react";
import { useUser } from "@auth0/nextjs-auth0/client";
import { useRouter } from "next/navigation";
import { LeaderboardEntry } from "@/types";
import { api, ApiError } from "@/lib/api";
import LeaderboardRow from "@/components/LeaderboardRow";
import LoadingSpinner from "@/components/LoadingSpinner";
import ErrorMessage from "@/components/ErrorMessage";

export default function LeaderboardPage() {
  const { user, isLoading: userLoading } = useUser();
  const router = useRouter();
  const [leaderboard, setLeaderboard] = useState<LeaderboardEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!userLoading && !user) {
      router.push("/api/auth/login");
      return;
    }

    if (user) {
      loadLeaderboard();
    }
  }, [user, userLoading, router]);

  const loadLeaderboard = async () => {
    try {
      setLoading(true);
      setError(null);

      const response = await fetch("/api/auth/me");
      const session = await response.json();
      const accessToken = session.accessToken;

      if (!accessToken) {
        throw new Error("No access token available");
      }

      const data = await api.getLeaderboard(accessToken, 20);
      setLeaderboard(data);
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Failed to load leaderboard. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  if (userLoading || loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <LoadingSpinner />
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">Leaderboard</h1>
      {error && <ErrorMessage message={error} onRetry={loadLeaderboard} />}
      <div className="bg-white rounded-lg shadow-lg overflow-hidden">
        {leaderboard.length === 0 ? (
          <div className="p-8 text-center text-gray-600">
            No scores yet. Be the first to complete a scenario!
          </div>
        ) : (
          <div>
            <div className="bg-gray-100 px-4 py-2 font-semibold flex items-center gap-4">
              <div className="w-12 text-center">Rank</div>
              <div className="w-12"></div>
              <div className="flex-1">Player</div>
              <div className="text-right">Score</div>
            </div>
            {leaderboard.map((entry) => (
              <LeaderboardRow key={entry.rank} entry={entry} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
