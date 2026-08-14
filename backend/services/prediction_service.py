from typing import Dict, Any, Tuple
import pandas as pd
from backend.data_loader import feature_df, model, encoders, target_encoder

def get_team_strength(team: str) -> float:
    """Calculates team strength based on historical win percentage in match features."""
    matches = feature_df[
        (feature_df['batting_team'] == team) |
        (feature_df['bowling_team'] == team)
    ]

    if len(matches) == 0:
        return 0.5

    wins = (matches['match_won_by'] == team).sum()
    return float(wins / len(matches))

def get_form(team: str) -> float:
    """Calculates team form over the last 5 matches in match features."""
    matches = feature_df[
        (feature_df['batting_team'] == team) |
        (feature_df['bowling_team'] == team)
    ].tail(5)

    if len(matches) == 0:
        return 0.5

    wins = (matches['match_won_by'] == team).sum()
    return float(wins / len(matches))

def get_h2h(team1: str, team2: str) -> Tuple[float, float]:
    """Calculates head-to-head win percentages for two teams in match features."""
    matches = feature_df[
        (
            (feature_df['batting_team'] == team1) &
            (feature_df['bowling_team'] == team2)
        ) |
        (
            (feature_df['batting_team'] == team2) &
            (feature_df['bowling_team'] == team1)
        )
    ]

    if len(matches) == 0:
        return 0.5, 0.5

    team1_wins = (matches['match_won_by'] == team1).sum()
    team2_wins = (matches['match_won_by'] == team2).sum()

    total = team1_wins + team2_wins
    if total == 0:
        return 0.5, 0.5

    return float(team1_wins / total), float(team2_wins / total)

def get_venue_strength(team: str, venue: str) -> float:
    """Calculates team win percentage at a specific venue in match features."""
    matches = feature_df[
        (
            (feature_df['batting_team'] == team) |
            (feature_df['bowling_team'] == team)
        ) &
        (feature_df['venue'] == venue)
    ]

    if len(matches) == 0:
        return 0.5

    wins = (matches['match_won_by'] == team).sum()
    return float(wins / len(matches))

def predict_match(
    batting_team: str,
    bowling_team: str,
    venue: str,
    toss_winner: str,
    toss_decision: str,
    season: int
) -> Dict[str, Any]:
    """Uses the random forest ML model to predict match outcome and confidence."""
    batting_team_strength = get_team_strength(batting_team)
    bowling_team_strength = get_team_strength(bowling_team)
    batting_team_form = get_form(batting_team)
    bowling_team_form = get_form(bowling_team)
    batting_team_h2h, bowling_team_h2h = get_h2h(batting_team, bowling_team)
    batting_team_venue_strength = get_venue_strength(batting_team, venue)
    bowling_team_venue_strength = get_venue_strength(bowling_team, venue)

    X = pd.DataFrame({
        "batting_team": [
            encoders["batting_team"].transform([batting_team])[0]
        ],
        "bowling_team": [
            encoders["bowling_team"].transform([bowling_team])[0]
        ],
        "venue": [
            encoders["venue"].transform([venue])[0]
        ],
        "toss_winner": [
            encoders["toss_winner"].transform([toss_winner])[0]
        ],
        "toss_decision": [
            encoders["toss_decision"].transform([toss_decision])[0]
        ],
        "season": [season],
        "batting_team_strength": [batting_team_strength],
        "bowling_team_strength": [bowling_team_strength],
        "batting_team_form": [batting_team_form],
        "bowling_team_form": [bowling_team_form],
        "batting_team_h2h": [batting_team_h2h],
        "bowling_team_h2h": [bowling_team_h2h],
        "batting_team_venue_strength": [batting_team_venue_strength],
        "bowling_team_venue_strength": [bowling_team_venue_strength]
    })

    pred = model.predict(X)
    winner = target_encoder.inverse_transform(pred)[0]
    confidence = round(max(model.predict_proba(X)[0]) * 100, 2)

    return {
        "predicted_winner": winner,
        "confidence": confidence,
        "match_info": {
            "batting_team": batting_team,
            "bowling_team": bowling_team,
            "venue": venue,
            "toss_winner": toss_winner,
            "toss_decision": toss_decision,
            "season": season
        },
        "features": {
            "batting_team_strength": round(batting_team_strength, 3),
            "bowling_team_strength": round(bowling_team_strength, 3),
            "batting_team_form": round(batting_team_form, 3),
            "bowling_team_form": round(bowling_team_form, 3),
            "batting_team_h2h": round(batting_team_h2h, 3),
            "bowling_team_h2h": round(bowling_team_h2h, 3),
            "batting_team_venue_strength": round(batting_team_venue_strength, 3),
            "bowling_team_venue_strength": round(bowling_team_venue_strength, 3)
        }
    }

def get_model_info() -> Dict[str, Any]:
    """Returns general training metadata of the model."""
    return {
        "model": "Random Forest",
        "accuracy": "55.65%",
        "features": [
            "team_strength",
            "form",
            "h2h",
            "venue_strength"
        ]
    }
