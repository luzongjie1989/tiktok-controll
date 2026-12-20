from fastapi import APIRouter

from app.api import accounts, affiliate, analytics, devices, tasks, ws

api_router = APIRouter()
api_router.include_router(devices.router)
api_router.include_router(accounts.router)
api_router.include_router(tasks.router)
api_router.include_router(affiliate.router)
api_router.include_router(analytics.router)
api_router.include_router(ws.router)
