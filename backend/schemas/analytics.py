from pydantic import BaseModel, Field
from typing import List, Dict


class MatchCountResponse(BaseModel):
    total_matches: int

class PlayerSummaryResponse(BaseModel):
    player: str
    runs: int
    balls: int
    fours: int
    sixes: int
    strike_rate: float

class VenueDetailsResponse(BaseModel):
    venue: str
    matches: int
    toss_win_match_win_percentage: float

class BatsmanVsTeamResponse(BaseModel):
    player: str
    team: str
    runs: int
    balls: int
    fours: int
    sixes: int
    strike_rate: float

class BowlerVsTeamResponse(BaseModel):
    bowler: str
    opposition: str
    wickets: int
    runs_conceded: int
    balls_bowled: int
    economy: float
    average: float

class BattingHeadToHead(BaseModel):
    runs: int
    balls: int
    fours: int
    sixes: int
    average: float
    strike_rate: float
    boundary_percentage: float
    balls_per_boundary: float

class BowlingHeadToHead(BaseModel):
    wickets: int
    dot_balls: int
    economy: float
    strike_rate: float
    dot_ball_percentage: float

class PlayerVsPlayerResponse(BaseModel):
    batsman: str
    bowler: str
    matches: int
    batting: BattingHeadToHead
    bowling: BowlingHeadToHead

class ComparisonPlayerStats(BaseModel):
    name: str
    runs: int
    balls: int
    strike_rate: float

class PlayerComparisonResponse(BaseModel):
    player1: ComparisonPlayerStats
    player2: ComparisonPlayerStats

class PlayerFormResponse(BaseModel):
    player: str
    last_10_scores: List[int]
    average: float
    fifties: int = Field(..., alias="50s")
    hundreds: int = Field(..., alias="100s")
    highest_score: int

    class Config:
        populate_by_name = True
        by_alias = True


class TeamFormResponse(BaseModel):
    team: str
    last_10_results: List[str]
    win_percentage: float

class H2HResponse(BaseModel):
    team1: str
    team2: str
    matches: int
    team1_wins: int
    team2_wins: int
    team1_win_pct: float
    team2_win_pct: float

class VenueIntelligenceResponse(BaseModel):
    venue: str
    venue_type: str
    matches: int
    toss_impact_percentage: float
    bat_first_win_percentage: float
    field_first_win_percentage: float
    chasing_success_percentage: float
    defending_success_percentage: float
    average_target: float
    average_first_innings_score: float
    average_second_innings_score: float
    highest_team_total: int
    lowest_team_total: int
    highest_successful_chase: int
    lowest_successful_defence: int
