from .models import Match

# Scoring rules for Pro-Gol watch.
# Exact score: 5 points, goal difference: 3 points, winner/draw outcome: 1 point.
POINTS_EXACT_SCORE = 5
POINTS_GOAL_DIFFERENCE = 3
POINTS_WINNER = 1


def _outcome(home_score, away_score):
    if home_score > away_score:
        return "home"
    if away_score > home_score:
        return "away"
    return "draw"


def calculate_prediction_points(prediction):
    match = prediction.match
    if match.status != Match.Status.FINISHED:
        return None
    if match.home_score is None or match.away_score is None:
        return None

    actual_home = match.home_score
    actual_away = match.away_score
    predicted_home = prediction.predicted_home_score
    predicted_away = prediction.predicted_away_score

    if predicted_home == actual_home and predicted_away == actual_away:
        return POINTS_EXACT_SCORE

    if (predicted_home - predicted_away) == (actual_home - actual_away):
        return POINTS_GOAL_DIFFERENCE

    if _outcome(predicted_home, predicted_away) == _outcome(actual_home, actual_away):
        return POINTS_WINNER

    return 0
