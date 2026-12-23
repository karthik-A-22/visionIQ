from fastapi import APIRouter

from app.api.routes import health, objects, search, videos

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(videos.router)
api_router.include_router(objects.router)
api_router.include_router(search.router)