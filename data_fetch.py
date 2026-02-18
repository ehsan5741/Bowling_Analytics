from typing import Optional

def _get_games(player_id: int, game_type: str | None = None, limit: int | None = None):
    """Return a queryset of completed games for a player."""
    from game.models import Game  # adjust import path to match your project
    qs = Game.objects.filter(player_id=player_id, is_complete=True).order_by("-date")
    if game_type:
        qs = qs.filter(game_type=game_type)
    if limit:
        qs = qs[:limit]
    return list(qs)

def _get_frames(game):
    return list(game.frames.order_by("number"))

def _get_throws(frame):
    return list(frame.throws.order_by("throw_number"))
