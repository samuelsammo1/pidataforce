"""Main FastAPI application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.marketplace import router as marketplace_router
from app.api.v1.auth import router as auth_router
from app.api.v1.workspace import router as workspace_router

app = FastAPI(
    title="PiDataForce API",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://pidataforce-platform.vercel.app",
        "https://pidataforce.vercel.app",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/v1")
app.include_router(marketplace_router, prefix="/v1/payments")
app.include_router(workspace_router, prefix="/v1")


@app.get("/")
async def root():
    return {"message": "PiDataForce API"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
