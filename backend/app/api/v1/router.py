from fastapi import APIRouter
from app.api.v1.endpoints import health, analysis, charts, reddit, auth, chat

api_router = APIRouter()

api_router.include_router(health.router, prefix="/health", tags=["Health"])
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["Analysis"])
api_router.include_router(charts.router, prefix="/charts", tags=["Charts"])
api_router.include_router(reddit.router, prefix="/reddit", tags=["Reddit"])
api_router.include_router(chat.router, prefix="/chat", tags=["Chat"])
