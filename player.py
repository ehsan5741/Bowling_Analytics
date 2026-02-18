from typing import Optional
from .data_fetch import _get_games
from .stats import _analyse_game, _aggregate, GameStats, AggregateStats
from .feedback import _generate_feedback

from dataclasses import dataclass, field
from collections import Counter
import statistics

@dataclass
class FeedbackReport:
    player_id: int
    aggregate: AggregateStats
    strengths: list[str]
    weaknesses: list[str]
    actionable_tips: list[str]
    per_game: list[GameStats] = field(default_factory=list)

class PlayerAnalytics:
    def __init__(self, player_id: int, game_type: Optional[str] = None, last_n: Optional[int] = None):
        self.player_id = player_id
        raw_games = _get_games(player_id, game_type=game_type, limit=last_n)
        if not raw_games:
            raise ValueError(f"No completed games found for player {player_id}.")
        self.per_game: list[GameStats] = [_analyse_game(g) for g in raw_games]

    def full_report(self) -> FeedbackReport:
        agg = _aggregate(self.per_game)
        strengths, weaknesses, tips = _generate_feedback(agg)
        return FeedbackReport(
            player_id=self.player_id,
            aggregate=agg,
            strengths=strengths,
            weaknesses=weaknesses,
            actionable_tips=tips,
            per_game=self.per_game,
        )
