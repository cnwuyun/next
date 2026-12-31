"""マスタ系 API."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Customer, Product, Supplier
from ..services import analytics

router = APIRouter(prefix="/api/master", tags=["master"])


@router.get("/customers")
def list_customers(db: Session = Depends(get_db)):
    rows = db.query(Customer).order_by(Customer.code).all()
    return [
        {
            "id": row.id,
            "code": row.code,
            "name": row.name,
            "industry": row.industry,
            "contact": row.contact,
            "credit_limit": row.credit_limit,
        }
        for row in rows
    ]


@router.get("/suppliers")
def list_suppliers(db: Session = Depends(get_db)):
    rows = db.query(Supplier).order_by(Supplier.code).all()
    return [
        {
            "id": row.id,
            "code": row.code,
            "name": row.name,
            "country": row.country,
            "lead_time_days": row.lead_time_days,
            "payment_terms": row.payment_terms,
        }
        for row in rows
    ]


@router.get("/products")
def list_products(db: Session = Depends(get_db)):
    rows = db.query(Product).options(joinedload(Product.supplier)).order_by(Product.code).all()
    return [
        {
            "id": row.id,
            "code": row.code,
            "name": row.name,
            "category": row.category,
            "unit": row.unit,
            "unit_price": row.unit_price,
            "unit_cost": row.unit_cost,
            "safety_stock": row.safety_stock,
            "lot_size": row.lot_size,
            "moq": row.moq,
            "supplier_id": row.supplier_id,
            "supplier_name": row.supplier.name if row.supplier else "",
        }
        for row in rows
    ]


@router.get("/months")
def list_months(db: Session = Depends(get_db)):
    return {
        "months": analytics.available_months(db),
        "default_month": analytics.default_month(db),
        "current_month": analytics.current_month(),
    }
