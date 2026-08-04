from pydantic import BaseModel
from typing import List, Dict, Any

class MatchInfoSchema(BaseModel):
    batting_team: str
    bowling_team: str
    venue: str
    toss_winner: str
    toss_decision: str
    season: int

class PredictionFeaturesSchema(BaseModel):
    batting_team_strength: float
    bowling_team_strength: float
    batting_team_form: float
    bowling_team_form: float
    batting_team_h2h: float
    bowling_team_h2h: float
    batting_team_venue_strength: float
    bowling_team_venue_strength: float

class PredictionResponse(BaseModel):
    predicted_winner: str
    confidence: float
    match_info: MatchInfoSchema
    features: PredictionFeaturesSchema

class ModelInfoResponse(BaseModel):
    model: str
    accuracy: str
    features: List[str]
