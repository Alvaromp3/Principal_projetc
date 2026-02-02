/** TypeScript type definitions for the application. */

export interface User {
  _id: string;
  auth0_sub: string;
  name: string;
  email: string;
  picture: string;
  created_at: string;
  last_login_at: string;
  total_score: number;
  games_played: number;
}

export interface Scenario {
  _id: string;
  scenario_id: string;
  title: string;
  difficulty: number;
  time_limit_seconds: number;
  prompt: string;
  created_at: string;
}

export interface ScoreSubmission {
  scenario_id: string;
  completion_time_seconds: number;
  client_answers?: Record<string, any>;
}

export interface ScoreResponse {
  score_delta: number;
  total_score: number;
}

export interface LeaderboardEntry {
  rank: number;
  name: string;
  picture: string;
  total_score: number;
  games_played: number;
}

export interface ScoreEvent {
  _id: string;
  auth0_sub: string;
  scenario_id: string;
  score_delta: number;
  created_at: string;
  metadata: Record<string, any>;
}
