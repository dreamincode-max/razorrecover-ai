import logging
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.db import db_client
from app.routers import (
    dashboard, cases, audit, analytics, simulation, agents, ml, policies, evaluation, auth
)

logger = logging.getLogger("razorrecover.main")

# Disable interactive docs in production if desired
docs_url = None if settings.ENVIRONMENT.lower() == "production" else "/docs"
redoc_url = None if settings.ENVIRONMENT.lower() == "production" else "/redoc"

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    docs_url=docs_url,
    redoc_url=redoc_url,
)

# Configure CORS dynamically for local & deployed frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_origin_regex=r"^https?://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(cases.router)
app.include_router(audit.router)
app.include_router(analytics.router)
app.include_router(simulation.router)
app.include_router(agents.router)
app.include_router(ml.router)
app.include_router(policies.router)
app.include_router(evaluation.router)

# Global Exception Handler to prevent Error Leakage & Internal Traceback Exposure
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception on {request.url}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "message": "An internal error occurred. Detailed tracebacks are suppressed for security.",
            "path": str(request.url.path)
        }
    )

@app.get("/", tags=["Health"])
@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "service": "razorrecover-backend",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "database_connected": db_client.is_connected,
        "payment_provider": settings.PAYMENT_PROVIDER,
        "ai_provider": settings.AI_PROVIDER
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
