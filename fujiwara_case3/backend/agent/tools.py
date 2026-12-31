"""販売エージェントが利用する業務ツール."""
from __future__ import annotations

import json
import re
from datetime import date
from typing import Optional

from langchain_core.tools import tool
from sqlalchemy.orm import joinedload

from ..database import SessionLocal
from ..models import Customer, ForecastNotice, Product, SalesOrder, SalesPlan
from ..services import analytics, writes
from .memory import CATEGORIES, add_long_term, current_session_id, long_term_count, search_long_term

MONTH_PATTERN = re.compile(r"^\d{4}-\d{2}$")


def _dump(data) -> str:
    return json.dumps(data, ensure_ascii=False, default=str)


def _resolve_month(db, month: Optional[str]) -> str:
    if month and MONTH_PATTERN.match(month):
        return month
    return analytics.default_month(db)


def _error(message: str) -> str:
    return _dump({"error": message})


def _find_customer(db, keyword: str):
    """顧客コードまたは顧客名（部分一致）から1件に特定する."""
    value = (keyword or "").strip()
    if not value:
        return None, "顧客名または顧客コードを指定してください。"

    exact = db.query(Customer).filter((Customer.code == value) | (Customer.name == value)).all()
    if len(exact) == 1:
        return exact[0], None

    matches = (
        db.query(Customer)
        .filter((Customer.name.like(f"%{value}%")) | (Customer.code.like(f"%{value}%")))
        .limit(6)
        .all()
    )
    if not matches:
        return None, f"顧客「{value}」が見つかりません。"
    if len(matches) > 1:
        candidates = "、".join(f"{row.code} {row.name}" for row in matches)
        return None, f"顧客候補が複数あります（{candidates}）。顧客コードで指定してください。"
    return matches[0], None


@tool
def get_dashboard_summary(month: Optional[str] = None) -> str:
    """全社の販売・在庫サマリを取得する。販売計画金額、受注残、在庫評価額、不足商品数、
    承認待ち購買申請、内示増の件数を返す。全体像の把握や状況確認に使う。
    month は 'YYYY-MM'（省略時は当月）。"""
    with SessionLocal() as db:
        target = _resolve_month(db, month)
        summary = analytics.dashboard_summary(db, target)
        return _dump(
            {
                "month": target,
                "month_label": analytics.month_label(target),
                "kpis": summary["kpis"],
                "top_shortages": [
                    {
                        "product_code": row["product_code"],
                        "product_name": row["product_name"],
                        "shortage_qty": row["shortage_qty"],
                        "suggested_qty": row["suggested_qty"],
                        "amount": row["amount"],
                        "approval_required": row["approval_required"],
                    }
                    for row in summary["shortages"][:5]
                ],
                "pending_requests": [
                    {
                        "request_no": row["request_no"],
                        "product_name": row["product_name"],
                        "quantity": row["quantity"],
                        "amount": row["amount"],
                        "required_date": row["required_date"],
                    }
                    for row in summary["pending"]
                ],
            }
        )


@tool
def get_forecast_increases(month: Optional[str] = None) -> str:
    """内示（顧客の暫定需要予測）が前回改訂より増加した明細を取得する。
    顧客名・商品・前回数量・今回数量・増加数・plan_id（販売計画の更新に必要）を返す。
    month は 'YYYY-MM'（省略時は当月）。"""
    with SessionLocal() as db:
        target = _resolve_month(db, month)
        rows = analytics.forecast_increase_rows(db, target)
        return _dump(
            {
                "month": target,
                "month_label": analytics.month_label(target),
                "count": len(rows),
                "increases": rows[:20],
                "note": "内示増が無い場合は count=0。計画が既に最新内示へ更新済みの可能性がある。",
            }
        )


@tool
def analyze_shortage(product_code: Optional[str] = None, month: Optional[str] = None) -> str:
    """商品ごとの不足数量を試算する。現行計画ベースと内示反映後の両方を返す。
    内訳（受注残・内示残・安全在庫・有効在庫・入荷予定）、推奨発注数量、発注金額、決裁要否、
    顧客別の内訳、更新対象の plan_id を含む。product_code 省略時は不足が出る全商品を対象とする。
    month は 'YYYY-MM'（省略時は当月）。"""
    with SessionLocal() as db:
        target = _resolve_month(db, month)
        current = analytics.compute_metrics(db, target, use_forecast=False)
        projected = analytics.compute_metrics(db, target, use_forecast=True)

        items = []
        for product_id, after in projected.items():
            if product_code and after["product_code"] != product_code:
                continue
            before = current.get(product_id, after)
            if not product_code and after["shortage_qty"] <= 0:
                continue
            items.append(
                {
                    "product_code": after["product_code"],
                    "product_name": after["product_name"],
                    "unit": after["unit"],
                    "supplier_name": after["supplier_name"],
                    "lead_time_days": after["lead_time_days"],
                    "lot_size": after["lot_size"],
                    "current": {
                        "plan_qty": before["plan_qty"],
                        "demand_qty": before["demand_qty"],
                        "supply_qty": before["supply_qty"],
                        "shortage_qty": before["shortage_qty"],
                        "suggested_qty": before["suggested_qty"],
                        "amount": before["amount"],
                    },
                    "after_forecast": {
                        "plan_qty": after["plan_qty"],
                        "demand_qty": after["demand_qty"],
                        "supply_qty": after["supply_qty"],
                        "shortage_qty": after["shortage_qty"],
                        "suggested_qty": after["suggested_qty"],
                        "amount": after["amount"],
                        "approval_required": after["approval_required"],
                    },
                    "basis": {
                        "open_order_qty": after["open_order_qty"],
                        "ordered_qty": after["ordered_qty"],
                        "forecast_remain": after["forecast_remain"],
                        "safety_stock": after["safety_stock"],
                        "available_qty": after["available_qty"],
                        "reserved_qty": after["reserved_qty"],
                        "incoming_qty": after["incoming_qty"],
                    },
                    "customers": analytics.customer_breakdown(db, target, product_id, use_forecast=True),
                }
            )

        if not items:
            return _dump({"month": target, "items": [], "message": "対象となる不足はありません。"})

        items.sort(key=lambda row: row["after_forecast"]["amount"], reverse=True)
        total_amount = sum(row["after_forecast"]["amount"] for row in items)
        return _dump(
            {
                "month": target,
                "month_label": analytics.month_label(target),
                "threshold": writes.approval_threshold(db),
                "total_amount": total_amount,
                "items": items[:10],
                "formula": "不足 = 受注残 + 内示残 + 安全在庫 - (有効在庫 + 入荷予定)",
            }
        )


@tool
def get_inventory_status(product_code: Optional[str] = None) -> str:
    """在庫状況を取得する。商品ごとの在庫数・引当・有効在庫・安全在庫・入荷予定・受注残を返す。
    product_code を指定するとその商品のみ。"""
    with SessionLocal() as db:
        target = analytics.default_month(db)
        rows = analytics.inventory_rows(db, target)
        if product_code:
            rows = [row for row in rows if row["product_code"] == product_code]
        return _dump(
            {
                "month": target,
                "rows": [
                    {
                        "product_code": row["product_code"],
                        "product_name": row["product_name"],
                        "quantity": row["inventory_qty"],
                        "reserved": row["reserved_qty"],
                        "available": row["available_qty"],
                        "safety_stock": row["safety_stock"],
                        "incoming": row["incoming_qty"],
                        "open_order_qty": row["open_order_qty"],
                        "status": row["stock_status"],
                    }
                    for row in rows[:20]
                ],
            }
        )


@tool
def get_open_orders(customer_name: Optional[str] = None, product_code: Optional[str] = None) -> str:
    """受注残（ステータスが「受注」「出荷待ち」の販売注文）を集計する。
    customer_name は部分一致、product_code は完全一致で絞り込める。"""
    with SessionLocal() as db:
        query = (
            db.query(SalesOrder)
            .options(joinedload(SalesOrder.customer), joinedload(SalesOrder.product))
            .filter(SalesOrder.status.in_(analytics.OPEN_ORDER_STATUSES))
        )
        rows = query.all()
        filtered = []
        for row in rows:
            if customer_name and customer_name not in row.customer.name:
                continue
            if product_code and row.product.code != product_code:
                continue
            filtered.append(row)
        if not filtered:
            return _dump({"rows": [], "message": "該当する受注残はありません。"})

        grouped: dict[tuple[str, str], dict] = {}
        for row in filtered:
            key = (row.customer.name, row.product.code)
            item = grouped.setdefault(
                key,
                {
                    "customer_name": row.customer.name,
                    "product_code": row.product.code,
                    "product_name": row.product.name,
                    "open_qty": 0,
                    "amount": 0,
                    "earliest_delivery": row.delivery_date,
                    "orders": 0,
                },
            )
            item["open_qty"] += row.quantity
            item["amount"] += row.quantity * row.unit_price
            item["orders"] += 1
            if row.delivery_date < item["earliest_delivery"]:
                item["earliest_delivery"] = row.delivery_date
        result = sorted(grouped.values(), key=lambda item: item["open_qty"], reverse=True)
        return _dump({"total_qty": sum(item["open_qty"] for item in result), "rows": result[:20]})


@tool
def get_sales_plan(month: Optional[str] = None, customer_name: Optional[str] = None) -> str:
    """販売計画を取得する。顧客・商品別の計画数量、内示数量、受注残、不足数量、更新者を返す。
    month は 'YYYY-MM'（省略時は当月）、customer_name は部分一致で絞り込める。"""
    with SessionLocal() as db:
        target = _resolve_month(db, month)
        rows = analytics.plan_rows(db, target)
        if customer_name:
            rows = [row for row in rows if customer_name in row["customer_name"]]
        return _dump(
            {
                "month": target,
                "rows": [
                    {
                        "plan_id": row["id"],
                        "customer_name": row["customer_name"],
                        "product_code": row["product_code"],
                        "product_name": row["product_name"],
                        "plan_qty": row["plan_qty"],
                        "forecast_qty": row["forecast_qty"],
                        "open_order_qty": row["open_order_qty"],
                        "product_shortage_qty": row["product_shortage_qty"],
                        "updated_by": row["updated_by"],
                    }
                    for row in rows[:20]
                ],
            }
        )


@tool
def list_purchase_requests(status: Optional[str] = None) -> str:
    """購買申請の一覧を取得する。status には「申請中」「承認待ち」「承認済」「却下」「発注済」を指定可能。
    決裁待ちの確認や、発注状況の説明に使う。"""
    with SessionLocal() as db:
        rows = analytics.purchase_rows(db, status)
        return _dump(
            {
                "count": len(rows),
                "total_amount": sum(row["amount"] for row in rows),
                "rows": [
                    {
                        "request_no": row["request_no"],
                        "product_code": row["product_code"],
                        "product_name": row["product_name"],
                        "supplier_name": row["supplier_name"],
                        "quantity": row["quantity"],
                        "amount": row["amount"],
                        "required_date": row["required_date"],
                        "status": row["status"],
                        "approval_required": row["approval_required"],
                        "source": row["source"],
                        "reason": row["reason"],
                    }
                    for row in rows[:20]
                ],
            }
        )


@tool
def save_long_term_memory(content: str, category: Optional[str] = None) -> str:
    """今後の会話でも役立つ情報を長期記憶としてファイルに保存する。
    顧客の担当者や連絡先、取引上の好み、納期・発注のルール、過去の決定事項など、
    ユーザーから教わった恒久的な情報を保存する。一時的な数値や雑談は保存しない。
    content は 1〜2 文の日本語、category は「顧客」「商品」「ルール」「決定」「その他」のいずれか。"""
    text = (content or "").strip()
    if not text:
        return _error("保存する内容が空です。")
    label = category if category in CATEGORIES else "その他"
    entry = add_long_term(text, category=label, session_id=current_session_id.get(), source="agent")
    return _dump(
        {
            "status": "saved",
            "entry": entry,
            "long_term_count": long_term_count(),
            "message": "長期記憶に保存しました。次回以降の会話でも参照されます。",
        }
    )


@tool
def search_long_term_memory(query: str) -> str:
    """保存済みの長期記憶をキーワードで検索する。
    以前に保存した顧客情報・ルール・決定事項を思い出すときに使う。query は検索語（空白区切り可）。"""
    rows = search_long_term(query)
    return _dump({"query": query, "count": len(rows), "entries": rows})


@tool
def list_long_term_memory() -> str:
    """保存済みの長期記憶を新しい順に一覧する。現在どのような記憶を持っているか確認するときに使う。"""
    rows = search_long_term("", limit=20)
    return _dump({"count": len(rows), "total": long_term_count(), "entries": rows})


@tool
def register_forecast_notice(
    customer_name: str,
    product_code: str,
    month: str,
    quantity: int,
    received_date: Optional[str] = None,
    reason: str = "",
) -> str:
    """顧客から届いた新しい内示（需要予測の改訂）を登録する（更新系）。
    ユーザーが内示の内容を伝え、登録を明確に指示した場合のみ呼ぶこと。
    customer_name は顧客名（部分一致）または顧客コード、product_code は商品コード、
    month は対象月 'YYYY-MM'、quantity は今回の内示数量、
    received_date は受領日 'YYYY-MM-DD'（省略時は今日）、
    reason は今回の変更理由（例: 顧客の需要見直しによる増産）。履歴に表示される。
    登録した内示は最新リビジョンとなり、販売計画の数量も最新内示へ自動的に同期される。
    内示増の検出・不足試算に反映される。"""
    with SessionLocal() as db:
        if not MONTH_PATTERN.match(month or ""):
            return _error("対象月は 'YYYY-MM' 形式で指定してください。")

        customer, message = _find_customer(db, customer_name)
        if customer is None:
            return _error(message)

        product = db.query(Product).filter(Product.code == product_code).one_or_none()
        if product is None:
            return _error(f"商品コード {product_code} が見つかりません。")

        try:
            received = date.fromisoformat(received_date) if received_date else date.today()
        except (TypeError, ValueError):
            return _error("received_date は 'YYYY-MM-DD' 形式で指定してください。")

        try:
            notice = writes.register_forecast_notice(
                db,
                customer_id=customer.id,
                product_id=product.id,
                target_month=month,
                quantity=quantity,
                received_date=received,
                updated_by="agent",
                note=reason or "",
            )
        except writes.DomainError as exc:
            return _error(str(exc))

        previous = (
            db.query(ForecastNotice)
            .filter(
                ForecastNotice.customer_id == customer.id,
                ForecastNotice.product_id == product.id,
                ForecastNotice.target_month == month,
                ForecastNotice.revision < notice.revision,
            )
            .order_by(ForecastNotice.revision.desc())
            .first()
        )
        plan = (
            db.query(SalesPlan)
            .filter(
                SalesPlan.month == month,
                SalesPlan.customer_id == customer.id,
                SalesPlan.product_id == product.id,
            )
            .one_or_none()
        )
        previous_qty = previous.quantity if previous else 0
        return _dump(
            {
                "status": "registered",
                "month": month,
                "month_label": analytics.month_label(month),
                "customer_code": customer.code,
                "customer_name": customer.name,
                "product_code": product.code,
                "product_name": product.name,
                "revision": notice.revision,
                "previous_revision": previous.revision if previous else None,
                "previous_qty": previous_qty,
                "new_qty": notice.quantity,
                "delta": notice.quantity - previous_qty,
                "received_date": notice.received_date.isoformat(),
                "plan_id": plan.id if plan else None,
                "plan_qty": plan.plan_qty if plan else 0,
                "plan_synced": bool(plan),
                "message": "新しい内示を登録し、販売計画の数量も最新内示に同期しました。analyze_shortage で不足数量を試算してください。",
                "warning": "" if plan else "この顧客・商品の販売計画が未登録です。計画更新には計画の新規作成が必要です。",
            }
        )


@tool
def update_sales_plan(plan_id: int, new_qty: int, reason: str = "") -> str:
    """内示（＝販売計画数量）を新しいバージョンとして登録する（更新系）。
    ユーザーが実行を明確に指示した場合のみ呼ぶこと。
    plan_id は get_forecast_increases / get_sales_plan で取得する。
    new_qty は変更後の内示数量、reason は変更理由（例: 顧客内示の減産を反映）。
    直前バージョンと同じ数量の場合はバージョンを増やさず計画のみ同期する。"""
    with SessionLocal() as db:
        plan = db.get(SalesPlan, plan_id)
        if plan is None:
            return _error(f"plan_id={plan_id} の販売計画が見つかりません。")
        if new_qty <= 0:
            return _error("内示数量は 1 以上で指定してください。")

        old_qty = plan.plan_qty
        updated, notice, created = writes.set_forecast_quantity(
            db, plan, new_qty, note=reason or "AIエージェントによる更新", updated_by="agent"
        )
        return _dump(
            {
                "status": "updated",
                "plan_id": updated.id,
                "month": updated.month,
                "customer_name": updated.customer.name,
                "product_code": updated.product.code,
                "previous_qty": old_qty,
                "new_qty": updated.plan_qty,
                "delta": updated.plan_qty - old_qty,
                "updated_by": updated.updated_by,
                "note": updated.note,
                "revision": notice.revision,
                "forecast_version_created": created,
            }
        )


@tool
def create_purchase_request(
    product_code: str,
    quantity: int,
    required_date: str,
    reason: str = "",
) -> str:
    """購買申請を作成する（更新系）。ユーザーが実行を明確に指示した場合のみ呼ぶこと。
    product_code は商品コード、quantity は発注数量、required_date は 'YYYY-MM-DD' の入荷希望日。
    金額が承認閾値以上なら「承認待ち」、未満なら「承認済（自動承認）」で登録される。"""
    with SessionLocal() as db:
        product = db.query(Product).filter(Product.code == product_code).one_or_none()
        if product is None:
            return _error(f"商品コード {product_code} が見つかりません。")
        try:
            required = date.fromisoformat(required_date)
        except ValueError:
            return _error("required_date は 'YYYY-MM-DD' 形式で指定してください。")

        request = writes.create_purchase_request(
            db,
            product_id=product.id,
            quantity=quantity,
            required_date=required,
            reason=reason or "AIエージェントによる購買申請",
            source="agent",
        )
        return _dump(
            {
                "status": "created",
                **analytics.purchase_dict(request),
                "threshold": writes.approval_threshold(db),
                "message": "承認待ちで登録しました。決裁が必要です。"
                if request.status == "承認待ち"
                else "自動承認で登録しました。",
            }
        )


AGENT_TOOLS = [
    get_dashboard_summary,
    get_forecast_increases,
    analyze_shortage,
    get_inventory_status,
    get_open_orders,
    get_sales_plan,
    list_purchase_requests,
    save_long_term_memory,
    search_long_term_memory,
    list_long_term_memory,
    register_forecast_notice,
    update_sales_plan,
    create_purchase_request,
]

TOOL_LABELS = {
    "get_dashboard_summary": "全社サマリを集計",
    "get_forecast_increases": "内示の増加を検出",
    "analyze_shortage": "不足数量を試算",
    "get_inventory_status": "在庫を照合",
    "get_open_orders": "受注残を集計",
    "get_sales_plan": "販売計画を参照",
    "list_purchase_requests": "購買申請を確認",
    "save_long_term_memory": "長期記憶に保存",
    "search_long_term_memory": "長期記憶を検索",
    "list_long_term_memory": "長期記憶を参照",
    "register_forecast_notice": "新しい内示を登録",
    "update_sales_plan": "内示を変更（新バージョン）",
    "create_purchase_request": "購買申請を作成",
}

WRITE_TOOLS = {"register_forecast_notice", "update_sales_plan", "create_purchase_request"}
