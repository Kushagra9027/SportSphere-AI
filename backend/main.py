from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers.analytics import router as analytics_router
from backend.routers.prediction import router as prediction_router
from backend.routers.news import router as news_router
from backend.routers.chat import router as chat_router

app = FastAPI(title="SportSphere AI", version="2.0.0")

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers with prefixes
app.include_router(analytics_router, prefix="/analytics", tags=["Analytics"])
app.include_router(prediction_router, prefix="/prediction", tags=["Prediction"])
app.include_router(news_router, prefix="/news", tags=["News"])
app.include_router(chat_router, prefix="/chat", tags=["Chat"])

@app.get("/")
def home():
    """Root health check endpoint."""
    return {"message": "SportSphere AI Backend Running"}