from pydantic import BaseModel
from typing import Dict, Any

class ChatRequest(BaseModel):
    question: str

class ChatResponse(BaseModel):
    question: str
    intent: str
    entities: Dict[str, Any]
