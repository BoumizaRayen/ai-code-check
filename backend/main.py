"""
AI-Code-Check (ACC) — Main FastAPI Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.database import init_db
from app.routes.auth_routes import router as auth_router
from app.routes.analysis_routes import router as analysis_router

settings = get_settings()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "API pour l'analyse de code source afin d'estimer la probabilité "
            "qu'il ait été généré par un LLM (ChatGPT, Copilot, Claude)."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS — allow Flutter app to connect
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, restrict this
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Initialize database
    init_db()

    # Include routers
    app.include_router(auth_router)
    app.include_router(analysis_router)

    @app.get("/", tags=["Root"])
    def root():
        return {
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "status": "running",
            "docs": "/docs",
        }

    @app.get("/health", tags=["Health"])
    def health():
        return {"status": "healthy"}

    return app


app = create_app()
