from dataclasses import dataclass, field
from typing import Optional, List
from collections import Counter
import statistics

from .data_fetch import _get_frames, _get_throws

# ── Dataclasses ───────────────────────────────────────────────

@dataclass
class GameStats:
    game_id: int
    game_type: str
    date: str
    total_score: int
    strikes: int
    spares: int
    open_frames: int
    spare_conversion_rate: Optional[float]
    pocket_hits: int
    fouls: int
    first_ball_avg: float
    frame_scores: List[int]
    split_frames: List[int]
    missed_spare_pins: List[int]

@dataclass
class AggregateStats:
    game_count: int
    avg_score: float
    high_score: int
    low_score: int
    score_stddev: float
    avg_strikes_per_game: float
    avg_spares_per_game: float
    avg_open_frames_per_game: float
    avg_spare_conversion_rate: float
    avg_pocket_hit_rate: float
    avg_fouls_per_game: float
    avg_first_ball: float
    score_trend: List[float]
    strike_trend: List[float]
    consistency_score: float
    most_common_leave: List[tuple]

# ── Analysis helpers ─────────────────────────────────────────

SPLIT_COMBINATIONS = {
    frozenset({7, 10}),
    frozenset({4, 6}),
    frozenset({4, 7, 10}),
    frozenset({6, 7, 10}),
    frozenset({4, 6, 7, 10}),
    frozenset({5, 7}),
    frozenset({5, 10}),
    frozenset({8, 10}),
    frozenset({7, 9}),
}

def _is_split(knocked_first: list[int]) -> bool:
    remaining = set(range(1, 11)) - set(knocked_first)
    return remaining in SPLIT_COMBINATIONS or (
        1 not in remaining and len(remaining) >= 2
        and frozenset(remaining) in SPLIT_COMBINATIONS
    )

def _rolling_avg(values: list[float], window: int = 5) -> list[float]:
    result = []
    for i in range(len(values)):
        chunk = values[max(0, i - window + 1): i + 1]
        result.append(round(sum(chunk) / len(chunk), 1))
    return result

def _analyse_game(game) -> GameStats:
    frames = _get_frames(game)
    frame_scores, split_frames, missed_spare_pins = [], [], []

    for frame in frames:
        frame_scores.append(frame.frame_score)
        throws = _get_throws(frame)

        if throws and not frame.is_strike:
            first_knocked = throws[0].knocked_pins if throws[0].knocked_pins else []
            if _is_split(first_knocked):
                split_frames.append(frame.number)

        if not frame.is_strike and not frame.is_spare and len(throws) >= 2:
            pins_left = 10 - throws[0].pin_count
            if pins_left > 0:
                missed_spare_pins.append(pins_left)

    open_frames = 10 - game.strike_count - game.spare_count

    return GameStats(
        game_id=game.id,
        game_type=game.game_type,
        date=str(game.date.date()),
        total_score=game.total_score,
        strikes=game.strike_count,
        spares=game.spare_count,
        open_frames=open_frames,
        spare_conversion_rate=game.spare_conversion_rate,
        pocket_hits=game.pocket_hit_count,
        fouls=game.foul_count,
        first_ball_avg=float(game.first_ball_avg),
        frame_scores=frame_scores,
        split_frames=split_frames,
        missed_spare_pins=missed_spare_pins,
    )

def _aggregate(game_stats: list[GameStats]) -> AggregateStats:
    n = len(game_stats)
    scores = [g.total_score for g in game_stats]
    strikes = [g.strikes for g in game_stats]
    spares = [g.spares for g in game_stats]
    opens = [g.open_frames for g in game_stats]
    scr_list = [g.spare_conversion_rate for g in game_stats if g.spare_conversion_rate is not None]
    pocket_rates = [g.pocket_hits / 10 * 100 for g in game_stats]
    fouls = [g.fouls for g in game_stats]
    fb_avgs = [g.first_ball_avg for g in game_stats]

    leave_counter: Counter = Counter()
    for g in game_stats:
        for pins in g.missed_spare_pins:
            leave_counter[str(pins)] += 1

    stddev = statistics.stdev(scores) if n > 1 else 0.0
    consistency = max(0.0, round(100 - stddev, 1))

    return AggregateStats(
        game_count=n,
        avg_score=round(statistics.mean(scores), 1),
        high_score=max(scores),
        low_score=min(scores),
        score_stddev=round(stddev, 1),
        avg_strikes_per_game=round(statistics.mean(strikes), 2),
        avg_spares_per_game=round(statistics.mean(spares), 2),
        avg_open_frames_per_game=round(statistics.mean(opens), 2),
        avg_spare_conversion_rate=round(statistics.mean(scr_list), 1) if scr_list else 0.0,
        avg_pocket_hit_rate=round(statistics.mean(pocket_rates), 1),
        avg_fouls_per_game=round(statistics.mean(fouls), 2),
        avg_first_ball=round(statistics.mean(fb_avgs), 2),
        score_trend=_rolling_avg(scores),
        strike_trend=_rolling_avg([float(s) for s in strikes]),
        consistency_score=consistency,
        most_common_leave=leave_counter.most_common(5),
    )
