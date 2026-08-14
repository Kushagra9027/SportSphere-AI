from fastapi import APIRouter, Query
from backend.schemas.chat import ChatRequest
from backend.services.chat_service import process_question

router = APIRouter()

def handle_chat(question: str):
    return process_question(question)

# Supports POST /chat (root of the router)
@router.post("/")
@router.post("")
def chat_post(request: ChatRequest):
    return handle_chat(request.question)

# Supports GET /chat (for testing in browser)
@router.get("/")
@router.get("")
def chat_get(question: str = Query(..., description="The question/query to process")):
    return handle_chat(question)

# Supports POST /chat/chat (legacy path)
@router.post("/chat")
def chat_post_legacy(request: ChatRequest):
    return handle_chat(request.question)

# Supports GET /chat/chat (legacy path for testing in browser)
@router.get("/chat")
def chat_get_legacy(question: str = Query(..., description="The question/query to process")):
    return handle_chat(question)