"""販売計画・内示・不足 API."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import SalesPlan
from ..schemas import ForecastUpdate, SalesPlanUpdate
from ..services import analytics, writes

router = APIRouter(prefix="/api", tags=["plans"])


@router.get("/sales-plans")
def list_plans(
    month: Optional[str] = None,
    customer_id: Optional[int] = None,
    product_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    target = month or analytics.default_month(db)
    return {
        "month": target,
        "month_label": analytics.month_label(target),
        "rows": analytics.plan_rows(db, target, customer_id, product_id),
    }


@router.patch("/sales-plans/{plan_id}")
def update_plan(plan_id: int, payload: SalesPlanUpdate, db: Session = Depends(get_db)):
    plan = db.get(SalesPlan, plan_id)
    if plan is None:
        raise HTTPException(status_code=404, detail="販売計画が見つかりません。")
    updated = writes.update_sales_plan(db, plan, payload.plan_qty, payload.note, updated_by="manual")
    return {
        "id": updated.id,
        "plan_qty": updated.plan_qty,
        "previous_qty": updated.previous_qty,
        "updated_by": updated.updated_by,
        "note": updated.note,
    }


@router.get("/sales-plans/{plan_id}/forecasts")
def list_plan_forecasts(plan_id: int, db: Session = Depends(get_db)):
    """販売計画に対応する内示のバージョン履歴を返す."""
    plan = db.get(SalesPlan, plan_id)
    if plan is None:
        raise HTTPException(status_code=404, detail="販売計画が見つかりません。")
    versions = analytics.forecast_versions(db, plan.month, plan.customer_id, plan.product_id)
    latest = versions[-1] if versions else None
    return {
        "plan_id": plan.id,
        "month": plan.month,
        "customer_id": plan.customer_id,
        "customer_name": plan.customer.name,
        "product_id": plan.product_id,
        "product_code": plan.product.code,
        "product_name": plan.product.name,
        "quantity": latest["quantity"] if latest else plan.plan_qty,
        "revision": latest["revision"] if latest else None,
        "version_count": len(versions),
        "versions": versions,
    }


@router.post("/sales-plans/{plan_id}/forecast")
def change_plan_forecast(plan_id: int, payload: ForecastUpdate, db: Session = Depends(get_db)):
    """内示数量を変更し、新しいバージョンとして履歴に残す（月内で何回でも変更可能）."""
    plan = db.get(SalesPlan, plan_id)
    if plan is None:
        raise HTTPException(status_code=404, detail="販売計画が見つかりません。")

    updated, notice, created = writes.set_forecast_quantity(
        db, plan, payload.quantity, note=payload.note, updated_by="manual"
    )
    versions = analytics.forecast_versions(db, updated.month, updated.customer_id, updated.product_id)
    latest = versions[-1]
    return {
        "plan_id": updated.id,
        "month": updated.month,
        "customer_name": updated.customer.name,
        "product_name": updated.product.name,
        "revision": notice.revision,
        "quantity": notice.quantity,
        "previous_qty": latest["previous_qty"],
        "delta": latest["delta"],
        "change": latest["change"],
        "created": created,
        "version_count": len(versions),
        "plan_qty": updated.plan_qty,
    }


@router.get("/forecast-increases")
def list_forecast_increases(month: Optional[str] = None, db: Session = Depends(get_db)):
    target = month or analytics.default_month(db)
    return {
        "month": target,
        "month_label": analytics.month_label(target),
        "rows": analytics.forecast_increase_rows(db, target),
    }


@router.get("/shortages")
def list_shortages(month: Optional[str] = None, db: Session = Depends(get_db)):
    target = month or analytics.default_month(db)
    current = {row["product_id"]: row for row in analytics.shortage_rows(db, target, use_forecast=False)}
    projected = analytics.shortage_rows(db, target, use_forecast=True)
    rows = []
    for row in projected:
        before = current.get(row["product_id"], {})
        rows.append(
            {
                **row,
                "current_shortage_qty": before.get("shortage_qty", 0),
                "current_suggested_qty": before.get("suggested_qty", 0),
                "current_amount": before.get("amount", 0),
            }
        )
    return {"month": target, "month_label": analytics.month_label(target), "rows": rows}
