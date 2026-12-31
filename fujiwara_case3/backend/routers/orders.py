"""販売注文 API."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Customer, SalesOrder
from ..schemas import SalesOrderCreate, SalesOrderUpdate
from ..services import analytics, writes

router = APIRouter(prefix="/api/sales-orders", tags=["orders"])


def _order_dict(row: SalesOrder) -> dict:
    return {
        "id": row.id,
        "order_no": row.order_no,
        "order_date": row.order_date.isoformat(),
        "customer_id": row.customer_id,
        "customer_name": row.customer.name if row.customer else "",
        "product_id": row.product_id,
        "product_code": row.product.code if row.product else "",
        "product_name": row.product.name if row.product else "",
        "unit": row.product.unit if row.product else "",
        "quantity": row.quantity,
        "unit_price": row.unit_price,
        "amount": row.amount,
        "delivery_date": row.delivery_date.isoformat(),
        "status": row.status,
    }


@router.get("")
def list_orders(
    month: Optional[str] = None,
    customer_id: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(SalesOrder).options(
        joinedload(SalesOrder.customer), joinedload(SalesOrder.product)
    )
    if month:
        start, end = analytics.parse_month(month)
        query = query.filter(SalesOrder.delivery_date >= start, SalesOrder.delivery_date <= end)
    if customer_id:
        query = query.filter(SalesOrder.customer_id == customer_id)
    if status and status != "all":
        query = query.filter(SalesOrder.status == status)
    rows = query.order_by(SalesOrder.delivery_date.asc(), SalesOrder.id.asc()).all()
    return {"rows": [_order_dict(row) for row in rows]}


@router.post("")
def create_order(payload: SalesOrderCreate, db: Session = Depends(get_db)):
    if db.get(Customer, payload.customer_id) is None:
        raise HTTPException(status_code=404, detail="顧客が見つかりません。")
    order = writes.create_sales_order(
        db,
        customer_id=payload.customer_id,
        product_id=payload.product_id,
        quantity=payload.quantity,
        order_date=payload.order_date,
        delivery_date=payload.delivery_date,
        status=payload.status,
        unit_price=payload.unit_price,
    )
    return _order_dict(order)


@router.patch("/{order_id}")
def update_order(order_id: int, payload: SalesOrderUpdate, db: Session = Depends(get_db)):
    order = db.get(SalesOrder, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="販売注文が見つかりません。")
    updated = writes.update_sales_order(
        db,
        order,
        status=payload.status,
        quantity=payload.quantity,
        delivery_date=payload.delivery_date,
    )
    return _order_dict(updated)
