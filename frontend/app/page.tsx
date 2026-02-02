/** Landing page. */
import { getSession } from "@auth0/nextjs-auth0";
import Link from "next/link";
import { redirect } from "next/navigation";

export default async function Home() {
  const session = await getSession();

  if (session) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
        <div className="container mx-auto px-4 py-16">
          <div className="max-w-4xl mx-auto text-center">
            <h1 className="text-5xl font-bold text-gray-900 mb-4">
              Welcome to Training Platform
            </h1>
            <p className="text-xl text-gray-700 mb-8">
              Complete scenarios, earn points, and compete on the leaderboard!
            </p>

            <div className="flex gap-4 justify-center">
              <Link
                href="/play"
                className="px-8 py-3 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 transition-colors"
              >
                Play Scenarios
              </Link>
              <Link
                href="/leaderboard"
                className="px-8 py-3 bg-green-600 text-white rounded-lg font-semibold hover:bg-green-700 transition-colors"
              >
                View Leaderboard
              </Link>
              <Link
                href="/profile"
                className="px-8 py-3 bg-purple-600 text-white rounded-lg font-semibold hover:bg-purple-700 transition-colors"
              >
                My Profile
              </Link>
            </div>

            <div className="mt-8">
              <Link
                href="/api/auth/logout"
                className="text-gray-600 hover:text-gray-800"
              >
                Logout
              </Link>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
      <div className="text-center">
        <h1 className="text-5xl font-bold text-gray-900 mb-4">
          Gamified Training Platform
        </h1>
        <p className="text-xl text-gray-700 mb-8">
          Complete training scenarios and compete on the leaderboard
        </p>
        <Link
          href="/api/auth/login"
          className="inline-block px-8 py-3 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 transition-colors"
        >
          Login to Get Started
        </Link>
      </div>
    </div>
  );
}
