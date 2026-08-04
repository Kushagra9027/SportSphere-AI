from typing import Dict, List, Any, Tuple
import pandas as pd
import numpy as np
from data_loader import df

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
