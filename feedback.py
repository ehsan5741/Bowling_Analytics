def _generate_feedback(agg):
    strengths, weaknesses, tips = [], [], []

    # SCORE LEVEL
    if agg.avg_score >= 200:
        strengths.append(f"Elite average of {agg.avg_score} — top tier performance.")
    elif agg.avg_score >= 175:
        strengths.append(f"Strong average of {agg.avg_score} — above recreational level.")
    elif agg.avg_score >= 150:
        weaknesses.append(f"Average score of {agg.avg_score} has room to grow.")
        tips.append("Focus on converting single-pin spares to push your average past 175.")
    else:
        weaknesses.append(f"Average score of {agg.avg_score} suggests fundamentals need work.")
        tips.append("Work with a coach on consistent ball speed and targeting.")

    # STRIKE RATE
    if agg.avg_strikes_per_game >= 6:
        strengths.append(f"Excellent strike rate ({agg.avg_strikes_per_game}/game) — strong power game.")
    elif agg.avg_strikes_per_game >= 4:
        strengths.append(f"Decent strike rate ({agg.avg_strikes_per_game}/game).")
    else:
        weaknesses.append(f"Low strike rate ({agg.avg_strikes_per_game}/game).")
        tips.append("Move your target 1–2 boards towards your strike pocket to improve first-ball entry angle.")

    # SPARE CONVERSION
    if agg.avg_spare_conversion_rate >= 80:
        strengths.append(f"Excellent spare shooting ({agg.avg_spare_conversion_rate}% conversion).")
    elif agg.avg_spare_conversion_rate >= 65:
        weaknesses.append(f"Spare conversion at {agg.avg_spare_conversion_rate}% — solid but improvable.")
        tips.append("Practice the 3-6-9 spare system to systematically cover corner pins.")
    else:
        weaknesses.append(f"Spare conversion is low ({agg.avg_spare_conversion_rate}%) — major scoring leak.")
        tips.append("Dedicate one full practice session per week to spare shooting only.")
        tips.append("Use a plastic/polyester ball for corner-pin spares to reduce hook and improve accuracy.")

    # POCKET HIT RATE
    if agg.avg_pocket_hit_rate >= 70:
        strengths.append(f"High pocket hit rate ({agg.avg_pocket_hit_rate}%) — good targeting.")
    elif agg.avg_pocket_hit_rate < 50:
        weaknesses.append(f"Pocket hit rate is {agg.avg_pocket_hit_rate}% — aim consistency needs work.")
        tips.append("Record your approach from behind to check for consistent release point.")

    # CONSISTENCY
    if agg.consistency_score >= 90:
        strengths.append(f"Very consistent performer (score std dev: {agg.score_stddev}).")
    elif agg.consistency_score < 75:
        weaknesses.append(f"High game-to-game variance (std dev: {agg.score_stddev}) suggests mental or physical inconsistency.")
        tips.append("Develop a consistent pre-shot routine to reduce variance under pressure.")

    # FOULS
    if agg.avg_fouls_per_game > 0.5:
        weaknesses.append(f"Averaging {agg.avg_fouls_per_game} fouls/game — footwork issue.")
        tips.append("Place a small marker on the approach 2 feet behind the foul line to calibrate your walk length.")

    # FIRST BALL AVG
    if agg.avg_first_ball >= 8.5:
        strengths.append(f"Excellent first-ball pin count ({agg.avg_first_ball} avg).")
    elif agg.avg_first_ball < 7.0:
        weaknesses.append(f"First-ball average is only {agg.avg_first_ball} — leaving too many pins.")
        tips.append("Check ball fit and surface preparation — dull surfaces improve traction and carry on dry lanes.")

    return strengths, weaknesses, tips
