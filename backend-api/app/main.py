import os

from fastapi import FastAPI
from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse


from app.platform.auth.router import router as auth_router
from app.platform.organizations.router import router as organizations_router
from app.platform.users.router import router as users_router
from app.platform.modules.router import router as platform_modules_router
from app.platform.subscriptions.router import router as subscriptions_router
from app.platform.usage.router import router as usage_router
from app.livekit.router import router as livekit_router
from app.modules.ielts.reading.router import router as reading_router
from app.modules.ielts.writing.router import router as writing_router
from app.modules.ielts.listening.router import router as listening_router


def _cors_origins():
    raw = os.getenv("CORS_ORIGINS")
    if not raw:
        return ["http://localhost:3000", "http://127.0.0.1:3000"]
    return [o.strip() for o in raw.split(",") if o.strip()]


app = FastAPI(title="Modular AI Tutor Platform API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"ok": True, "service": "modular-ai-tutor-platform-api"}


@app.get("/api/platform/health")
def platform_health():
    return {"ok": True, "platform": "healthy"}


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": "internal_server_error", "detail": "An unexpected server error occurred."},
    )

# Canonical SaaS module routes.
app.include_router(reading_router, prefix="/api/modules/ielts")
app.include_router(writing_router, prefix="/api/modules/ielts")
app.include_router(listening_router, prefix="/api/modules/ielts")

# Legacy aliases kept during the route migration.
app.include_router(reading_router)
app.include_router(writing_router)
app.include_router(listening_router)
app.include_router(auth_router)
app.include_router(organizations_router)
app.include_router(users_router)
app.include_router(platform_modules_router)
app.include_router(subscriptions_router)
app.include_router(usage_router)
app.include_router(livekit_router)


@app.get("/")
def root():
    return {"ok": True, "service": "modular-ai-tutor-platform-api"}
