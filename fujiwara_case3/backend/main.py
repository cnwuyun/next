"""FastAPI エントリポイント."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from .config import APPROVAL_THRESHOLD, COMPANY_NAME, DEEPSEEK_API_KEY, DEEPSEEK_MODEL_NAME, FRONTEND_DIR
from .database import SessionLocal, init_db
from .routers import agent, dashboard, inventory, master, orders, plans, purchase
from .seed import seed_if_empty
from .services.writes import DomainError


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    with SessionLocal() as db:
        seed_if_empty(db)
    yield


app = FastAPI(title="NEXTY 販売・仕入・在庫管理", version="1.0.0", lifespan=lifespan)


@app.exception_handler(DomainError)
async def _domain_error_handler(_request: Request, exc: DomainError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.get("/api/health")
def health():
    with SessionLocal() as db:
        from .models import Product

        product_count = db.query(Product).count()
    return {
        "status": "ok",
        "company": COMPANY_NAME,
        "model": DEEPSEEK_MODEL_NAME,
        "ai_configured": bool(DEEPSEEK_API_KEY),
        "approval_threshold": APPROVAL_THRESHOLD,
        "product_count": product_count,
    }


for router in (master.router, dashboard.router, plans.router, orders.router, inventory.router, purchase.router, agent.router):
    app.include_router(router)

app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
