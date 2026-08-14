from fastapi import APIRouter
from typing import List
import backend.services.prediction_service as pred_service
import backend.services.analytics_service as analytics_service
from backend.schemas.prediction import PredictionResponse, ModelInfoResponse

router = APIRouter()

@router.get("/predict-match", response_model=PredictionResponse)
def predict_match(
    batting_team: str,
    bowling_team: str,
    venue: str,
    toss_winner: str,
    toss_decision: str,
    season: int
) -> PredictionResponse:
    """Predicts the winner of a match based on team strength, form, H2H, and venue."""
    return PredictionResponse(
        **pred_service.predict_match(
            batting_team=batting_team,
            bowling_team=bowling_team,
            venue=venue,
            toss_winner=toss_winner,
            toss_decision=toss_decision,
            season=season
        )
    )

@router.get("/model-info", response_model=ModelInfoResponse)
def model_info() -> ModelInfoResponse:
    """Returns information about the trained prediction model."""
    return ModelInfoResponse(**pred_service.get_model_info())

@router.get("/teams", response_model=List[str])
def teams() -> List[str]:
    """Returns a sorted list of unique team names."""
    return analytics_service.get_teams_list()

@router.get("/venues", response_model=List[str])
def venues() -> List[str]:
    """Returns a sorted list of unique venue names."""
    return analytics_service.get_venues_list()

@router.get("/players", response_model=List[str])
def players() -> List[str]:
    """Returns a sorted list of unique player names."""
    return analytics_service.get_players_list()
