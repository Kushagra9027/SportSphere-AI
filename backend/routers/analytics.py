from fastapi import APIRouter, HTTPException
from typing import Dict, List
from backend.services import analytics_service as service
from backend.schemas.analytics import (
    MatchCountResponse,
    PlayerSummaryResponse,
    VenueDetailsResponse,
    BatsmanVsTeamResponse,
    BowlerVsTeamResponse,
    PlayerVsPlayerResponse,
    PlayerComparisonResponse,
    PlayerFormResponse,
    TeamFormResponse,
    H2HResponse,
    VenueIntelligenceResponse
)

router = APIRouter()

@router.get("/matches/count", response_model=MatchCountResponse)
def total_matches() -> MatchCountResponse:
    """Returns total matches count."""
    return MatchCountResponse(total_matches=service.get_total_matches_count())

@router.get("/team-runs", response_model=Dict[str, int])
def team_runs() -> Dict[str, int]:
    """Returns runs scored by each team."""
    return service.get_team_runs_stats()

@router.get("/plsum/{player}", response_model=PlayerSummaryResponse)
def plsum(player: str) -> PlayerSummaryResponse:
    """Returns individual player statistics summary."""
    return PlayerSummaryResponse(**service.get_player_summary(player))

@router.get("/toss_win", response_model=Dict[str, int])
def toss_win() -> Dict[str, int]:
    """Returns total toss wins for each team."""
    return service.get_toss_win_stats()

@router.get("/t-mwin", response_model=Dict[str, int])
def tmwin() -> Dict[str, int]:
    """Returns stats of matches won by team who also won the toss."""
    return service.get_toss_to_match_win_stats()

@router.get("/venue/{venue}", response_model=VenueDetailsResponse)
def venue_details(venue: str) -> VenueDetailsResponse:
    """Returns statistics for a specific venue."""
    return VenueDetailsResponse(**service.get_venue_details(venue))

@router.get("/batsman_vs_team/{player}/{team}", response_model=BatsmanVsTeamResponse)
def bvsteam(player: str, team: str) -> BatsmanVsTeamResponse:
    """Returns batsman performance statistics against a specific team."""
    return BatsmanVsTeamResponse(**service.get_batsman_vs_team(player, team))

@router.get("/bowler_vs_team/{player}/{team}", response_model=BowlerVsTeamResponse)
def bovsteam(player: str, team: str) -> BowlerVsTeamResponse:
    """Returns bowler performance statistics against a specific team."""
    return BowlerVsTeamResponse(**service.get_bowler_vs_team(player, team))

@router.get("/p_v_p/{batsman}/{bowler}", response_model=PlayerVsPlayerResponse)
def htoh(batsman: str, bowler: str) -> PlayerVsPlayerResponse:
    """Returns career stats comparing batsman vs bowler (head-to-head)."""
    return PlayerVsPlayerResponse(**service.get_player_vs_player(batsman, bowler))

@router.get("/compare/{player1}/{player2}", response_model=PlayerComparisonResponse)
def compare(player1: str, player2: str) -> PlayerComparisonResponse:
    """Returns direct comparison between two players."""
    return PlayerComparisonResponse(**service.get_player_comparison(player1, player2))

@router.get("/top-bastman", response_model=Dict[str, int])
def top_bastman() -> Dict[str, int]:
    """Returns top 10 batsmen by runs."""
    return service.get_top_batsmen()

@router.get("/top-bowlers", response_model=Dict[str, int])
def top_bowlers() -> Dict[str, int]:
    """Returns top 10 bowlers by wickets."""
    return service.get_top_bowlers()

@router.get("/most-sixes", response_model=Dict[str, int])
def most_sixes() -> Dict[str, int]:
    """Returns top 10 batsmen by sixes hit."""
    return service.get_most_sixes()

@router.get("/strike-rate", response_model=Dict[str, float])
def strike_rate() -> Dict[str, float]:
    """Returns top 10 batsmen by strike rate (min 100 balls faced)."""
    return service.get_strike_rate_leaders()

@router.get("/player-form/{player}", response_model=PlayerFormResponse)
def player_form(player: str) -> PlayerFormResponse:
    """Returns career batting form of a player over their last 10 matches."""
    return PlayerFormResponse.model_validate(service.get_player_form(player))

@router.get("/team-form/{team}", response_model=TeamFormResponse)
def team_form(team: str) -> TeamFormResponse:
    """Returns recent team match forms and statistics."""
    return TeamFormResponse(**service.get_team_form(team))

@router.get("/h2h/{team1}/{team2}", response_model=H2HResponse)
def h2h(team1: str, team2: str) -> H2HResponse:
    """Returns head-to-head match records between two teams."""
    return H2HResponse(**service.get_h2h_analytics(team1, team2))

@router.get("/venue-intelligence/{venue}", response_model=VenueIntelligenceResponse)
def venue_intelligence(venue: str) -> VenueIntelligenceResponse:
    """Returns in-depth analytics and information about a venue."""
    return VenueIntelligenceResponse(**service.get_venue_intelligence(venue))
