"""購買申請 API."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Product, PurchaseRequest
from ..schemas import PurchaseRequestCreate, PurchaseStatusUpdate
from ..services import analytics, writes

router = APIRouter(prefix="/api/purchase-requests", tags=["purchase"])


@router.get("")
def list_purchase_requests(
    status: Optional[str] = None,
    month: Optional[str] = None,
    db: Session = Depends(get_db),
):
    rows = analytics.purchase_rows(db, status, month)
    return {
        "rows": rows,
        "threshold": writes.approval_threshold(db),
        "summary": {
            "pending_count": sum(1 for row in rows if row["status"] == "承認待ち"),
            "pending_amount": sum(row["amount"] for row in rows if row["status"] == "承認待ち"),
            "approved_amount": sum(row["amount"] for row in rows if row["status"] == "承認済"),
        },
    }


@router.post("")
def create_purchase_request(payload: PurchaseRequestCreate, db: Session = Depends(get_db)):
    if db.get(Product, payload.product_id) is None:
        raise HTTPException(status_code=404, detail="商品が見つかりません。")
    request = writes.create_purchase_request(
        db,
        product_id=payload.product_id,
        quantity=payload.quantity,
        required_date=payload.required_date,
        reason=payload.reason,
        source="manual",
        supplier_id=payload.supplier_id,
    )
    return analytics.purchase_dict(request)


@router.patch("/{request_id}/status")
def update_status(request_id: int, payload: PurchaseStatusUpdate, db: Session = Depends(get_db)):
    request = db.get(PurchaseRequest, request_id)
    if request is None:
        raise HTTPException(status_code=404, detail="購買申請が見つかりません。")
    updated = writes.set_purchase_status(db, request, payload.status, payload.approver_note)
    return analytics.purchase_dict(updated)
