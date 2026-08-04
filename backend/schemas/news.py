from pydantic import BaseModel
from typing import List, Optional

class NewsArticleSchema(BaseModel):
    title: Optional[str] = None
    url: Optional[str] = None
    image: Optional[str] = None
    source: Optional[str] = None
    sport: str

class NewsResponse(BaseModel):
    news: List[NewsArticleSchema]
