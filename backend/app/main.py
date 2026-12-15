"""Main FastAPI application."""

from fastapi import FastAPI

from app.api.v1.marketplace import router as marketplace_router
from app.api.v1.auth import router as auth_router

app = FastAPI(
    title="PiDataForce API",
    version="0.1.0",
)

# Register API routers
app.include_router(auth_router, prefix="/v1")
app.include_router(marketplace_router, prefix="/v1/payments")


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "PiDataForce API"}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}