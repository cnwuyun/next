"""ダッシュボード API."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..services import analytics

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/summary")
def summary(month: Optional[str] = None, db: Session = Depends(get_db)):
    target = month or analytics.default_month(db)
    return analytics.dashboard_summary(db, target)
