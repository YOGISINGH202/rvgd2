from fastapi import APIRouter
from .auth import router as auth_router
from .users import router as users_router
from .pois import router as pois_router
from .gems import router as gems_router
from .events import router as events_router
from .ai import router as ai_router
from .chat import router as chat_router
from .itinerary import router as itinerary_router
from .guides import router as guides_router
from .leaderboard import router as leaderboard_router
from .safety import router as safety_router
from .feedback import router as feedback_router
from .notifications import router as notifications_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(pois_router)
api_router.include_router(gems_router)
api_router.include_router(events_router)
api_router.include_router(ai_router)
api_router.include_router(chat_router)
api_router.include_router(itinerary_router)
api_router.include_router(guides_router)
api_router.include_router(leaderboard_router)
api_router.include_router(safety_router)
api_router.include_router(feedback_router)
api_router.include_router(notifications_router)