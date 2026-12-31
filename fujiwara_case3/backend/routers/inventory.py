"""在庫 API（参照のみ・入出庫なし）."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..services import analytics

router = APIRouter(prefix="/api/inventory", tags=["inventory"])


@router.get("")
def list_inventory(
    q: str = "",
    month: Optional[str] = None,
    db: Session = Depends(get_db),
):
    target = month or analytics.default_month(db)
    rows = analytics.inventory_rows(db, target, q)
    return {
        "month": target,
        "rows": [
            {
                "product_id": row["product_id"],
                "product_code": row["product_code"],
                "product_name": row["product_name"],
                "category": row["category"],
                "unit": row["unit"],
                "unit_cost": row["unit_cost"],
                "unit_price": row["unit_price"],
                "inventory_qty": row["inventory_qty"],
                "reserved_qty": row["reserved_qty"],
                "available_qty": row["available_qty"],
                "safety_stock": row["safety_stock"],
                "incoming_qty": row["incoming_qty"],
                "open_order_qty": row["open_order_qty"],
                "shortage_qty": row["shortage_qty"],
                "stock_value": row["available_qty"] * row["unit_cost"],
                "supplier_name": row["supplier_name"],
                "stock_status": row["stock_status"],
            }
            for row in rows
        ],
    }
