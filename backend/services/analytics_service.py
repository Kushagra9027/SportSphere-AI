from typing import Dict, List, Any, Tuple
import pandas as pd
import numpy as np
from backend.data_loader import df
from backend.services.bowler_profile_service import (
    get_bowler_style_map
)

def _calculate_batsman_stats(player_df: pd.DataFrame) -> Tuple[int, int, int, int, float]:
    """Helper method to calculate basic batsman stats from a filtered DataFrame."""
    runs = int(player_df['runs_batter'].sum())
    balls = int(player_df['balls_faced'].sum())
    fours = int(player_df[player_df['runs_batter'] == 4].shape[0])
    sixes = int(player_df[player_df['runs_batter'] == 6].shape[0])
    strike_rate = float((runs / balls) * 100) if balls > 0 else 0.0
    return runs, balls, fours, sixes, strike_rate

def get_total_matches_count() -> int:
    """Returns the total number of unique matches played in the dataset."""
    return int(df["match_id"].nunique())

def get_team_runs_stats() -> Dict[str, int]:
    """Returns total runs scored by each team, sorted in descending order."""
    runs = (
        df.groupby("batting_team")["runs_total"]
        .sum()
        .sort_values(ascending=False)
    )
    return {str(k): int(v) for k, v in runs.to_dict().items()}

def get_player_summary(player: str) -> Dict[str, Any]:
    """Returns career summary for a batsman."""
    player_df = df[df['batter'] == player]
    runs, balls, fours, sixes, strike_rate = _calculate_batsman_stats(player_df)

    return {
        "player": player,
        "runs": runs,
        "balls": balls,
        "fours": fours,
        "sixes": sixes,
        "strike_rate": round(strike_rate, 2)
    }

def get_toss_win_stats() -> Dict[str, int]:
    """Returns toss win counts for all teams."""
    matches = df.drop_duplicates(subset="match_id")
    toss = (
        matches.groupby("toss_winner")
        .size()
        .sort_values(ascending=False)
    )
    return {str(k): int(v) for k, v in toss.to_dict().items()}

def get_toss_to_match_win_stats() -> Dict[str, int]:
    """Returns match win counts for teams that also won the toss."""
    matches = df.drop_duplicates(subset="match_id")
    toss_match_win = matches[
        matches['toss_winner'] == matches['match_won_by']
    ]
    result = (
        toss_match_win
        .groupby('toss_winner')['match_id']
        .nunique()
        .sort_values(ascending=False)
    )
    return {str(k): int(v) for k, v in result.to_dict().items()}

def get_venue_details(venue: str) -> Dict[str, Any]:
    """Returns simple statistics and toss win-to-match-win correlation for a venue."""
    matches = df.drop_duplicates(subset="match_id")
    venue_matches = matches[matches["venue"] == venue]
    total_matches = venue_matches["match_id"].nunique()

    if total_matches == 0:
        return {
            "venue": venue,
            "matches": 0,
            "toss_win_match_win_percentage": 0.0
        }

    toss_winner_won = (
        venue_matches[
            venue_matches["toss_winner"] ==
            venue_matches["match_won_by"]
        ]
        .shape[0]
    )

    toss_impact = (toss_winner_won / total_matches * 100)
    return {
        "venue": venue,
        "matches": total_matches,
        "toss_win_match_win_percentage": round(toss_impact, 2)
    }

def get_batsman_vs_team(player: str, team: str) -> Dict[str, Any]:
    """Returns batsman statistics against a specific opposition team."""
    player_df = df[df['batter'] == player]
    team_df = player_df[player_df['bowling_team'] == team]
    runs, balls, fours, sixes, strike_rate = _calculate_batsman_stats(team_df)

    return {
        "player": player,
        "team": team,
        "runs": runs,
        "balls": balls,
        "fours": fours,
        "sixes": sixes,
        "strike_rate": round(strike_rate, 2)
    }

def get_bowler_vs_team(player: str, team: str) -> Dict[str, Any]:
    """Returns bowler statistics against a specific opposition team."""
    teamdf = df[
        (df['bowler'] == player) &
        (df['batting_team'] == team)
    ]
    wickets = int(teamdf['bowler_wicket'].sum())
    runs = int(teamdf['runs_batter'].sum())
    balls = len(teamdf)

    economy = (runs * 6 / balls) if balls > 0 else 0.0
    average = runs / wickets if wickets > 0 else 0.0

    return {
        "bowler": player,
        "opposition": team,
        "wickets": wickets,
        "runs_conceded": runs,
        "balls_bowled": balls,
        "economy": round(economy, 2),
        "average": round(average, 2)
    }

def get_player_vs_player(batsman: str, bowler: str) -> Dict[str, Any]:
    """Returns detailed head-to-head stats between a batsman and a bowler."""
    wdf = df[
        (df['batter'] == batsman) &
        (df['bowler'] == bowler)
    ]

    runs = int(wdf['runs_batter'].sum())
    balls = int(wdf['balls_faced'].sum())
    matches = int(wdf['match_id'].nunique())

    fours = int(wdf[wdf['runs_batter'] == 4].shape[0])
    sixes = int(wdf[wdf['runs_batter'] == 6].shape[0])

    dismissals = int(wdf['bowler_wicket'].sum())
    dot_balls = int(wdf[wdf['runs_batter'] == 0].shape[0])

    strike_rate = (runs / balls) * 100 if balls > 0 else 0.0
    batting_average = runs / dismissals if dismissals > 0 else float(runs)
    bowler_economy = (runs * 6 / balls) if balls > 0 else 0.0
    bowler_strike_rate = balls / dismissals if dismissals > 0 else 0.0

    dot_ball_percentage = (dot_balls / balls) * 100 if balls > 0 else 0.0

    boundary_runs = (fours * 4) + (sixes * 6)
    boundary_percentage = (boundary_runs / runs) * 100 if runs > 0 else 0.0

    balls_per_boundary = balls / (fours + sixes) if (fours + sixes) > 0 else 0.0

    return {
        "batsman": batsman,
        "bowler": bowler,
        "matches": matches,
        "batting": {
            "runs": runs,
            "balls": balls,
            "fours": fours,
            "sixes": sixes,
            "average": round(batting_average, 2),
            "strike_rate": round(strike_rate, 2),
            "boundary_percentage": round(boundary_percentage, 2),
            "balls_per_boundary": round(balls_per_boundary, 2)
        },
        "bowling": {
            "wickets": dismissals,
            "dot_balls": dot_balls,
            "economy": round(bowler_economy, 2),
            "strike_rate": round(bowler_strike_rate, 2),
            "dot_ball_percentage": round(dot_ball_percentage, 2)
        }
    }

def get_player_comparison(player1: str, player2: str) -> Dict[str, Any]:
    """Returns a direct career comparison between two batsmen."""
    p1 = df[df['batter'] == player1]
    p2 = df[df['batter'] == player2]

    p1_runs, p1_balls, _, _, p1_sr = _calculate_batsman_stats(p1)
    p2_runs, p2_balls, _, _, p2_sr = _calculate_batsman_stats(p2)

    return {
        "player1": {
            "name": player1,
            "runs": p1_runs,
            "balls": p1_balls,
            "strike_rate": round(p1_sr, 2)
        },
        "player2": {
            "name": player2,
            "runs": p2_runs,
            "balls": p2_balls,
            "strike_rate": round(p2_sr, 2)
        }
    }

def get_top_batsmen(limit: int = 10) -> Dict[str, int]:
    """Returns the top batsmen by total runs."""
    top = df.groupby('batter')['runs_batter'].sum().sort_values(ascending=False).head(limit)
    return {str(k): int(v) for k, v in top.to_dict().items()}

def get_top_bowlers(limit: int = 10) -> Dict[str, int]:
    """Returns the top bowlers by wickets taken."""
    wickets = (
        df[df["bowler_wicket"] == 1]
        .groupby("bowler")
        .size()
        .sort_values(ascending=False)
        .head(limit)
    )
    return {str(k): int(v) for k, v in wickets.to_dict().items()}

def get_most_sixes(limit: int = 10) -> Dict[str, int]:
    """Returns the batsmen with the most sixes hit."""
    sixes = (
        df[df["runs_batter"] == 6]
        .groupby("batter")
        .size()
        .sort_values(ascending=False)
        .head(limit)
    )
    return {str(k): int(v) for k, v in sixes.to_dict().items()}

def get_strike_rate_leaders(limit: int = 10, min_balls: int = 100) -> Dict[str, float]:
    """Returns the batsmen with highest strike rates (minimum balls faced criteria)."""
    st1 = df.groupby('batter')['runs_batter'].sum()
    st2 = df.groupby('batter')['balls_faced'].sum()
    sr = (st1 / st2) * 100
    sr = sr[st2 >= min_balls]
    top_sr = sr.sort_values(ascending=False).head(limit).round(2)
    return {str(k): float(v) for k, v in top_sr.to_dict().items()}

def get_player_form(player: str) -> Dict[str, Any]:
    """Calculates batting form over the last 10 innings for a player."""
    pdf = df[df['batter'] == player]
    scores = pdf.groupby('match_id')['runs_batter'].sum()
    last_10 = scores.tail(10)

    if len(last_10) == 0:
        return {
            "player": player,
            "last_10_scores": [],
            "average": 0.0,
            "50s": 0,
            "100s": 0,
            "highest_score": 0
        }

    avg = float(last_10.mean())
    hundreds = int((last_10 >= 100).sum())
    fifties = int(((last_10 >= 50) & (last_10 < 100)).sum())
    highest = int(last_10.max())

    return {
        "player": player,
        "last_10_scores": [int(i) for i in last_10],
        "average": round(avg, 2),
        "50s": fifties,
        "100s": hundreds,
        "highest_score": highest
    }

def get_team_form(team: str) -> Dict[str, Any]:
    """Calculates team form over the last 10 matches."""
    matches = df.drop_duplicates('match_id')
    team_matches = matches[
        (matches['batting_team'] == team) |
        (matches['bowling_team'] == team)
    ]
    team_matches = team_matches.sort_values('date')
    recent = team_matches.tail(10)

    results = []
    for winner in recent['match_won_by']:
        if winner == team:
            results.append("W")
        else:
            results.append("L")

    win_pct = (results.count("W") / len(results)) * 100 if len(results) > 0 else 0.0
    return {
        "team": team,
        "last_10_results": results,
        "win_percentage": round(win_pct, 2)
    }

def get_h2h_analytics(team1: str, team2: str) -> Dict[str, Any]:
    """Returns head-to-head match statistics between two teams."""
    matches = df.drop_duplicates('match_id')
    h2h_matches = matches[
        (
            (matches['batting_team'] == team1) &
            (matches['bowling_team'] == team2)
        )
        |
        (
            (matches['batting_team'] == team2) &
            (matches['bowling_team'] == team1)
        )
    ]

    total = int(h2h_matches['match_id'].nunique())
    if total == 0:
        return {
            "team1": team1,
            "team2": team2,
            "matches": 0,
            "team1_wins": 0,
            "team2_wins": 0,
            "team1_win_pct": 0.0,
            "team2_win_pct": 0.0
        }

    team1_wins = int((h2h_matches['match_won_by'] == team1).sum())
    team2_wins = int((h2h_matches['match_won_by'] == team2).sum())

    return {
        "team1": team1,
        "team2": team2,
        "matches": total,
        "team1_wins": team1_wins,
        "team2_wins": team2_wins,
        "team1_win_pct": round((team1_wins / total) * 100, 2),
        "team2_win_pct": round((team2_wins / total) * 100, 2)
    }

# ============================================================
# TEAM STRENGTH & TACTICAL ANALYTICS
# ============================================================

def _get_team_matches(team: str) -> pd.DataFrame:
    """
    Returns one row per match involving the given team.
    """
    matches = df.drop_duplicates("match_id")

    return matches[
        (matches["batting_team"] == team) |
        (matches["bowling_team"] == team)
    ].copy()


def _get_team_batting_stats(team: str) -> Dict[str, Any]:
    """
    Calculates batting strength metrics for a team.
    """

    batting_df = df[
        df["batting_team"] == team
    ].copy()

    if batting_df.empty:
        return {
            "runs": 0,
            "matches": 0,
            "average_runs": 0.0,
            "run_rate": 0.0,
            "fours": 0,
            "sixes": 0,
            "boundary_percentage": 0.0
        }

    matches = batting_df["match_id"].nunique()

    total_runs = int(
        batting_df["runs_total"].sum()
    )

    balls = int(
        batting_df["balls_faced"].sum()
    )

    fours = int(
        (batting_df["runs_batter"] == 4).sum()
    )

    sixes = int(
        (batting_df["runs_batter"] == 6).sum()
    )

    average_runs = (
        total_runs / matches
        if matches > 0
        else 0.0
    )

    run_rate = (
        total_runs / balls * 6
        if balls > 0
        else 0.0
    )

    boundary_runs = (
        fours * 4 +
        sixes * 6
    )

    boundary_percentage = (
        boundary_runs / total_runs * 100
        if total_runs > 0
        else 0.0
    )

    return {
        "runs": total_runs,
        "matches": matches,
        "average_runs": round(
            average_runs, 2
        ),
        "run_rate": round(
            run_rate, 2
        ),
        "fours": fours,
        "sixes": sixes,
        "boundary_percentage": round(
            boundary_percentage, 2
        )
    }


def _get_team_bowling_stats(team: str) -> Dict[str, Any]:
    """
    Calculates bowling strength metrics for a team.

    The team's bowling performance is measured from
    deliveries where it is the bowling team.
    """

    bowling_df = df[
        df["bowling_team"] == team
    ].copy()

    if bowling_df.empty:
        return {
            "runs_conceded": 0,
            "balls": 0,
            "wickets": 0,
            "economy": 0.0,
            "dot_balls": 0,
            "dot_ball_percentage": 0.0
        }

    balls = len(bowling_df)

    runs_conceded = int(
        bowling_df["runs_bowler"].sum()
    )

    wickets = int(
        bowling_df["bowler_wicket"].sum()
    )

    dot_balls = int(
        (
            bowling_df["runs_total"] == 0
        ).sum()
    )

    economy = (
        runs_conceded * 6 / balls
        if balls > 0
        else 0.0
    )

    dot_ball_percentage = (
        dot_balls / balls * 100
        if balls > 0
        else 0.0
    )

    return {
        "runs_conceded": runs_conceded,
        "balls": balls,
        "wickets": wickets,
        "economy": round(
            economy, 2
        ),
        "dot_balls": dot_balls,
        "dot_ball_percentage": round(
            dot_ball_percentage, 2
        )
    }


def get_team_strength(team: str) -> Dict[str, Any]:
    """
    Returns a complete batting + bowling strength
    profile for a team.
    """

    matches = _get_team_matches(team)

    batting = _get_team_batting_stats(team)

    bowling = _get_team_bowling_stats(team)

    wins = int(
        (
            matches["match_won_by"] == team
        ).sum()
    )

    total_matches = int(
        matches["match_id"].nunique()
    )

    win_percentage = (
        wins / total_matches * 100
        if total_matches > 0
        else 0.0
    )

    return {
        "team": team,

        "matches": total_matches,

        "wins": wins,

        "win_percentage": round(
            win_percentage, 2
        ),

        "batting": batting,

        "bowling": bowling
    }

def get_team_strength_comparison(
    team1: str,
    team2: str
) -> Dict[str, Any]:
    """
    Compares the batting, bowling and overall strength
    of two teams.
    """

    team1_strength = get_team_strength(
        team1
    )

    team2_strength = get_team_strength(
        team2
    )

    return {
        "team1": team1_strength,
        "team2": team2_strength
    }

# ============================================================
# PHASE / TACTICAL ANALYTICS
# ============================================================

def _get_phase(over):
    """
    Maps an over number to a T20 match phase.

    0-5   -> Powerplay
    6-14  -> Middle overs
    15-19 -> Death overs
    """

    if over < 6:
        return "powerplay"

    if over < 15:
        return "middle"

    return "death"


def _calculate_phase_stats(
    team: str,
    phase: str
) -> Dict[str, Any]:
    """
    Calculates batting and bowling statistics for a
    particular team during a particular match phase.
    """

    team_df = df[
        (df["batting_team"] == team) |
        (df["bowling_team"] == team)
    ].copy()

    if team_df.empty:
        return {
            "phase": phase,
            "batting": {},
            "bowling": {}
        }

    team_df["phase"] = team_df["over"].apply(
        _get_phase
    )

    phase_df = team_df[
        team_df["phase"] == phase
    ]

    # --------------------------------------------------------
    # BATTING
    # --------------------------------------------------------

    batting_df = phase_df[
        phase_df["batting_team"] == team
    ]

    batting_runs = int(
        batting_df["runs_total"].sum()
    )

    batting_balls = int(
        batting_df["valid_ball"].sum()
    )

    batting_fours = int(
        (
            batting_df["runs_batter"] == 4
        ).sum()
    )

    batting_sixes = int(
        (
            batting_df["runs_batter"] == 6
        ).sum()
    )

    batting_run_rate = (
        batting_runs * 6 / batting_balls
        if batting_balls > 0
        else 0.0
    )

    boundary_runs = (
        batting_fours * 4 +
        batting_sixes * 6
    )

    boundary_percentage = (
        boundary_runs / batting_runs * 100
        if batting_runs > 0
        else 0.0
    )

    # --------------------------------------------------------
    # BOWLING
    # --------------------------------------------------------

    bowling_df = phase_df[
        phase_df["bowling_team"] == team
    ]

    bowling_runs = int(
        bowling_df["runs_bowler"].sum()
    )

    bowling_balls = int(
        bowling_df["valid_ball"].sum()
    )

    wickets = int(
        bowling_df["bowler_wicket"].sum()
    )

    dot_balls = int(
        (
            bowling_df["runs_total"] == 0
        ).sum()
    )

    economy = (
        bowling_runs * 6 / bowling_balls
        if bowling_balls > 0
        else 0.0
    )

    dot_ball_percentage = (
        dot_balls / bowling_balls * 100
        if bowling_balls > 0
        else 0.0
    )

    return {
        "phase": phase,

        "batting": {
            "runs": batting_runs,
            "balls": batting_balls,
            "run_rate": round(
                batting_run_rate,
                2
            ),
            "fours": batting_fours,
            "sixes": batting_sixes,
            "boundary_percentage": round(
                boundary_percentage,
                2
            )
        },

        "bowling": {
            "runs_conceded": bowling_runs,
            "balls": bowling_balls,
            "wickets": wickets,
            "economy": round(
                economy,
                2
            ),
            "dot_balls": dot_balls,
            "dot_ball_percentage": round(
                dot_ball_percentage,
                2
            )
        }
    }


def get_team_tactical_analysis(
    team: str
) -> Dict[str, Any]:
    """
    Returns phase-by-phase tactical analysis
    for a team.
    """

    phases = [
        "powerplay",
        "middle",
        "death"
    ]

    phase_stats = {}

    for phase in phases:

        phase_stats[phase] = (
            _calculate_phase_stats(
                team,
                phase
            )
        )

    return {
        "team": team,
        "phases": phase_stats
    }


def get_team_tactical_comparison(
    team1: str,
    team2: str
) -> Dict[str, Any]:
    """
    Compares two teams across powerplay,
    middle overs and death overs.
    """

    team1_analysis = (
        get_team_tactical_analysis(
            team1
        )
    )

    team2_analysis = (
        get_team_tactical_analysis(
            team2
        )
    )

    return {
        "team1": team1_analysis,
        "team2": team2_analysis
    }

# ============================================================
# COMPLETE TEAM ANALYSIS
# ============================================================

def get_complete_team_comparison(
    team1: str,
    team2: str
) -> Dict[str, Any]:
    """
    Complete evidence-based comparison between two teams.

    Includes:
    - Head-to-head
    - Overall team strength
    - Tactical phase analysis
    """

    h2h = get_h2h_analytics(
        team1,
        team2
    )

    strength = get_team_strength_comparison(
        team1,
        team2
    )

    tactics = get_team_tactical_comparison(
        team1,
        team2
    )

    return {
        "head_to_head": h2h,
        "strength": strength,
        "tactics": tactics
    }

def get_team_comparison(
    team1: str,
    team2: str
) -> Dict[str, Any]:
    """
    Complete comparison between two teams.

    Combines:
    - Head-to-head
    - Batting strength
    - Bowling strength
    """

    h2h = get_h2h_analytics(
        team1,
        team2
    )

    strength = get_team_strength_comparison(
        team1,
        team2
    )

    return {
        "head_to_head": h2h,
        "strength": strength
    }

def get_team_at_venue(team: str, venue: str) -> Dict[str, Any]:

    matches = df.drop_duplicates("match_id")

    venue_matches = matches[
        (
            (matches["batting_team"] == team) |
            (matches["bowling_team"] == team)
        ) &
        (matches["venue"] == venue)
    ]

    total_matches = int(
        venue_matches["match_id"].nunique()
    )

    if total_matches == 0:
        return {
            "team": team,
            "venue": venue,
            "matches": 0,
            "wins": 0,
            "losses": 0,
            "win_percentage": 0.0,
            "average_runs": 0.0,
            "highest_score": 0,
            "lowest_score": 0
        }

    wins = int(
        (
            venue_matches["match_won_by"] == team
        ).sum()
    )

    losses = total_matches - wins

    win_percentage = (
        wins / total_matches * 100
    )

    team_batting = df[
        (df["venue"] == venue) &
        (df["batting_team"] == team)
    ]

    team_scores = (
        team_batting
        .groupby("match_id")["team_runs"]
        .max()
    )

    average_runs = (
        float(team_scores.mean())
        if len(team_scores) > 0
        else 0.0
    )

    highest_score = (
        int(team_scores.max())
        if len(team_scores) > 0
        else 0
    )

    lowest_score = (
        int(team_scores.min())
        if len(team_scores) > 0
        else 0
    )

    return {
        "team": team,
        "venue": venue,
        "matches": total_matches,
        "wins": wins,
        "losses": losses,
        "win_percentage": round(win_percentage, 2),
        "average_runs": round(average_runs, 2),
        "highest_score": highest_score,
        "lowest_score": lowest_score
    }

def get_team_advantages(
    team1: str,
    team2: str
) -> Dict[str, Any]:
    """
    Identifies measurable statistical advantages
    between two teams.
    """

    comparison = get_complete_team_comparison(
        team1,
        team2
    )

    h2h = comparison["head_to_head"]

    strength1 = comparison["strength"]["team1"]
    strength2 = comparison["strength"]["team2"]

    tactics1 = comparison["tactics"]["team1"]["phases"]
    tactics2 = comparison["tactics"]["team2"]["phases"]

    advantages = []

    # --------------------------------------------------
    # HEAD TO HEAD
    # --------------------------------------------------

    if h2h["team1_wins"] > h2h["team2_wins"]:

        advantages.append({
            "category": "head_to_head",
            "team": team1,
            "metric": "wins",
            "team_value": h2h["team1_wins"],
            "opponent_value": h2h["team2_wins"],
            "difference": (
                h2h["team1_wins"] -
                h2h["team2_wins"]
            )
        })

    elif h2h["team2_wins"] > h2h["team1_wins"]:

        advantages.append({
            "category": "head_to_head",
            "team": team2,
            "metric": "wins",
            "team_value": h2h["team2_wins"],
            "opponent_value": h2h["team1_wins"],
            "difference": (
                h2h["team2_wins"] -
                h2h["team1_wins"]
            )
        })

    # --------------------------------------------------
    # BATTING RUN RATE
    # --------------------------------------------------

    rr1 = strength1["batting"]["run_rate"]
    rr2 = strength2["batting"]["run_rate"]

    if rr1 != rr2:

        better_team = team1 if rr1 > rr2 else team2
        better_value = max(rr1, rr2)
        lower_value = min(rr1, rr2)

        advantages.append({
            "category": "batting",
            "team": better_team,
            "metric": "run_rate",
            "team_value": better_value,
            "opponent_value": lower_value,
            "difference": round(
                better_value - lower_value,
                2
            )
        })

    # --------------------------------------------------
    # BOUNDARY PERCENTAGE
    # --------------------------------------------------

    boundary1 = (
        strength1["batting"]
        ["boundary_percentage"]
    )

    boundary2 = (
        strength2["batting"]
        ["boundary_percentage"]
    )

    if boundary1 != boundary2:

        better_team = (
            team1
            if boundary1 > boundary2
            else team2
        )

        better_value = max(
            boundary1,
            boundary2
        )

        lower_value = min(
            boundary1,
            boundary2
        )

        advantages.append({
            "category": "batting",
            "team": better_team,
            "metric": "boundary_percentage",
            "team_value": better_value,
            "opponent_value": lower_value,
            "difference": round(
                better_value - lower_value,
                2
            )
        })

    # --------------------------------------------------
    # BOWLING ECONOMY
    # LOWER IS BETTER
    # --------------------------------------------------

    economy1 = (
        strength1["bowling"]["economy"]
    )

    economy2 = (
        strength2["bowling"]["economy"]
    )

    if economy1 != economy2:

        better_team = (
            team1
            if economy1 < economy2
            else team2
        )

        better_value = min(
            economy1,
            economy2
        )

        worse_value = max(
            economy1,
            economy2
        )

        advantages.append({
            "category": "bowling",
            "team": better_team,
            "metric": "economy",
            "team_value": better_value,
            "opponent_value": worse_value,
            "difference": round(
                worse_value - better_value,
                2
            )
        })

    # --------------------------------------------------
    # DOT BALL PERCENTAGE
    # HIGHER IS BETTER
    # --------------------------------------------------

    dot1 = (
        strength1["bowling"]
        ["dot_ball_percentage"]
    )

    dot2 = (
        strength2["bowling"]
        ["dot_ball_percentage"]
    )

    if dot1 != dot2:

        better_team = team1 if dot1 > dot2 else team2

        better_value = max(dot1, dot2)
        lower_value = min(dot1, dot2)

        advantages.append({
            "category": "bowling",
            "team": better_team,
            "metric": "dot_ball_percentage",
            "team_value": better_value,
            "opponent_value": lower_value,
            "difference": round(
                better_value - lower_value,
                2
            )
        })

    # --------------------------------------------------
    # PHASE ANALYSIS
    # --------------------------------------------------

    for phase in [
        "powerplay",
        "middle",
        "death"
    ]:

        # Batting run rate
        rr1 = tactics1[phase]["batting"]["run_rate"]
        rr2 = tactics2[phase]["batting"]["run_rate"]

        if rr1 != rr2:

            better_team = team1 if rr1 > rr2 else team2

            advantages.append({
                "category": phase,
                "team": better_team,
                "metric": "batting_run_rate",
                "team_value": max(rr1, rr2),
                "opponent_value": min(rr1, rr2),
                "difference": round(
                    abs(rr1 - rr2),
                    2
                )
            })

        # Bowling economy
        econ1 = tactics1[phase]["bowling"]["economy"]
        econ2 = tactics2[phase]["bowling"]["economy"]

        if econ1 != econ2:

            better_team = team1 if econ1 < econ2 else team2

            advantages.append({
                "category": phase,
                "team": better_team,
                "metric": "bowling_economy",
                "team_value": min(econ1, econ2),
                "opponent_value": max(econ1, econ2),
                "difference": round(
                    abs(econ1 - econ2),
                    2
                )
            })

    # --------------------------------------------------
    # GROUP BY TEAM
    # --------------------------------------------------

    team1_advantages = [
        item
        for item in advantages
        if item["team"] == team1
    ]

    team2_advantages = [
        item
        for item in advantages
        if item["team"] == team2
    ]

    return {
        "team1": team1,
        "team2": team2,
        "advantages": advantages,
        "team1_advantages": team1_advantages,
        "team2_advantages": team2_advantages,
        "team1_advantage_count": len(
            team1_advantages
        ),
        "team2_advantage_count": len(
            team2_advantages
        )
    }
# ============================================================
# FIELDING STRENGTH
# ============================================================

def get_team_fielding_stats(team: str) -> Dict[str, Any]:
    """
    Calculates fielding contribution for a team.

    Uses dismissals where the team is bowling and a fielder
    is responsible for the dismissal.
    """

    team_df = df[
        df["bowling_team"] == team
    ].copy()

    if team_df.empty:

        return {
            "team": team,
            "matches": 0,
            "catches": 0,
            "run_outs": 0,
            "stumpings": 0,
            "fielding_dismissals": 0,
            "catches_per_match": 0.0,
            "run_outs_per_match": 0.0,
            "stumpings_per_match": 0.0,
            "fielding_dismissals_per_match": 0.0
        }

    matches = team_df["match_id"].nunique()

    catches = int(
        (
            team_df["wicket_kind"] == "caught"
        ).sum()
    )

    run_outs = int(
        (
            team_df["wicket_kind"] == "run out"
        ).sum()
    )

    stumpings = int(
        (
            team_df["wicket_kind"] == "stumped"
        ).sum()
    )

    fielding_dismissals = (
        catches +
        run_outs +
        stumpings
    )

    return {
        "team": team,
        "matches": matches,

        "catches": catches,
        "run_outs": run_outs,
        "stumpings": stumpings,

        "fielding_dismissals":
            fielding_dismissals,

        "catches_per_match": round(
            catches / matches,
            2
        ) if matches else 0.0,

        "run_outs_per_match": round(
            run_outs / matches,
            2
        ) if matches else 0.0,

        "stumpings_per_match": round(
            stumpings / matches,
            2
        ) if matches else 0.0,

        "fielding_dismissals_per_match": round(
            fielding_dismissals / matches,
            2
        ) if matches else 0.0
    }
def get_team_fielding_comparison(
    team1: str,
    team2: str
) -> Dict[str, Any]:

    return {
        "team1": get_team_fielding_stats(team1),
        "team2": get_team_fielding_stats(team2)
    }


def get_team_situational_stats(team: str) -> Dict[str, Any]:
    """
    Calculates team performance in different match situations:
    - batting first
    - chasing
    - toss conversion
    """

    # --------------------------------------------------------
    # Build one record for each team innings in each match
    # --------------------------------------------------------

    innings_info = (
        df[
            [
                "match_id",
                "innings",
                "batting_team",
                "match_won_by",
                "toss_winner"
            ]
        ]
        .dropna(subset=["batting_team"])
        .drop_duplicates(
            subset=[
                "match_id",
                "innings",
                "batting_team"
            ]
        )
    )

    # --------------------------------------------------------
    # Only normal first and second innings
    # --------------------------------------------------------

    first_innings = innings_info[
        innings_info["innings"] == 1
    ].copy()

    second_innings = innings_info[
        innings_info["innings"] == 2
    ].copy()

    # --------------------------------------------------------
    # Rename columns so we can merge them
    # --------------------------------------------------------

    first_innings = first_innings.rename(
        columns={
            "batting_team": "first_batting_team",
            "match_won_by": "match_won_by_first",
            "toss_winner": "toss_winner_first"
        }
    )

    second_innings = second_innings.rename(
        columns={
            "batting_team": "second_batting_team",
            "match_won_by": "match_won_by_second"
        }
    )

    # --------------------------------------------------------
    # Match-level first vs second batting information
    # --------------------------------------------------------

    match_situations = first_innings.merge(
        second_innings[
            [
                "match_id",
                "second_batting_team",
                "match_won_by_second"
            ]
        ],
        on="match_id",
        how="inner"
    )

    # --------------------------------------------------------
    # Only matches involving our team
    # --------------------------------------------------------

    team_matches = match_situations[
        (
            match_situations[
                "first_batting_team"
            ] == team
        )
        |
        (
            match_situations[
                "second_batting_team"
            ] == team
        )
    ].copy()

    if team_matches.empty:

        return {
            "team": team,
            "batting_first": {
                "matches": 0,
                "wins": 0,
                "win_percentage": 0.0
            },
            "chasing": {
                "matches": 0,
                "wins": 0,
                "win_percentage": 0.0
            },
            "toss": {
                "toss_wins": 0,
                "matches_won_after_toss": 0,
                "conversion_percentage": 0.0
            }
        }

    # --------------------------------------------------------
    # BATTING FIRST
    # --------------------------------------------------------

    batting_first = team_matches[
        team_matches[
            "first_batting_team"
        ] == team
    ].copy()

    batting_first_matches = len(
        batting_first
    )

    batting_first_wins = int(
        (
            batting_first[
                "match_won_by_first"
            ] == team
        ).sum()
    )

    batting_first_win_percentage = (
        batting_first_wins /
        batting_first_matches * 100
        if batting_first_matches > 0
        else 0.0
    )

    # --------------------------------------------------------
    # CHASING
    # --------------------------------------------------------

    chasing = team_matches[
        team_matches[
            "second_batting_team"
        ] == team
    ].copy()

    chasing_matches = len(
        chasing
    )

    chasing_wins = int(
        (
            chasing[
                "match_won_by_second"
            ] == team
        ).sum()
    )

    chasing_win_percentage = (
        chasing_wins /
        chasing_matches * 100
        if chasing_matches > 0
        else 0.0
    )

    # --------------------------------------------------------
    # TOSS PERFORMANCE
    # --------------------------------------------------------

    # Get one toss result per match.
    toss_info = (
        df[
            [
                "match_id",
                "toss_winner",
                "match_won_by"
            ]
        ]
        .drop_duplicates(
            subset=["match_id"]
        )
    )

    toss_wins_df = toss_info[
        toss_info["toss_winner"] == team
    ]

    toss_wins = len(
        toss_wins_df
    )

    matches_won_after_toss = int(
        (
            toss_wins_df["match_won_by"] == team
        ).sum()
    )

    toss_conversion_percentage = (
        matches_won_after_toss /
        toss_wins * 100
        if toss_wins > 0
        else 0.0
    )

    # --------------------------------------------------------
    # RETURN
    # --------------------------------------------------------

    return {
        "team": team,

        "batting_first": {
            "matches": batting_first_matches,
            "wins": batting_first_wins,
            "win_percentage": round(
                batting_first_win_percentage,
                2
            )
        },

        "chasing": {
            "matches": chasing_matches,
            "wins": chasing_wins,
            "win_percentage": round(
                chasing_win_percentage,
                2
            )
        },

        "toss": {
            "toss_wins": toss_wins,
            "matches_won_after_toss": matches_won_after_toss,
            "conversion_percentage": round(
                toss_conversion_percentage,
                2
            )
        }
    }
def get_team_situational_comparison(
    team1: str,
    team2: str
) -> Dict[str, Any]:

    return {
        "team1": get_team_situational_stats(team1),
        "team2": get_team_situational_stats(team2)
    }
# ============================================================
# SEASON / RECENT TREND ANALYTICS
# ============================================================

def get_team_season_stats(team: str) -> List[Dict[str, Any]]:
    """
    Returns season-by-season performance for a team.
    """

    match_data = (
        df[
            [
                "match_id",
                "season",
                "batting_team",
                "bowling_team",
                "match_won_by"
            ]
        ]
        .drop_duplicates(
            subset=["match_id"]
        )
        .copy()
    )

    team_matches = match_data[
        (
            match_data["batting_team"] == team
        )
        |
        (
            match_data["bowling_team"] == team
        )
    ].copy()

    results = []

    for season in sorted(
        team_matches["season"].dropna().unique()
    ):

        season_df = team_matches[
            team_matches["season"] == season
        ]

        matches = len(season_df)

        wins = int(
            (
                season_df["match_won_by"] == team
            ).sum()
        )

        losses = int(
            (
                (season_df["match_won_by"].notna())
                &
                (season_df["match_won_by"] != team)
            ).sum()
        )

        win_percentage = (
            wins / matches * 100
            if matches > 0
            else 0.0
        )

        results.append({
            "season": season,
            "matches": matches,
            "wins": wins,
            "losses": losses,
            "win_percentage": round(
                win_percentage,
                2
            )
        })

    return results
def get_team_recent_trend(
    team: str,
    recent_seasons: int = 3
) -> Dict[str, Any]:
    """
    Analyzes a team's recent seasonal trajectory.
    """

    season_stats = get_team_season_stats(
        team
    )

    if not season_stats:

        return {
            "team": team,
            "recent_seasons": [],
            "average_win_percentage": 0.0,
            "trend": "insufficient_data"
        }

    recent = season_stats[
        -recent_seasons:
    ]

    average_win_percentage = sum(
        item["win_percentage"]
        for item in recent
    ) / len(recent)

    # --------------------------------------------------------
    # Determine trend
    # --------------------------------------------------------

    if len(recent) >= 2:

        first = recent[0]["win_percentage"]
        last = recent[-1]["win_percentage"]

        difference = last - first

        if difference >= 10:
            trend = "strongly_improving"

        elif difference >= 3:
            trend = "improving"

        elif difference <= -10:
            trend = "strongly_declining"

        elif difference <= -3:
            trend = "declining"

        else:
            trend = "stable"

    else:

        difference = 0.0
        trend = "insufficient_data"

    return {
        "team": team,

        "recent_seasons": recent,

        "average_win_percentage": round(
            average_win_percentage,
            2
        ),

        "first_to_last_change": round(
            difference,
            2
        ),

        "trend": trend
    }
def get_team_recent_trend_comparison(
    team1: str,
    team2: str,
    recent_seasons: int = 3
) -> Dict[str, Any]:

    return {
        "team1": get_team_recent_trend(
            team1,
            recent_seasons
        ),

        "team2": get_team_recent_trend(
            team2,
            recent_seasons
        )
    }
# ============================================================
# CURRENT MATCH FORM
# ============================================================

def get_team_recent_matches(
    team: str,
    last_n: int = 10
) -> Dict[str, Any]:
    """
    Calculates a team's performance across its
    most recent completed matches.
    """

    # One row per match
    matches = (
        df[
            [
                "match_id",
                "date",
                "season",
                "batting_team",
                "bowling_team",
                "match_won_by"
            ]
        ]
        .drop_duplicates(subset=["match_id"])
        .copy()
    )

    # Matches involving the team
    team_matches = matches[
        (
            matches["batting_team"] == team
        )
        |
        (
            matches["bowling_team"] == team
        )
    ].copy()

    if team_matches.empty:
        return {
            "team": team,
            "matches_analyzed": 0,
            "wins": 0,
            "losses": 0,
            "win_percentage": 0.0,
            "form": [],
            "trend": "insufficient_data"
        }

    # --------------------------------------------------------
    # Sort chronologically
    # --------------------------------------------------------

    team_matches["date"] = pd.to_datetime(
        team_matches["date"],
        errors="coerce"
    )

    team_matches = team_matches.sort_values(
        ["date", "match_id"]
    )

    # Most recent N matches
    recent_matches = team_matches.tail(
        last_n
    ).copy()

    # --------------------------------------------------------
    # Results
    # --------------------------------------------------------

    results = []

    for _, match in recent_matches.iterrows():

        if match["match_won_by"] == team:
            result = "W"

        elif pd.isna(match["match_won_by"]):
            result = "NR"

        else:
            result = "L"

        results.append({
            "match_id": match["match_id"],
            "date": (
                match["date"].strftime("%Y-%m-%d")
                if not pd.isna(match["date"])
                else None
            ),
            "season": match["season"],
            "result": result
        })

    wins = sum(
        1
        for item in results
        if item["result"] == "W"
    )

    losses = sum(
        1
        for item in results
        if item["result"] == "L"
    )

    no_results = sum(
        1
        for item in results
        if item["result"] == "NR"
    )

    completed_matches = wins + losses

    win_percentage = (
        wins / completed_matches * 100
        if completed_matches > 0
        else 0.0
    )

    # --------------------------------------------------------
    # Momentum
    # --------------------------------------------------------

    # Compare first half with second half
    # of the selected window.

    if len(results) >= 6:

        midpoint = len(results) // 2

        first_half = results[:midpoint]
        second_half = results[midpoint:]

        first_wins = sum(
            1
            for item in first_half
            if item["result"] == "W"
        )

        second_wins = sum(
            1
            for item in second_half
            if item["result"] == "W"
        )

        first_completed = sum(
            1
            for item in first_half
            if item["result"] in ["W", "L"]
        )

        second_completed = sum(
            1
            for item in second_half
            if item["result"] in ["W", "L"]
        )

        first_pct = (
            first_wins / first_completed * 100
            if first_completed > 0
            else 0.0
        )

        second_pct = (
            second_wins / second_completed * 100
            if second_completed > 0
            else 0.0
        )

        change = second_pct - first_pct

        if change >= 20:
            trend = "strongly_improving"

        elif change >= 5:
            trend = "improving"

        elif change <= -20:
            trend = "strongly_declining"

        elif change <= -5:
            trend = "declining"

        else:
            trend = "stable"

    else:

        change = 0.0
        trend = "insufficient_data"

    return {
        "team": team,

        "matches_analyzed": len(results),

        "wins": wins,

        "losses": losses,

        "no_results": no_results,

        "win_percentage": round(
            win_percentage,
            2
        ),

        "form": results,

        "momentum_change": round(
            change,
            2
        ),

        "trend": trend
    }
def get_team_recent_form_comparison(
    team1: str,
    team2: str,
    last_n: int = 10
) -> Dict[str, Any]:

    return {
        "window": last_n,

        "team1": get_team_recent_matches(
            team1,
            last_n
        ),

        "team2": get_team_recent_matches(
            team2,
            last_n
        )
    }
# ============================================================
# PHASE ANALYTICS
# ============================================================

def _get_phase(over):
    """
    IPL/T20 phases:
        0-5   -> powerplay
        6-14  -> middle
        15-19 -> death
    """

    if over <= 5:
        return "powerplay"

    if over <= 14:
        return "middle"

    return "death"

def get_team_batting_phase_stats(
    team: str,
    season=None
) -> Dict[str, Any]:

    data = df[
        df["batting_team"] == team
    ].copy()

    if season is not None:
        data = data[
            data["season"] == season
        ]

    if data.empty:
        return {
            "team": team,
            "season": season,
            "phases": {}
        }

    data["phase"] = data["over"].apply(
        _get_phase
    )

    results = {}

    for phase in [
        "powerplay",
        "middle",
        "death"
    ]:

        phase_df = data[
            data["phase"] == phase
        ]

        runs = int(
            phase_df["runs_batter"].sum()
        )

        balls = int(
            phase_df["valid_ball"].sum()
        )

        strike_rate = (
            runs / balls * 100
            if balls > 0
            else 0.0
        )

        fours = int(
            (
                phase_df["runs_batter"] == 4
            ).sum()
        )

        sixes = int(
            (
                phase_df["runs_batter"] == 6
            ).sum()
        )

        dot_balls = int(
            (
                (phase_df["runs_batter"] == 0)
                &
                (phase_df["valid_ball"] == 1)
            ).sum()
        )

        results[phase] = {
            "runs": runs,
            "balls": balls,
            "strike_rate": round(
                strike_rate,
                2
            ),
            "fours": fours,
            "sixes": sixes,
            "dot_balls": dot_balls
        }

    return {
        "team": team,
        "season": season,
        "phases": results
    }

def get_team_batting_phase_trend(
    team: str
) -> Dict[str, Any]:

    seasons = sorted(
        df[
            df["batting_team"] == team
        ]["season"]
        .dropna()
        .unique()
    )

    results = []

    for season in seasons:

        stats = get_team_batting_phase_stats(
            team,
            season
        )

        results.append(stats)

    return {
        "team": team,
        "seasons": results
    }

# ============================================================
# TEAM BOWLING PHASE STATS
# ============================================================

def get_team_bowling_phase_stats(
    team: str,
    season=None
) -> Dict[str, Any]:

    data = df[
        df["bowling_team"] == team
    ].copy()

    if season is not None:
        data = data[
            data["season"] == season
        ]

    if data.empty:
        return {
            "team": team,
            "season": season,
            "phases": {}
        }

    data["phase"] = data["over"].apply(
        _get_phase
    )

    results = {}

    for phase in [
        "powerplay",
        "middle",
        "death"
    ]:

        phase_df = data[
            data["phase"] == phase
        ]

        # Valid deliveries only
        valid = phase_df[
            phase_df["valid_ball"] == 1
        ]

        balls = len(valid)

        # Runs charged to bowler
        runs_conceded = int(
            phase_df["runs_bowler"].sum()
        )

        economy = (
            runs_conceded / balls * 6
            if balls > 0
            else 0.0
        )

        # Bowler wickets only
        bowler_wickets = int(
            phase_df["bowler_wicket"].fillna(0).sum()
        )

        # Dot balls
        dot_balls = int(
            (
                (valid["runs_bowler"] == 0)
            ).sum()
        )

        dot_ball_percentage = (
            dot_balls / balls * 100
            if balls > 0
            else 0.0
        )

        # Boundaries conceded
        fours_conceded = int(
            (
                phase_df["runs_batter"] == 4
            ).sum()
        )

        sixes_conceded = int(
            (
                phase_df["runs_batter"] == 6
            ).sum()
        )

        results[phase] = {
            "runs_conceded": runs_conceded,
            "balls": balls,
            "economy": round(
                economy,
                2
            ),
            "wickets": bowler_wickets,
            "dot_balls": dot_balls,
            "dot_ball_percentage": round(
                dot_ball_percentage,
                2
            ),
            "fours_conceded": fours_conceded,
            "sixes_conceded": sixes_conceded
        }

    return {
        "team": team,
        "season": season,
        "phases": results
    }

def get_team_bowling_phase_trend(
    team: str
) -> Dict[str, Any]:

    seasons = sorted(
        df[
            df["bowling_team"] == team
        ]["season"]
        .dropna()
        .unique()
    )

    results = []

    for season in seasons:

        stats = get_team_bowling_phase_stats(
            team,
            season
        )

        results.append(stats)

    return {
        "team": team,
        "seasons": results
    }

# ============================================================
# TEAM FIELDING ANALYTICS
# ============================================================

def get_team_fielding_stats(
    team: str,
    season=None
) -> Dict[str, Any]:

    # When a team is bowling, it is the fielding team.
    data = df[
        df["bowling_team"] == team
    ].copy()

    if season is not None:
        data = data[
            data["season"] == season
        ]

    if data.empty:
        return {
            "team": team,
            "season": season,
            "matches": 0,
            "catches": 0,
            "run_outs": 0,
            "stumpings": 0,
            "fielding_dismissals": 0,
            "catches_per_match": 0.0,
            "run_outs_per_match": 0.0,
            "stumpings_per_match": 0.0,
            "fielding_dismissals_per_match": 0.0
        }

    # --------------------------------------------------------
    # Dismissal types
    # --------------------------------------------------------

    catches = int(
        (
            data["wicket_kind"] == "caught"
        ).sum()
    )

    run_outs = int(
        (
            data["wicket_kind"] == "run out"
        ).sum()
    )

    stumpings = int(
        (
            data["wicket_kind"] == "stumped"
        ).sum()
    )

    fielding_dismissals = (
        catches +
        run_outs +
        stumpings
    )

    # --------------------------------------------------------
    # Unique matches
    # --------------------------------------------------------

    matches = int(
        data["match_id"].nunique()
    )

    catches_per_match = (
        catches / matches
        if matches > 0
        else 0.0
    )

    run_outs_per_match = (
        run_outs / matches
        if matches > 0
        else 0.0
    )

    stumpings_per_match = (
        stumpings / matches
        if matches > 0
        else 0.0
    )

    fielding_dismissals_per_match = (
        fielding_dismissals / matches
        if matches > 0
        else 0.0
    )

    return {
        "team": team,
        "season": season,
        "matches": matches,

        "catches": catches,
        "run_outs": run_outs,
        "stumpings": stumpings,
        "fielding_dismissals": fielding_dismissals,

        "catches_per_match": round(
            catches_per_match,
            2
        ),

        "run_outs_per_match": round(
            run_outs_per_match,
            2
        ),

        "stumpings_per_match": round(
            stumpings_per_match,
            2
        ),

        "fielding_dismissals_per_match": round(
            fielding_dismissals_per_match,
            2
        )
    }


def get_team_fielding_trend(
    team: str
) -> Dict[str, Any]:

    seasons = sorted(
        df[
            df["bowling_team"] == team
        ]["season"]
        .dropna()
        .unique()
    )

    results = []

    for season in seasons:

        stats = get_team_fielding_stats(
            team,
            season
        )

        results.append(stats)

    # --------------------------------------------------------
    # Recent seasons
    # --------------------------------------------------------

    recent_seasons = [
        s for s in seasons
        if str(s) in {"2024", "2025", "2026"}
    ]

    recent = [
        x for x in results
        if str(x["season"]) in {
            "2024",
            "2025",
            "2026"
        }
    ]

    trend = "stable"

    if len(recent) >= 2:

        first = recent[0][
            "fielding_dismissals_per_match"
        ]

        last = recent[-1][
            "fielding_dismissals_per_match"
        ]

        change = last - first

        if change >= 0.25:
            trend = "improving"

        elif change <= -0.25:
            trend = "declining"

    else:
        change = 0.0

    return {
        "team": team,
        "seasons": results,
        "recent_seasons": recent,
        "recent_change_per_match": round(
            change,
            2
        ),
        "recent_trend": trend
    }

# ============================================================
# PACE vs SPIN — BOWLING
# ============================================================

def get_team_pace_spin_bowling(
    team: str,
    season=None
) -> Dict[str, Any]:

    data = df[
        df["bowling_team"] == team
    ].copy()

    if season is not None:
        data = data[
            data["season"] == season
        ]

    if data.empty:
        return {
            "team": team,
            "season": season,
            "styles": {}
        }

    style_map = get_bowler_style_map()

    data["bowling_style"] = (
        data["bowler"]
        .map(style_map)
        .fillna("unknown")
    )

    results = {}

    for style in ["pace", "spin"]:

        style_df = data[
            data["bowling_style"] == style
        ]

        if style_df.empty:
            continue

        valid = style_df[
            style_df["valid_ball"] == 1
        ]

        balls = len(valid)

        runs_conceded = int(
            style_df["runs_bowler"].sum()
        )

        economy = (
            runs_conceded / balls * 6
            if balls > 0
            else 0.0
        )

        wickets = int(
            style_df["bowler_wicket"]
            .fillna(0)
            .sum()
        )

        dot_balls = int(
            (
                valid["runs_bowler"] == 0
            ).sum()
        )

        dot_percentage = (
            dot_balls / balls * 100
            if balls > 0
            else 0.0
        )

        fours = int(
            (
                style_df["runs_batter"] == 4
            ).sum()
        )

        sixes = int(
            (
                style_df["runs_batter"] == 6
            ).sum()
        )

        results[style] = {
            "balls": balls,
            "runs_conceded": runs_conceded,
            "economy": round(economy, 2),
            "wickets": wickets,
            "dot_balls": dot_balls,
            "dot_ball_percentage": round(
                dot_percentage,
                2
            ),
            "fours_conceded": fours,
            "sixes_conceded": sixes
        }

    classified = data[
        data["bowling_style"].isin(
            ["pace", "spin"]
        )
    ]

    total_balls = int(
        data["valid_ball"].sum()
    )

    classified_balls = int(
        classified["valid_ball"].sum()
    )

    coverage = (
        classified_balls / total_balls * 100
        if total_balls > 0
        else 0.0
    )

    return {
        "team": team,
        "season": season,
        "styles": results,
        "coverage": {
            "total_valid_balls": total_balls,
            "classified_valid_balls": classified_balls,
            "coverage_percentage": round(
                coverage,
                2
            )
        }
    }
def get_team_pace_spin_bowling_trend(
    team: str
) -> Dict[str, Any]:

    seasons = sorted(
        df[
            df["bowling_team"] == team
        ]["season"]
        .dropna()
        .unique()
    )

    results = []

    for season in seasons:

        stats = get_team_pace_spin_bowling(
            team,
            season
        )

        results.append(stats)

    recent = [
        x for x in results
        if str(x["season"]) in {
            "2024",
            "2025",
            "2026"
        }
    ]

    return {
        "team": team,
        "seasons": results,
        "recent_seasons": recent
    }
# ============================================================
# PACE vs SPIN — BATTING
# ============================================================

def get_team_pace_spin_batting(
    team: str,
    season=None
) -> Dict[str, Any]:

    data = df[
        df["batting_team"] == team
    ].copy()

    if season is not None:
        data = data[
            data["season"] == season
        ]

    if data.empty:
        return {
            "team": team,
            "season": season,
            "styles": {},
            "coverage": {}
        }

    style_map = get_bowler_style_map()

    data["bowling_style"] = (
        data["bowler"]
        .map(style_map)
        .fillna("unknown")
    )

    results = {}

    for style in ["pace", "spin"]:

        style_df = data[
            data["bowling_style"] == style
        ]

        if style_df.empty:
            continue

        valid = style_df[
            style_df["valid_ball"] == 1
        ]

        balls = len(valid)

        runs = int(
            style_df["runs_batter"].sum()
        )

        strike_rate = (
            runs / balls * 100
            if balls > 0
            else 0.0
        )

        fours = int(
            (
                style_df["runs_batter"] == 4
            ).sum()
        )

        sixes = int(
            (
                style_df["runs_batter"] == 6
            ).sum()
        )

        dot_balls = int(
            (
                valid["runs_batter"] == 0
            ).sum()
        )

        dot_percentage = (
            dot_balls / balls * 100
            if balls > 0
            else 0.0
        )

        results[style] = {
            "balls": balls,
            "runs": runs,
            "strike_rate": round(
                strike_rate,
                2
            ),
            "fours": fours,
            "sixes": sixes,
            "dot_balls": dot_balls,
            "dot_ball_percentage": round(
                dot_percentage,
                2
            )
        }

    total_balls = int(
        data["valid_ball"].sum()
    )

    classified = data[
        data["bowling_style"].isin(
            ["pace", "spin"]
        )
    ]

    classified_balls = int(
        classified["valid_ball"].sum()
    )

    coverage = (
        classified_balls / total_balls * 100
        if total_balls > 0
        else 0.0
    )

    return {
        "team": team,
        "season": season,
        "styles": results,
        "coverage": {
            "total_valid_balls": total_balls,
            "classified_valid_balls": classified_balls,
            "coverage_percentage": round(
                coverage,
                2
            )
        }
    }
def get_team_pace_spin_batting_trend(
    team: str
) -> Dict[str, Any]:

    seasons = sorted(
        df[
            df["batting_team"] == team
        ]["season"]
        .dropna()
        .unique()
    )

    results = []

    for season in seasons:

        stats = get_team_pace_spin_batting(
            team,
            season
        )

        results.append(stats)

    recent = [
        x for x in results
        if str(x["season"]) in {
            "2024",
            "2025",
            "2026"
        }
    ]

    return {
        "team": team,
        "seasons": results,
        "recent_seasons": recent
    }
def get_venue_intelligence(venue: str) -> Dict[str, Any]:
    """Runs detailed intelligence and analytics for a venue."""
    vdf = df[df['venue'] == venue]
    matches = vdf.drop_duplicates('match_id')
    total_matches = matches['match_id'].nunique()

    if total_matches == 0:
        return {
            "venue": venue,
            "venue_type": "Balanced",
            "matches": 0,
            "toss_impact_percentage": 0.0,
            "bat_first_win_percentage": 0.0,
            "field_first_win_percentage": 0.0,
            "chasing_success_percentage": 0.0,
            "defending_success_percentage": 0.0,
            "average_target": 0.0,
            "average_first_innings_score": 0.0,
            "average_second_innings_score": 0.0,
            "highest_team_total": 0,
            "lowest_team_total": 0,
            "highest_successful_chase": 0,
            "lowest_successful_defence": 0
        }

    toss_match_win = (matches['toss_winner'] == matches['match_won_by']).sum()
    toss_impact = (toss_match_win / total_matches * 100)

    bat_first = matches[matches['toss_decision'] == "bat"]
    field_first = matches[matches['toss_decision'] == "field"]

    bat_first_wins = (bat_first['match_won_by'] == bat_first['batting_team']).sum()
    field_first_wins = (field_first['match_won_by'] == field_first['bowling_team']).sum()

    bat_first_pct = (bat_first_wins / len(bat_first) * 100) if len(bat_first) > 0 else 0.0
    field_first_pct = (field_first_wins / len(field_first) * 100) if len(field_first) > 0 else 0.0

    chasing_success = field_first_pct
    defending_success = bat_first_pct

    avg_target = vdf.groupby('match_id')['runs_target'].max().dropna().mean()
    avg_target = 0.0 if pd.isna(avg_target) else float(avg_target)

    avg_first_innings = vdf[vdf['innings'] == 1].groupby('match_id')['team_runs'].max().mean()
    avg_first_innings = 0.0 if pd.isna(avg_first_innings) else float(avg_first_innings)

    avg_second_innings = vdf[vdf['innings'] == 2].groupby('match_id')['team_runs'].max().mean()
    avg_second_innings = 0.0 if pd.isna(avg_second_innings) else float(avg_second_innings)

    innings_scores = vdf.groupby(['match_id', 'innings'])['team_runs'].max()
    highest_team_total = int(innings_scores.max()) if len(innings_scores) > 0 else 0

    valid_scores = innings_scores[innings_scores >= 50]
    lowest_team_total = int(valid_scores.min()) if len(valid_scores) > 0 else 0

    successful_chases = []
    successful_defences = []

    for match_id in vdf['match_id'].unique():
        match = vdf[vdf['match_id'] == match_id]
        innings1 = match[match['innings'] == 1]
        innings2 = match[match['innings'] == 2]

        if len(innings1) == 0 or len(innings2) == 0:
            continue

        first_team = innings1['batting_team'].iloc[0]
        second_team = innings2['batting_team'].iloc[0]
        winner = match['match_won_by'].iloc[0]

        first_score = innings1['team_runs'].max()
        second_score = innings2['team_runs'].max()

        if winner == first_team:
            successful_defences.append(first_score)
        elif winner == second_team:
            successful_chases.append(second_score)

    highest_successful_chase = int(max(successful_chases)) if successful_chases else 0
    lowest_successful_defence = int(min(successful_defences)) if successful_defences else 0

    if chasing_success > 55:
        venue_type = "Chasing Friendly"
    elif defending_success > 55:
        venue_type = "Defending Friendly"
    else:
        venue_type = "Balanced"

    return {
        "venue": venue,
        "venue_type": venue_type,
        "matches": int(total_matches),
        "toss_impact_percentage": round(toss_impact, 2),
        "bat_first_win_percentage": round(bat_first_pct, 2),
        "field_first_win_percentage": round(field_first_pct, 2),
        "chasing_success_percentage": round(chasing_success, 2),
        "defending_success_percentage": round(defending_success, 2),
        "average_target": round(avg_target, 2),
        "average_first_innings_score": round(avg_first_innings, 2),
        "average_second_innings_score": round(avg_second_innings, 2),
        "highest_team_total": highest_team_total,
        "lowest_team_total": lowest_team_total,
        "highest_successful_chase": highest_successful_chase,
        "lowest_successful_defence": lowest_successful_defence
    }

def get_teams_list() -> List[str]:
    """Returns a sorted list of all unique teams."""
    teams = sorted(df['batting_team'].dropna().unique().tolist())
    return teams

def get_venues_list() -> List[str]:
    """Returns a sorted list of all unique venues."""
    venues = sorted(df['venue'].dropna().unique().tolist())
    return venues

def get_players_list() -> List[str]:
    """Returns a sorted list of all unique players (both batters and bowlers)."""
    players = pd.concat([df['batter'], df['bowler']]).dropna().unique()
    return sorted(players.tolist())
