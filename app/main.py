from fastapi import Depends, FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1 import api_router
from app.core.config import settings
from app.core.database import get_db


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
)


app.include_router(
    api_router,
    prefix="/api/v1",
)

app.mount(
    "/ui",
    StaticFiles(directory="app/static", html=True),
    name="ui",
)


@app.get("/")
async def root():
    return {
        "message": settings.app_name,
        "status": "running",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
    }


@app.get("/health/db")
async def database_health(
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(text("SELECT 1"))

    return {
        "database": result.scalar(),
    }