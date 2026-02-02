/** Scenario card component. */
"use client";

import { Scenario } from "@/types";

interface ScenarioCardProps {
  scenario: Scenario;
  onSelect: (scenario: Scenario) => void;
  disabled?: boolean;
}

export default function ScenarioCard({
  scenario,
  onSelect,
  disabled = false,
}: ScenarioCardProps) {
  return (
    <div
      className={`border rounded-lg p-6 shadow-md hover:shadow-lg transition-shadow ${
        disabled ? "opacity-50 cursor-not-allowed" : "cursor-pointer"
      }`}
      onClick={() => !disabled && onSelect(scenario)}
    >
      <h3 className="text-xl font-bold mb-2">{scenario.title}</h3>
      <div className="flex gap-4 mb-3 text-sm text-gray-600">
        <span>Difficulty: {scenario.difficulty}/10</span>
        <span>Time Limit: {scenario.time_limit_seconds}s</span>
      </div>
      <p className="text-gray-700">{scenario.prompt}</p>
    </div>
  );
}
