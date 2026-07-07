"""FastAPI backend for MailGenius AI."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes.auth import router as auth_router
from backend.routes.emails import router as emails_router
from backend.routes.health import router as health_router

app = FastAPI(
    title="MailGenius AI API",
    description="Production REST API for MailGenius AI email assistant",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, tags=["Health"])
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(emails_router, prefix="/api/v1/emails", tags=["Emails"])
