"""需給・不足数量・KPI の計算ロジック.

API とエージェントツールの両方から利用する唯一の計算実装。
"""
from __future__ import annotations

import math
from calendar import monthrange
from collections import defaultdict
from datetime import date
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from ..models import (
    Customer,
    Inventory,
    Product,
    PurchaseRequest,
    SalesOrder,
    SalesPlan,
    ForecastNotice,
    Supplier,
)

OPEN_ORDER_STATUSES = ("受注", "出荷待ち")
INCOMING_STATUSES = ("承認済", "発注済")
CANCELLED_STATUS = "キャンセル"
PENDING_STATUS = "承認待ち"


def parse_month(month: str) -> tuple[date, date]:
    year, mon = (int(part) for part in month.split("-"))
    return date(year, mon, 1), date(year, mon, monthrange(year, mon)[1])


def month_label(month: str) -> str:
    year, mon = month.split("-")
    return f"{year}年{int(mon)}月"


def current_month() -> str:
    return date.today().strftime("%Y-%m")


def shift_month(month: str, delta: int) -> str:
    year, mon = (int(part) for part in month.split("-"))
    total = year * 12 + (mon - 1) + delta
    return f"{total // 12:04d}-{total % 12 + 1:02d}"


def available_months(db: Session) -> list[str]:
    months = {m for (m,) in db.query(SalesPlan.month).distinct().all() if m}
    for (delivery,) in db.query(SalesOrder.delivery_date).distinct().all():
        if delivery:
            months.add(delivery.strftime("%Y-%m"))
    months.add(current_month())
    return sorted(months)


def default_month(db: Session) -> str:
    cur = current_month()
    months = available_months(db)
    if cur in months:
        return cur
    return months[-1] if months else cur


# ---------------------------------------------------------------------------
# 内示
# ---------------------------------------------------------------------------
def _forecast_rows(db: Session, month: str) -> list[ForecastNotice]:
    return (
        db.query(ForecastNotice)
        .filter(ForecastNotice.target_month == month)
        .order_by(ForecastNotice.revision.asc())
        .all()
    )


def latest_forecasts(db: Session, month: str) -> dict[tuple[int, int], ForecastNotice]:
    latest: dict[tuple[int, int], ForecastNotice] = {}
    for row in _forecast_rows(db, month):
        key = (row.customer_id, row.product_id)
        current = latest.get(key)
        if current is None or row.revision > current.revision:
            latest[key] = row
    return latest


def previous_forecasts(db: Session, month: str) -> dict[tuple[int, int], ForecastNotice]:
    latest = latest_forecasts(db, month)
    previous: dict[tuple[int, int], ForecastNotice] = {}
    for row in _forecast_rows(db, month):
        key = (row.customer_id, row.product_id)
        newest = latest.get(key)
        if newest is None:
            continue
        if row.revision < newest.revision:
            prev = previous.get(key)
            if prev is None or row.revision > prev.revision:
                previous[key] = row
    return previous


def forecast_versions(db: Session, month: str, customer_id: int, product_id: int) -> list[dict]:
    """1 つの顧客×商品×対象月の内示バージョン履歴を古い順で返す."""
    rows = (
        db.query(ForecastNotice)
        .filter(
            ForecastNotice.target_month == month,
            ForecastNotice.customer_id == customer_id,
            ForecastNotice.product_id == product_id,
        )
        .order_by(ForecastNotice.revision.asc())
        .all()
    )
    versions: list[dict] = []
    previous = None
    for index, row in enumerate(rows):
        delta = row.quantity - previous.quantity if previous else None
        if delta is None:
            change = None
        elif delta > 0:
            change = "増"
        elif delta < 0:
            change = "減"
        else:
            change = "同"
        versions.append(
            {
                "revision": row.revision,
                "quantity": row.quantity,
                "previous_qty": previous.quantity if previous else None,
                "delta": delta,
                "change": change,
                "received_date": row.received_date.isoformat() if row.received_date else None,
                "note": row.note or "",
                "is_latest": index == len(rows) - 1,
            }
        )
        previous = row
    return versions


# ---------------------------------------------------------------------------
# 受注・入荷
# ---------------------------------------------------------------------------
def order_totals(db: Session, month: str) -> dict[tuple[int, int], dict[str, int]]:
    start, end = parse_month(month)
    rows = (
        db.query(SalesOrder)
        .filter(SalesOrder.delivery_date >= start, SalesOrder.delivery_date <= end)
        .all()
    )
    totals: dict[tuple[int, int], dict[str, int]] = defaultdict(lambda: {"open": 0, "ordered": 0})
    for row in rows:
        if row.status == CANCELLED_STATUS:
            continue
        key = (row.customer_id, row.product_id)
        totals[key]["ordered"] += row.quantity
        if row.status in OPEN_ORDER_STATUSES:
            totals[key]["open"] += row.quantity
    return totals


def incoming_totals(db: Session, month: str) -> dict[int, int]:
    _, end = parse_month(month)
    rows = (
        db.query(PurchaseRequest)
        .filter(
            PurchaseRequest.status.in_(INCOMING_STATUSES),
            PurchaseRequest.required_date <= end,
        )
        .all()
    )
    totals: dict[int, int] = defaultdict(int)
    for row in rows:
        totals[row.product_id] += row.quantity
    return totals


def recommended_qty(shortage: int, lot_size: int, moq: int) -> int:
    if shortage <= 0:
        return 0
    lot = lot_size or 1
    qty = math.ceil(shortage / lot) * lot
    return max(qty, moq or 0)


def stock_status(shortage: int, available: int, safety: int) -> str:
    if shortage > 0:
        return "不足"
    if available < safety:
        return "注意"
    return "適正"


# ---------------------------------------------------------------------------
# 商品別の需給指標
# ---------------------------------------------------------------------------
def compute_metrics(db: Session, month: str, use_forecast: bool = False) -> dict[int, dict]:
    products: list[Product] = db.query(Product).options(joinedload(Product.supplier)).all()
    inventory_rows = {row.product_id: row for row in db.query(Inventory).all()}
    plans = db.query(SalesPlan).filter(SalesPlan.month == month).all()

    plan_qty: dict[int, int] = defaultdict(int)
    for plan in plans:
        plan_qty[plan.product_id] += plan.plan_qty

    if use_forecast:
        forecast_map = latest_forecasts(db, month)
        plan_by_key: dict[tuple[int, int], int] = defaultdict(int)
        for plan in plans:
            plan_by_key[(plan.customer_id, plan.product_id)] += plan.plan_qty
        for (customer_id, product_id), notice in forecast_map.items():
            plan_qty[product_id] += notice.quantity - plan_by_key.get((customer_id, product_id), 0)

    orders = order_totals(db, month)
    open_by_product: dict[int, int] = defaultdict(int)
    ordered_by_product: dict[int, int] = defaultdict(int)
    for (_customer_id, product_id), values in orders.items():
        open_by_product[product_id] += values["open"]
        ordered_by_product[product_id] += values["ordered"]

    incoming = incoming_totals(db, month)

    metrics: dict[int, dict] = {}
    for product in products:
        inv = inventory_rows.get(product.id)
        quantity = inv.quantity if inv else 0
        reserved = inv.reserved if inv else 0
        available = max(0, quantity - reserved)

        planned = max(0, plan_qty.get(product.id, 0))
        open_order = open_by_product.get(product.id, 0)
        ordered = ordered_by_product.get(product.id, 0)
        forecast_remain = max(0, planned - ordered)

        demand = open_order + forecast_remain + product.safety_stock
        supply = available + incoming.get(product.id, 0)
        shortage = max(0, demand - supply)
        suggested = recommended_qty(shortage, product.lot_size, product.moq)
        amount = suggested * (product.unit_cost or 0)
        supplier = product.supplier

        metrics[product.id] = {
            "product_id": product.id,
            "product_code": product.code,
            "product_name": product.name,
            "category": product.category,
            "unit": product.unit,
            "unit_price": product.unit_price,
            "unit_cost": product.unit_cost,
            "safety_stock": product.safety_stock,
            "lot_size": product.lot_size,
            "moq": product.moq,
            "supplier_id": supplier.id if supplier else None,
            "supplier_name": supplier.name if supplier else "",
            "lead_time_days": supplier.lead_time_days if supplier else 0,
            "plan_qty": planned,
            "open_order_qty": open_order,
            "ordered_qty": ordered,
            "forecast_remain": forecast_remain,
            "inventory_qty": quantity,
            "reserved_qty": reserved,
            "available_qty": available,
            "incoming_qty": incoming.get(product.id, 0),
            "demand_qty": demand,
            "supply_qty": supply,
            "shortage_qty": shortage,
            "suggested_qty": suggested,
            "amount": amount,
            "approval_required": amount >= _threshold(db),
            "stock_status": stock_status(shortage, available, product.safety_stock),
            "use_forecast": use_forecast,
        }
    return metrics


def _threshold(db: Session) -> int:
    from ..models import AppSetting

    setting = db.get(AppSetting, "approval_threshold")
    try:
        return int(setting.value) if setting else 3_000_000
    except (TypeError, ValueError):
        return 3_000_000


def shortage_rows(db: Session, month: str, use_forecast: bool = False) -> list[dict]:
    metrics = compute_metrics(db, month, use_forecast=use_forecast)
    rows = [row for row in metrics.values() if row["shortage_qty"] > 0]
    rows.sort(key=lambda row: (row["amount"], row["shortage_qty"]), reverse=True)
    return rows


def customer_breakdown(db: Session, month: str, product_id: int, use_forecast: bool = False) -> list[dict]:
    records = (
        db.query(SalesPlan)
        .filter(SalesPlan.month == month, SalesPlan.product_id == product_id)
        .all()
    )
    orders = order_totals(db, month)
    latest = latest_forecasts(db, month)
    breakdown: list[dict] = []
    seen: set[int] = set()
    for plan in records:
        seen.add(plan.customer_id)
        notice = latest.get((plan.customer_id, product_id))
        plan_qty = notice.quantity if (use_forecast and notice) else plan.plan_qty
        values = orders.get((plan.customer_id, product_id), {"open": 0, "ordered": 0})
        breakdown.append(
            {
                "plan_id": plan.id,
                "customer_id": plan.customer_id,
                "customer_name": plan.customer.name,
                "plan_qty": plan_qty,
                "forecast_qty": notice.quantity if notice else None,
                "open_order_qty": values["open"],
                "ordered_qty": values["ordered"],
                "updated_by": plan.updated_by,
            }
        )
    # 計画に無いが受注だけある顧客も内訳に含める
    for (customer_id, pid), values in orders.items():
        if pid != product_id or customer_id in seen:
            continue
        if values["ordered"] == 0:
            continue
        customer = db.get(Customer, customer_id)
        breakdown.append(
            {
                "plan_id": None,
                "customer_id": customer_id,
                "customer_name": customer.name if customer else f"顧客{customer_id}",
                "plan_qty": 0,
                "forecast_qty": None,
                "open_order_qty": values["open"],
                "ordered_qty": values["ordered"],
                "updated_by": "manual",
            }
        )
    breakdown.sort(key=lambda row: row["open_order_qty"], reverse=True)
    return breakdown


# ---------------------------------------------------------------------------
# 販売計画
# ---------------------------------------------------------------------------
def plan_rows(db: Session, month: str, customer_id: Optional[int] = None, product_id: Optional[int] = None) -> list[dict]:
    query = (
        db.query(SalesPlan)
        .options(joinedload(SalesPlan.customer), joinedload(SalesPlan.product))
        .filter(SalesPlan.month == month)
    )
    if customer_id:
        query = query.filter(SalesPlan.customer_id == customer_id)
    if product_id:
        query = query.filter(SalesPlan.product_id == product_id)
    plans = query.order_by(SalesPlan.id.asc()).all()

    current = compute_metrics(db, month, use_forecast=False)
    projected = compute_metrics(db, month, use_forecast=True)
    orders = order_totals(db, month)
    latest = latest_forecasts(db, month)
    previous = previous_forecasts(db, month)
    version_counts = {
        (customer_id, product_id): count
        for customer_id, product_id, count in db.query(
            ForecastNotice.customer_id, ForecastNotice.product_id, func.count(ForecastNotice.id)
        )
        .filter(ForecastNotice.target_month == month)
        .group_by(ForecastNotice.customer_id, ForecastNotice.product_id)
        .all()
    }

    rows: list[dict] = []
    for plan in plans:
        key = (plan.customer_id, plan.product_id)
        values = orders.get(key, {"open": 0, "ordered": 0})
        notice = latest.get(key)
        prev_notice = previous.get(key)
        metric = current.get(plan.product_id, {})
        after = projected.get(plan.product_id, {})
        # 計画数量と内示は同一項目として扱う（内示が無い場合は計画数量を表示）
        forecast_qty = notice.quantity if notice else plan.plan_qty
        prev_qty = prev_notice.quantity if prev_notice else None
        forecast_delta = forecast_qty - prev_qty if prev_qty is not None else None
        if forecast_delta is None:
            forecast_change = None
        elif forecast_delta > 0:
            forecast_change = "増"
        elif forecast_delta < 0:
            forecast_change = "減"
        else:
            forecast_change = "同"
        rows.append(
            {
                "id": plan.id,
                "month": plan.month,
                "customer_id": plan.customer_id,
                "customer_name": plan.customer.name,
                "product_id": plan.product_id,
                "product_code": plan.product.code,
                "product_name": plan.product.name,
                "unit_price": plan.product.unit_price,
                "plan_qty": plan.plan_qty,
                "plan_amount": plan.plan_qty * plan.product.unit_price,
                "previous_qty": plan.previous_qty,
                "open_order_qty": values["open"],
                "ordered_qty": values["ordered"],
                "forecast_qty": forecast_qty,
                "forecast_amount": forecast_qty * plan.product.unit_price,
                "forecast_revision": notice.revision if notice else None,
                "forecast_version_count": version_counts.get(key, 0),
                "forecast_previous_qty": prev_qty,
                "forecast_delta": forecast_delta,
                "forecast_change": forecast_change,
                "forecast_synced": plan.plan_qty == forecast_qty,
                "forecast_gap": (notice.quantity - plan.plan_qty) if notice else None,
                "product_shortage_qty": metric.get("shortage_qty", 0),
                "projected_shortage_qty": after.get("shortage_qty", 0),
                "supplier_name": metric.get("supplier_name", ""),
                "updated_by": plan.updated_by,
                "note": plan.note,
                "updated_at": plan.updated_at.isoformat(timespec="seconds") if plan.updated_at else None,
            }
        )
    return rows


def forecast_change_rows(db: Session, month: str) -> list[dict]:
    """最新バージョンで内示が増えた／減った明細を返す（増減の両方を扱う）."""
    latest = latest_forecasts(db, month)
    previous = previous_forecasts(db, month)
    plans = {
        (plan.customer_id, plan.product_id): plan
        for plan in db.query(SalesPlan).filter(SalesPlan.month == month).all()
    }
    current = compute_metrics(db, month, use_forecast=False)

    rows: list[dict] = []
    for key, notice in latest.items():
        prev = previous.get(key)
        if prev is None:
            continue
        delta = notice.quantity - prev.quantity
        if delta == 0:
            change = "同"
        elif delta > 0:
            change = "増"
        else:
            change = "減"
        plan = plans.get(key)
        metric = current.get(notice.product_id, {})
        rows.append(
            {
                "month": month,
                "customer_id": notice.customer_id,
                "customer_name": notice.customer.name,
                "product_id": notice.product_id,
                "product_code": notice.product.code,
                "product_name": notice.product.name,
                "previous_qty": prev.quantity,
                "latest_qty": notice.quantity,
                "delta": delta,
                "change": change,
                "revision": notice.revision,
                "previous_revision": prev.revision,
                "received_date": notice.received_date.isoformat() if notice.received_date else None,
                "plan_id": plan.id if plan else None,
                "plan_qty": plan.plan_qty if plan else 0,
                "plan_synced": bool(plan and plan.plan_qty == notice.quantity),
                "current_shortage_qty": metric.get("shortage_qty", 0),
                "unit_price": notice.product.unit_price,
                "supplier_name": metric.get("supplier_name", ""),
            }
        )
    rows.sort(key=lambda row: abs(row["delta"]) * row["unit_price"], reverse=True)
    return rows


def forecast_increase_rows(db: Session, month: str) -> list[dict]:
    """未対応（計画が追従していない）内示増のみを返す."""
    rows: list[dict] = []
    for row in forecast_change_rows(db, month):
        if row["change"] != "増":
            continue
        # 計画がすでに最新内示以上まで更新済みの場合は「未対応の内示増」として扱わない
        if row["plan_id"] is not None and row["plan_qty"] >= row["latest_qty"]:
            continue
        rows.append(row)
    return rows


# ---------------------------------------------------------------------------
# 在庫・購買
# ---------------------------------------------------------------------------
def inventory_rows(db: Session, month: Optional[str] = None, keyword: str = "") -> list[dict]:
    metrics = compute_metrics(db, month or default_month(db))
    rows = list(metrics.values())
    if keyword:
        lowered = keyword.lower()
        rows = [
            row
            for row in rows
            if lowered in row["product_code"].lower()
            or lowered in row["product_name"].lower()
            or lowered in row["category"].lower()
        ]
    rows.sort(key=lambda row: row["available_qty"] - row["safety_stock"])
    return rows


def purchase_rows(db: Session, status: Optional[str] = None, month: Optional[str] = None) -> list[dict]:
    query = db.query(PurchaseRequest).options(
        joinedload(PurchaseRequest.product), joinedload(PurchaseRequest.supplier)
    )
    if status and status != "all":
        query = query.filter(PurchaseRequest.status == status)
    if month:
        start, end = parse_month(month)
        query = query.filter(PurchaseRequest.required_date >= start, PurchaseRequest.required_date <= end)
    rows = query.order_by(PurchaseRequest.request_date.desc(), PurchaseRequest.id.desc()).all()
    return [_purchase_dict(row) for row in rows]


def _purchase_dict(row: PurchaseRequest) -> dict:
    return {
        "id": row.id,
        "request_no": row.request_no,
        "request_date": row.request_date.isoformat() if row.request_date else None,
        "product_id": row.product_id,
        "product_code": row.product.code if row.product else "",
        "product_name": row.product.name if row.product else "",
        "unit": row.product.unit if row.product else "",
        "supplier_id": row.supplier_id,
        "supplier_name": row.supplier.name if row.supplier else "",
        "quantity": row.quantity,
        "unit_price": row.unit_price,
        "amount": row.amount,
        "required_date": row.required_date.isoformat() if row.required_date else None,
        "status": row.status,
        "approval_required": bool(row.approval_required),
        "reason": row.reason or "",
        "source": row.source,
        "approver_note": row.approver_note or "",
        "decided_at": row.decided_at.isoformat(timespec="seconds") if row.decided_at else None,
        "created_at": row.created_at.isoformat(timespec="seconds") if row.created_at else None,
    }


def pending_purchase_rows(db: Session) -> list[dict]:
    rows = (
        db.query(PurchaseRequest)
        .options(joinedload(PurchaseRequest.product), joinedload(PurchaseRequest.supplier))
        .filter(PurchaseRequest.status == PENDING_STATUS)
        .order_by(PurchaseRequest.amount.desc())
        .all()
    )
    return [_purchase_dict(row) for row in rows]


purchase_dict = _purchase_dict


# ---------------------------------------------------------------------------
# ダッシュボード
# ---------------------------------------------------------------------------
def dashboard_summary(db: Session, month: str) -> dict:
    current = compute_metrics(db, month, use_forecast=False)
    projected = compute_metrics(db, month, use_forecast=True)

    plan_qty = sum(row["plan_qty"] for row in current.values())
    plan_amount = sum(row["plan_qty"] * row["unit_price"] for row in current.values())
    open_order_qty = sum(row["open_order_qty"] for row in current.values())
    open_order_amount = sum(row["open_order_qty"] * row["unit_price"] for row in current.values())
    inventory_value = sum(row["available_qty"] * row["unit_cost"] for row in current.values())

    current_short = [row for row in current.values() if row["shortage_qty"] > 0]
    projected_short = [row for row in projected.values() if row["shortage_qty"] > 0]
    pending = pending_purchase_rows(db)
    increases = forecast_increase_rows(db, month)

    row_shortages = []
    for metric in sorted(projected_short, key=lambda item: item["amount"], reverse=True)[:6]:
        before = current.get(metric["product_id"], {})
        row_shortages.append(
            {
                **metric,
                "current_shortage_qty": before.get("shortage_qty", 0),
                "current_suggested_qty": before.get("suggested_qty", 0),
                "current_amount": before.get("amount", 0),
            }
        )

    return {
        "month": month,
        "month_label": month_label(month),
        "threshold": _threshold(db),
        "kpis": {
            "plan_qty": plan_qty,
            "plan_amount": plan_amount,
            "open_order_qty": open_order_qty,
            "open_order_amount": open_order_amount,
            "inventory_value": inventory_value,
            "shortage_products": len(current_short),
            "shortage_amount": sum(row["amount"] for row in current_short),
            "projected_shortage_products": len(projected_short),
            "projected_shortage_amount": sum(row["amount"] for row in projected_short),
            "pending_requests": len(pending),
            "pending_amount": sum(row["amount"] for row in pending),
            "forecast_increases": len(increases),
        },
        "shortages": row_shortages,
        "increases": increases[:5],
        "pending": pending[:5],
    }
