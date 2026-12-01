import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response

from berun.api import accounts, admin, listings, messages, support
from berun.db.connection import DB, create_pool
from berun.db.migrate import migrate
from berun.db.seed import seed_demo


@asynccontextmanager
async def lifespan(app: FastAPI):
    pool = create_pool()
    pool.open()
    try:
        with pool.connection() as db:
            migrate(db)
            if os.environ.get("BERUN_DEMO", "1") == "1":
                seed_demo(db)
        app.state.pool = pool
        yield
    finally:
        pool.close()


app = FastAPI(
    title="Berun", lifespan=lifespan, max_body_size=5_000_000,
    docs_url="/api/docs", openapi_url="/api/openapi.json", redoc_url=None,
    swagger_ui_oauth2_redirect_url="/api/docs/oauth2-redirect",
)
for module in (accounts, listings, messages, support, admin):
    app.include_router(module.router, prefix="/api", tags=[module.__name__.rsplit(".", 1)[-1]])


@app.get("/api/health", include_in_schema=False)
def health(db: DB) -> dict:
    db.execute("SELECT 1")
    return {"ok": True}


@app.middleware("http")
async def same_origin_writes(request: Request, call_next):
    if request.method not in {"GET", "HEAD", "OPTIONS"} and request.url.path.startswith("/api/"):
        origin = request.headers.get("origin")
        if origin and origin.rstrip("/") != str(request.base_url).rstrip("/"):
            return Response(status_code=403)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if request.url.path.startswith("/api/") and not request.url.path.startswith("/api/photos/"):
        response.headers["Cache-Control"] = "no-store"
    return response
