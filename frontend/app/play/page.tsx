/** Play scenarios page. */
"use client";

import { useEffect, useState } from "react";
import { useUser } from "@auth0/nextjs-auth0/client";
import { useRouter } from "next/navigation";
import { Scenario, ScoreSubmission } from "@/types";
import { api, ApiError } from "@/lib/api";
import ScenarioCard from "@/components/ScenarioCard";
import LoadingSpinner from "@/components/LoadingSpinner";
import ErrorMessage from "@/components/ErrorMessage";

export default function PlayPage() {
  const { user, isLoading: userLoading } = useUser();
  const router = useRouter();
  const [scenarios, setScenarios] = useState<Scenario[]>([]);
  const [selectedScenario, setSelectedScenario] = useState<Scenario | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [timer, setTimer] = useState<number>(0);
  const [timerActive, setTimerActive] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    if (!userLoading && !user) {
      router.push("/api/auth/login");
      return;
    }

    if (user) {
      loadScenarios();
    }
  }, [user, userLoading, router]);

  const loadScenarios = async () => {
    try {
      setLoading(true);
      setError(null);
      // Get access token from session
      const response = await fetch("/api/auth/me");
      const session = await response.json();
      const accessToken = session.accessToken;

      if (!accessToken) {
        throw new Error("No access token available");
      }

      const data = await api.getScenarios(accessToken);
      setScenarios(data);
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Failed to load scenarios. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const startScenario = (scenario: Scenario) => {
    setSelectedScenario(scenario);
    setTimer(0);
    setTimerActive(true);
  };

  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (timerActive) {
      interval = setInterval(() => {
        setTimer((prev) => prev + 0.1);
      }, 100);
    }
    return () => clearInterval(interval);
  }, [timerActive]);

  const completeScenario = async () => {
    if (!selectedScenario) return;

    try {
      setSubmitting(true);
      setError(null);

      const response = await fetch("/api/auth/me");
      const session = await response.json();
      const accessToken = session.accessToken;

      if (!accessToken) {
        throw new Error("No access token available");
      }

      const submission: ScoreSubmission = {
        scenario_id: selectedScenario.scenario_id,
        completion_time_seconds: Math.round(timer * 10) / 10,
      };

      const result = await api.submitScore(accessToken, submission);
      alert(
        `Scenario completed! You earned ${result.score_delta} points. Total score: ${result.total_score}`
      );

      // Reset
      setSelectedScenario(null);
      setTimer(0);
      setTimerActive(false);
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Failed to submit score. Please try again."
      );
    } finally {
      setSubmitting(false);
    }
  };

  if (userLoading || loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <LoadingSpinner />
      </div>
    );
  }

  if (selectedScenario) {
    return (
      <div className="container mx-auto px-4 py-8">
        <button
          onClick={() => {
            setSelectedScenario(null);
            setTimer(0);
            setTimerActive(false);
          }}
          className="mb-4 text-blue-600 hover:text-blue-800"
        >
          ← Back to Scenarios
        </button>

        <div className="max-w-3xl mx-auto">
          <h1 className="text-3xl font-bold mb-4">{selectedScenario.title}</h1>
          <div className="bg-white rounded-lg shadow-lg p-6 mb-4">
            <p className="text-lg mb-4">{selectedScenario.prompt}</p>
            <div className="flex justify-between items-center mb-4">
              <div>
                <span className="text-gray-600">Time Limit: </span>
                <span className="font-semibold">
                  {selectedScenario.time_limit_seconds}s
                </span>
              </div>
              <div>
                <span className="text-gray-600">Elapsed: </span>
                <span className="font-semibold text-blue-600">
                  {timer.toFixed(1)}s
                </span>
              </div>
            </div>
            <button
              onClick={completeScenario}
              disabled={submitting}
              className="w-full py-3 bg-green-600 text-white rounded-lg font-semibold hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {submitting ? "Submitting..." : "Complete Scenario"}
            </button>
          </div>
          {error && <ErrorMessage message={error} />}
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">Select a Scenario</h1>
      {error && <ErrorMessage message={error} onRetry={loadScenarios} />}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {scenarios.map((scenario) => (
          <ScenarioCard
            key={scenario.scenario_id}
            scenario={scenario}
            onSelect={startScenario}
          />
        ))}
      </div>
    </div>
  );
}
