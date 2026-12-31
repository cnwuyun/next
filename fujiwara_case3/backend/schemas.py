"""リクエスト/レスポンス用スキーマ."""
from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


class SalesPlanUpdate(BaseModel):
    plan_qty: int = Field(gt=0, le=10_000_000)
    note: str = ""


class ForecastUpdate(BaseModel):
    """内示の変更（新しいバージョンとして登録）."""

    quantity: int = Field(gt=0, le=10_000_000)
    note: str = ""


class SalesOrderCreate(BaseModel):
    customer_id: int
    product_id: int
    quantity: int = Field(gt=0, le=10_000_000)
    unit_price: int | None = Field(default=None, ge=0)
    order_date: date
    delivery_date: date
    status: str = "受注"


class SalesOrderUpdate(BaseModel):
    status: str | None = None
    quantity: int | None = Field(default=None, gt=0, le=10_000_000)
    delivery_date: date | None = None


class PurchaseRequestCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, le=10_000_000)
    required_date: date
    reason: str = ""
    supplier_id: int | None = None


class PurchaseStatusUpdate(BaseModel):
    status: str
    approver_note: str = ""


class ChatRequest(BaseModel):
    session_id: str
    message: str = Field(min_length=1, max_length=4000)
