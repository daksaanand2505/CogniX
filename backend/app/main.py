
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.products import router as products_router
from app.providers.manager import provider_manager


app = FastAPI(
    title="CogniX API",
    description="Backend API for CogniX - Intelligence Behind Every Purchase.",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products_router)


@app.get("/api/health")
async def health_check():
    return {
        "status": "ok",
        "service": "CogniX API",
        "message": "Backend is running.",
    }


@app.get("/api/providers/status")
async def provider_status():
    return await provider_manager.get_status()
