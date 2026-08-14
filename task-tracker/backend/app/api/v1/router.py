from fastapi import APIRouter

from app.api.v1 import auth, buckets, health, tasks

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(buckets.router, prefix="/buckets", tags=["buckets"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
api_router.include_router(health.router, prefix="/health", tags=["health"])