"""CORS middleware configuration."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings


class CORSSettings(BaseSettings):
    """CORS configuration loaded from environment."""

    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    class Config:
        env_file = ".env"
        extra = "ignore"


cors_settings = CORSSettings()


def add_cors_middleware(app: FastAPI) -> None:
    """Register CORS middleware on the FastAPI app."""
    origins = [origin.strip() for origin in cors_settings.CORS_ORIGINS.split(",")]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
