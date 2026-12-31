"""更新系の共通処理（API とエージェントツールで共用）. """
from __future__ import annotations

import threading
from datetime import date, datetime
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from ..config import APPROVAL_THRESHOLD
from ..models import AppSetting, ForecastNotice, Product, PurchaseRequest, SalesOrder, SalesPlan

ORDER_STATUSES = ["受注", "出荷待ち", "出荷済", "完了", "キャンセル"]
PURCHASE_STATUSES = ["申請中", "承認待ち", "承認済", "却下", "発注済"]

# エージェントがツールを並列実行しても採番が衝突しないよう、採番〜登録を直列化する
_create_lock = threading.Lock()


class DomainError(ValueError):
    """業務ルール違反（HTTP 400 として扱う）."""


def approval_threshold(db: Session) -> int:
    setting = db.get(AppSetting, "approval_threshold")
    try:
        return int(setting.value) if setting else APPROVAL_THRESHOLD
    except (TypeError, ValueError):
        return APPROVAL_THRESHOLD


def _next_number(db: Session, column, prefix: str) -> str:
    values = [row[0] for row in db.query(column).filter(column.like(f"{prefix}%")).all()]
    seq = 0
    for value in values:
        suffix = str(value)[len(prefix):]
        if suffix.isdigit():
            seq = max(seq, int(suffix))
    return f"{prefix}{seq + 1:04d}"


def next_order_no(db: Session, when: date) -> str:
    return _next_number(db, SalesOrder.order_no, f"SO-{when.year}-")


def next_request_no(db: Session, when: date) -> str:
    return _next_number(db, PurchaseRequest.request_no, f"PR-{when.year}-")


def _latest_forecast(db: Session, customer_id: int, product_id: int, target_month: str) -> Optional[ForecastNotice]:
    return (
        db.query(ForecastNotice)
        .filter(
            ForecastNotice.customer_id == customer_id,
            ForecastNotice.product_id == product_id,
            ForecastNotice.target_month == target_month,
        )
        .order_by(ForecastNotice.revision.desc())
        .first()
    )


def set_forecast_quantity(
    db: Session,
    plan: SalesPlan,
    quantity: int,
    *,
    note: str = "",
    updated_by: str = "manual",
    received_date: Optional[date] = None,
) -> tuple[SalesPlan, ForecastNotice, bool]:
    """内示数量を新しいバージョンとして登録し、販売計画（＝内示）を同期する.

    内示は月内で何回でも変更できる。直前バージョンと同じ数量の場合は
    バージョンを増やさず計画のみを同期する（重複バージョンを作らない）。
    """
    if quantity <= 0:
        raise DomainError("内示数量は 1 以上で指定してください。")

    with _create_lock:
        latest = _latest_forecast(db, plan.customer_id, plan.product_id, plan.month)
        created = latest is None or latest.quantity != quantity
        if created:
            notice = ForecastNotice(
                customer_id=plan.customer_id,
                product_id=plan.product_id,
                target_month=plan.month,
                quantity=quantity,
                revision=(latest.revision if latest else 0) + 1,
                received_date=received_date or date.today(),
                note=note or "",
            )
            db.add(notice)
        else:
            notice = latest

        plan.previous_qty = plan.plan_qty
        plan.plan_qty = quantity
        plan.updated_by = updated_by
        plan.note = note or ""
        plan.updated_at = datetime.now()
        db.commit()
        db.refresh(plan)
        db.refresh(notice)
    return plan, notice, created


def update_sales_plan(db: Session, plan: SalesPlan, new_qty: int, note: str = "", updated_by: str = "manual") -> SalesPlan:
    """販売計画の数量更新（＝内示の変更）。新しい内示バージョンとして履歴に残す."""
    updated, _notice, _created = set_forecast_quantity(
        db, plan, new_qty, note=note, updated_by=updated_by
    )
    return updated


def register_forecast_notice(
    db: Session,
    *,
    customer_id: int,
    product_id: int,
    target_month: str,
    quantity: int,
    received_date: Optional[date] = None,
    updated_by: str = "manual",
    note: str = "",
) -> ForecastNotice:
    """顧客の新しい内示を次のリビジョンとして登録し、販売計画（＝内示）を同期する."""
    if quantity <= 0:
        raise DomainError("内示数量は 1 以上で指定してください。")
    try:
        year, month = (int(part) for part in target_month.split("-"))
        date(year, month, 1)
    except (AttributeError, TypeError, ValueError):
        raise DomainError("対象月は 'YYYY-MM' 形式で指定してください。")

    with _create_lock:
        latest_revision = (
            db.query(func.max(ForecastNotice.revision))
            .filter(
                ForecastNotice.customer_id == customer_id,
                ForecastNotice.product_id == product_id,
                ForecastNotice.target_month == target_month,
            )
            .scalar()
        ) or 0
        notice = ForecastNotice(
            customer_id=customer_id,
            product_id=product_id,
            target_month=target_month,
            quantity=quantity,
            revision=latest_revision + 1,
            received_date=received_date or date.today(),
            note=note or "",
        )
        db.add(notice)

        # 内示と販売計画は同一の数量として扱う（計画は最新内示に追従する）
        plan = (
            db.query(SalesPlan)
            .filter(
                SalesPlan.month == target_month,
                SalesPlan.customer_id == customer_id,
                SalesPlan.product_id == product_id,
            )
            .one_or_none()
        )
        if plan is not None:
            plan.previous_qty = plan.plan_qty
            plan.plan_qty = quantity
            plan.updated_by = updated_by
            plan.updated_at = datetime.now()

        db.commit()
        db.refresh(notice)
    return notice


def create_sales_order(
    db: Session,
    *,
    customer_id: int,
    product_id: int,
    quantity: int,
    order_date: date,
    delivery_date: date,
    status: str = "受注",
    unit_price: Optional[int] = None,
) -> SalesOrder:
    if status not in ORDER_STATUSES:
        raise DomainError(f"受注ステータスが不正です: {status}")
    if quantity <= 0:
        raise DomainError("数量は 1 以上で指定してください。")
    if delivery_date < order_date:
        raise DomainError("納期は受注日以降の日付を指定してください。")
    product = db.get(Product, product_id)
    if product is None:
        raise DomainError("指定された商品が存在しません。")

    price = product.unit_price if unit_price is None else unit_price
    with _create_lock:
        order = SalesOrder(
            order_no=next_order_no(db, order_date),
            order_date=order_date,
            customer_id=customer_id,
            product_id=product_id,
            quantity=quantity,
            unit_price=price,
            amount=price * quantity,
            delivery_date=delivery_date,
            status=status,
        )
        db.add(order)
        db.commit()
        db.refresh(order)
    return order


def update_sales_order(
    db: Session,
    order: SalesOrder,
    *,
    status: Optional[str] = None,
    quantity: Optional[int] = None,
    delivery_date: Optional[date] = None,
) -> SalesOrder:
    if status is not None:
        if status not in ORDER_STATUSES:
            raise DomainError(f"受注ステータスが不正です: {status}")
        order.status = status
    if quantity is not None:
        if quantity <= 0:
            raise DomainError("数量は 1 以上で指定してください。")
        order.quantity = quantity
        order.amount = order.unit_price * quantity
    if delivery_date is not None:
        order.delivery_date = delivery_date
    db.commit()
    db.refresh(order)
    return order


def create_purchase_request(
    db: Session,
    *,
    product_id: int,
    quantity: int,
    required_date: date,
    reason: str = "",
    source: str = "manual",
    supplier_id: Optional[int] = None,
) -> PurchaseRequest:
    if quantity <= 0:
        raise DomainError("発注数量は 1 以上で指定してください。")
    product = db.get(Product, product_id)
    if product is None:
        raise DomainError("指定された商品が存在しません。")

    unit_price = product.unit_cost or 0
    amount = unit_price * quantity
    threshold = approval_threshold(db)
    approval_required = amount >= threshold
    status = "承認待ち" if approval_required else "承認済"
    note = "" if approval_required else "自動承認（閾値未満）"

    today = date.today()
    with _create_lock:
        request = PurchaseRequest(
            request_no=next_request_no(db, today),
            request_date=today,
            product_id=product_id,
            supplier_id=supplier_id or product.supplier_id,
            quantity=quantity,
            unit_price=unit_price,
            amount=amount,
            required_date=required_date,
            status=status,
            approval_required=approval_required,
            reason=reason or "",
            source=source,
            approver_note=note,
            decided_at=None if approval_required else datetime.now(),
        )
        db.add(request)
        db.commit()
        db.refresh(request)
    return request


def set_purchase_status(db: Session, request: PurchaseRequest, status: str, note: str = "") -> PurchaseRequest:
    if status not in PURCHASE_STATUSES:
        raise DomainError(f"購買申請ステータスが不正です: {status}")
    request.status = status
    if note:
        request.approver_note = note
    if status in ("承認済", "却下", "発注済"):
        request.decided_at = datetime.now()
    db.commit()
    db.refresh(request)
    return request
