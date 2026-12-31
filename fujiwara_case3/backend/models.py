"""ORM モデル定義（進銷存）. """
from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from .database import Base


def _now() -> datetime:
    return datetime.now()


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True)
    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(120), nullable=False)
    industry = Column(String(60), default="")
    contact = Column(String(120), default="")
    credit_limit = Column(Integer, default=0)
    created_at = Column(DateTime, default=_now)


class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True)
    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(120), nullable=False)
    country = Column(String(40), default="")
    lead_time_days = Column(Integer, default=45)
    payment_terms = Column(String(60), default="")
    created_at = Column(DateTime, default=_now)


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    code = Column(String(40), unique=True, nullable=False)
    name = Column(String(160), nullable=False)
    category = Column(String(60), default="")
    unit = Column(String(10), default="個")
    unit_price = Column(Integer, default=0)   # 販売単価
    unit_cost = Column(Integer, default=0)    # 仕入単価
    safety_stock = Column(Integer, default=0)
    lot_size = Column(Integer, default=1)
    moq = Column(Integer, default=1)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"))
    created_at = Column(DateTime, default=_now)

    supplier = relationship("Supplier", lazy="joined")


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id"), unique=True, nullable=False)
    warehouse = Column(String(40), default="東京DC")
    quantity = Column(Integer, default=0)
    reserved = Column(Integer, default=0)
    updated_at = Column(DateTime, default=_now, onupdate=_now)

    product = relationship("Product", lazy="joined")


class SalesPlan(Base):
    __tablename__ = "sales_plans"
    __table_args__ = (
        UniqueConstraint("month", "customer_id", "product_id", name="uq_plan_month_customer_product"),
    )

    id = Column(Integer, primary_key=True)
    month = Column(String(7), nullable=False, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    plan_qty = Column(Integer, default=0)
    previous_qty = Column(Integer, default=0)
    updated_by = Column(String(10), default="manual")  # manual / agent
    note = Column(Text, default="")
    updated_at = Column(DateTime, default=_now, onupdate=_now)

    customer = relationship("Customer", lazy="joined")
    product = relationship("Product", lazy="joined")


class ForecastNotice(Base):
    """顧客からの内示（需要予測の通知）. revision が大きいほど新しい."""

    __tablename__ = "forecast_notices"
    __table_args__ = (
        UniqueConstraint(
            "customer_id", "product_id", "target_month", "revision",
            name="uq_forecast_customer_product_month_revision",
        ),
    )

    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    target_month = Column(String(7), nullable=False, index=True)
    quantity = Column(Integer, default=0)
    revision = Column(Integer, default=1)
    received_date = Column(Date, default=date.today)
    note = Column(Text, default="")  # 変更理由（この版を登録した理由）

    customer = relationship("Customer", lazy="joined")
    product = relationship("Product", lazy="joined")


class SalesOrder(Base):
    __tablename__ = "sales_orders"

    id = Column(Integer, primary_key=True)
    order_no = Column(String(30), unique=True, nullable=False)
    order_date = Column(Date, nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, default=0)
    unit_price = Column(Integer, default=0)
    amount = Column(Integer, default=0)
    delivery_date = Column(Date, nullable=False, index=True)
    status = Column(String(20), default="受注")  # 受注/出荷待ち/出荷済/完了/キャンセル
    created_at = Column(DateTime, default=_now)

    customer = relationship("Customer", lazy="joined")
    product = relationship("Product", lazy="joined")


class PurchaseRequest(Base):
    __tablename__ = "purchase_requests"

    id = Column(Integer, primary_key=True)
    request_no = Column(String(30), unique=True, nullable=False)
    request_date = Column(Date, nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"))
    quantity = Column(Integer, default=0)
    unit_price = Column(Integer, default=0)
    amount = Column(Integer, default=0)
    required_date = Column(Date, nullable=False, index=True)
    status = Column(String(20), default="申請中")  # 申請中/承認待ち/承認済/却下/発注済
    approval_required = Column(Boolean, default=False)
    reason = Column(Text, default="")
    source = Column(String(10), default="manual")  # manual / agent
    approver_note = Column(Text, default="")
    decided_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=_now)

    product = relationship("Product", lazy="joined")
    supplier = relationship("Supplier", lazy="joined")


class AppSetting(Base):
    __tablename__ = "app_settings"

    key = Column(String(60), primary_key=True)
    value = Column(String(200), default="")
