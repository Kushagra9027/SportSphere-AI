from fastapi import APIRouter
import services.chat_service as service
from schemas.chat import ChatRequest, ChatResponse

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """Processes natural language questions about cricket statistics (currently placeholder mock)."""
    return ChatResponse(**service.process_question(request.question))
