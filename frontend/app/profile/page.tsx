/** User profile page. */
"use client";

import { useEffect, useState } from "react";
import { useUser } from "@auth0/nextjs-auth0/client";
import { useRouter } from "next/navigation";
import { User } from "@/types";
import { api, ApiError } from "@/lib/api";
import LoadingSpinner from "@/components/LoadingSpinner";
import ErrorMessage from "@/components/ErrorMessage";
import Image from "next/image";

export default function ProfilePage() {
  const { user: auth0User, isLoading: userLoading } = useUser();
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!userLoading && !auth0User) {
      router.push("/api/auth/login");
      return;
    }

    if (auth0User) {
      loadUser();
    }
  }, [auth0User, userLoading, router]);

  const loadUser = async () => {
    try {
      setLoading(true);
      setError(null);

      const response = await fetch("/api/auth/me");
      const session = await response.json();
      const accessToken = session.accessToken;

      if (!accessToken) {
        throw new Error("No access token available");
      }

      const data = await api.getMe(accessToken);
      setUser(data);
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Failed to load profile. Please try again."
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

  if (!user) {
    return (
      <div className="container mx-auto px-4 py-8">
        {error && <ErrorMessage message={error} onRetry={loadUser} />}
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">My Profile</h1>
      {error && <ErrorMessage message={error} onRetry={loadUser} />}
      <div className="bg-white rounded-lg shadow-lg p-8 max-w-2xl">
        <div className="flex items-center gap-6 mb-6">
          {user.picture ? (
            <Image
              src={user.picture}
              alt={user.name}
              width={96}
              height={96}
              className="rounded-full"
            />
          ) : (
            <div className="w-24 h-24 rounded-full bg-gray-300 flex items-center justify-center">
              <span className="text-3xl text-gray-600">
                {user.name.charAt(0).toUpperCase()}
              </span>
            </div>
          )}
          <div>
            <h2 className="text-2xl font-bold">{user.name}</h2>
            <p className="text-gray-600">{user.email}</p>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-6 mb-6">
          <div className="bg-blue-50 rounded-lg p-4">
            <div className="text-sm text-gray-600 mb-1">Total Score</div>
            <div className="text-3xl font-bold text-blue-600">
              {user.total_score.toLocaleString()}
            </div>
          </div>
          <div className="bg-green-50 rounded-lg p-4">
            <div className="text-sm text-gray-600 mb-1">Games Played</div>
            <div className="text-3xl font-bold text-green-600">
              {user.games_played}
            </div>
          </div>
        </div>

        <div className="text-sm text-gray-600">
          <p>Member since: {new Date(user.created_at).toLocaleDateString()}</p>
          <p>Last login: {new Date(user.last_login_at).toLocaleDateString()}</p>
        </div>
      </div>
    </div>
  );
}
