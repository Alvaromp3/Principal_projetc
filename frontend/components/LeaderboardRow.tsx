/** Leaderboard row component. */
import { LeaderboardEntry } from "@/types";
import Image from "next/image";

interface LeaderboardRowProps {
  entry: LeaderboardEntry;
}

export default function LeaderboardRow({ entry }: LeaderboardRowProps) {
  return (
    <div className="flex items-center gap-4 p-4 border-b hover:bg-gray-50">
      <div className="w-12 text-center font-bold text-lg">{entry.rank}</div>
      <div className="flex-shrink-0">
        {entry.picture ? (
          <Image
            src={entry.picture}
            alt={entry.name}
            width={48}
            height={48}
            className="rounded-full"
          />
        ) : (
          <div className="w-12 h-12 rounded-full bg-gray-300 flex items-center justify-center">
            <span className="text-gray-600">
              {entry.name.charAt(0).toUpperCase()}
            </span>
          </div>
        )}
      </div>
      <div className="flex-1">
        <div className="font-semibold">{entry.name}</div>
        <div className="text-sm text-gray-600">
          {entry.games_played} game{entry.games_played !== 1 ? "s" : ""} played
        </div>
      </div>
      <div className="text-right">
        <div className="font-bold text-lg">{entry.total_score.toLocaleString()}</div>
        <div className="text-sm text-gray-600">points</div>
      </div>
    </div>
  );
}
