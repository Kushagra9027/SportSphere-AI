from fastapi import APIRouter
import services.news_service as service
from schemas.news import NewsResponse

router = APIRouter()

@router.get("/sports-news", response_model=NewsResponse)
def get_sports_news() -> NewsResponse:
    """Fetches combined cricket and soccer news articles."""
    return NewsResponse(**service.get_sports_news())
