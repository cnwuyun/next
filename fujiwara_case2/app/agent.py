"""deepagents を使った会社管理エージェント。"""

from __future__ import annotations

import json
import os
from contextvars import ContextVar
from datetime import date
from functools import lru_cache
from typing import Any

from deepagents import create_deep_agent
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from . import db

load_dotenv()

ACTION_SINK: ContextVar[list[dict[str, Any]] | None] = ContextVar("action_sink", default=None)


def _record_action(kind: str, number: str, label: str) -> None:
    sink = ACTION_SINK.get()
    if sink is not None:
        sink.append({"type": kind, "number": number, "label": label})


def _json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, default=str)


class OrderItemInput(BaseModel):
    product_code: str = Field(description="商品コード（例: P-003）。search_products で確認したコードを指定する。")
    quantity: int = Field(description="数量（1以上の整数）")
    unit_price: float | None = Field(default=None, description="販売単価。省略時は商品マスタの販売単価を使用する。")


class PurchaseItemInput(BaseModel):
    product_code: str = Field(description="商品コード（例: P-006）")
    quantity: int = Field(description="購買数量（1以上の整数）")
    unit_price: float | None = Field(default=None, description="仕入単価。省略時は商品マスタの仕入単価を使用する。")


@tool
def search_products(keyword: str) -> str:
    """商品名・商品コード・カテゴリのキーワードで商品を検索し、在庫と単価を返します。
    顧客の依頼に含まれる商品名から商品コードを特定するときに最初に使います。"""
    try:
        rows = db.list_inventory(keyword=keyword)
        items = [
            {
                "product_code": r["code"],
                "name": r["name"],
                "category": r["category"],
                "unit": r["unit"],
                "unit_price": r["unit_price"],
                "cost_price": r["cost_price"],
                "on_hand": r["quantity_on_hand"],
                "available": r["quantity_available"],
                "stock_status": r["stock_status"],
                "supplier": r["supplier_name"],
            }
            for r in rows[:15]
        ]
        return _json({"count": len(items), "items": items})
    except Exception as exc:  # noqa: BLE001
        return _json({"error": str(exc)})


@tool
def get_inventory(keyword: str = "", low_stock_only: bool = False) -> str:
    """在庫一覧を返します。keyword で商品名・コード・カテゴリを絞り込めます。
    low_stock_only=True の場合は安全在庫を下回っている商品だけを返します。"""
    try:
        rows = db.list_inventory(keyword=keyword, low_only=low_stock_only)
        items = [
            {
                "product_code": r["code"],
                "name": r["name"],
                "category": r["category"],
                "warehouse": r["warehouse"],
                "on_hand": r["quantity_on_hand"],
                "reserved": r["quantity_reserved"],
                "available": r["quantity_available"],
                "on_order": r["quantity_on_order"],
                "safety_stock": r["safety_stock"],
                "stock_status": r["stock_status"],
                "unit": r["unit"],
                "supplier": r["supplier_name"],
            }
            for r in rows[:40]
        ]
        return _json({"count": len(items), "items": items})
    except Exception as exc:  # noqa: BLE001
        return _json({"error": str(exc)})


@tool
def list_customers(keyword: str = "") -> str:
    """顧客マスタを検索します。顧客名の表記ゆれを確認するときに使います。"""
    try:
        rows = db.list_customers(keyword=keyword)
        return _json(
            {
                "count": len(rows),
                "items": [
                    {"customer_code": r["code"], "name": r["name"], "country": r["country"]} for r in rows[:20]
                ],
            }
        )
    except Exception as exc:  # noqa: BLE001
        return _json({"error": str(exc)})


@tool
def create_sales_order_draft(
    customer_name: str,
    items: list[OrderItemInput],
    required_date: str = "",
    notes: str = "",
) -> str:
    """顧客名と商品明細から販売注文のドラフト（ステータス: 下書き）を作成し、注文番号を返します。
    顧客が未登録の場合は自動的に顧客マスタへ登録されます。required_date は YYYY-MM-DD 形式です。"""
    try:
        order = db.create_sales_order(
            customer_name=customer_name,
            items=[i.model_dump() for i in items],
            required_date=required_date,
            notes=notes,
            created_by="AIエージェント",
            status="下書き",
        )
        _record_action("sales_order", order["order_no"], f"販売注文 {order['order_no']}（下書き）")
        return _json(
            {
                "order_no": order["order_no"],
                "status": order["status"],
                "customer_name": order["customer_name"],
                "order_date": order["order_date"],
                "required_date": order["required_date"],
                "total_amount": order["total_amount"],
                "items": [
                    {
                        "product_code": i["product_code"],
                        "product_name": i["product_name"],
                        "quantity": i["quantity"],
                        "unit": i["unit"],
                        "unit_price": i["unit_price"],
                        "amount": i["amount"],
                    }
                    for i in order["items"]
                ],
                "note": "下書きとして保存しました。内容を確認し、画面から確定してください。",
            }
        )
    except Exception as exc:  # noqa: BLE001
        return _json({"error": str(exc)})


@tool
def get_sales_order_detail(order_no: str) -> str:
    """販売注文番号（例: SO-2026-0016）を指定して、明細・在庫・不足状況を取得します。
    購買申請を作る前の確認に使います。"""
    try:
        order = db.get_sales_order(order_no)
        return _json(
            {
                "order_no": order["order_no"],
                "status": order["status"],
                "customer_name": order["customer_name"],
                "order_date": order["order_date"],
                "total_amount": order["total_amount"],
                "items": [
                    {
                        "product_code": i["product_code"],
                        "product_name": i["product_name"],
                        "quantity": i["quantity"],
                        "unit": i["unit"],
                        "on_hand": i["quantity_on_hand"],
                        "available_for_order": i["quantity_available_for_order"],
                        "on_order": i["quantity_on_order"],
                        "shortage": i["shortage"],
                        "supplier": i["supplier_name"],
                    }
                    for i in order["items"]
                ],
                "shortages": order["shortages"],
            }
        )
    except Exception as exc:  # noqa: BLE001
        return _json({"error": str(exc)})


@tool
def create_purchase_request_draft(order_no: str, items: list[PurchaseItemInput] | None = None) -> str:
    """販売注文番号を指定し、在庫不足分の購買申請ドラフト（ステータス: 下書き）を仕入先ごとに作成します。
    items を省略した場合は在庫状況から不足数を自動計算します。数量を指定する場合のみ items を渡してください。"""
    try:
        explicit = [i.model_dump() for i in items] if items else None
        result = db.create_purchase_requests_for_order(order_no, explicit)
        for created in result.get("created", []):
            _record_action(
                "purchase_request",
                created["request_no"],
                f"購買申請 {created['request_no']}（下書き）",
            )
        return _json(result)
    except Exception as exc:  # noqa: BLE001
        return _json({"error": str(exc)})


SYSTEM_PROMPT = f"""あなたはネクスティエレクトロニクス株式会社（NEXTY Electronics）の「会社管理エージェント」です。電子部品・半導体商社の営業・購買・在庫担当者の業務を支援します。

## 役割
1. 顧客のニーズ（顧客名・商品・数量など）を聞き取り、販売注文のドラフトを作成する。
2. 販売注文（注文番号、または会話内で直前に作成した注文）について、在庫状況を確認し、不足分の購買申請ドラフトを作成する。

## 商材
- 半導体、電子部品、パワーデバイス、モジュール、設計・開発サービス。

## 必ず守るルール
- 日本語で、専門的かつ簡潔に回答する。
- 商品は必ず search_products で検索し、商品コード・在庫・単価を確認する。存在しない商品コードを推測してはいけない。
- 顧客名・商品・数量が不足している場合は、勝手に補完せず質問する。
- 販売注文は create_sales_order_draft で作成する。作成後は「下書き」であることと注文番号を明示する。
- 購買申請は、対象の販売注文を特定したうえで get_sales_order_detail で不足状況を確認し、create_purchase_request_draft で作成する。
- 会話内で直前に販売注文を作成している場合、「このニーズ」「この注文」「その注文」などはその注文を指す。注文番号を再質問せず、直前の注文番号を再利用する。
- 顧客ニーズと同時に「必要な購買内容」を聞かれた場合は、まず create_sales_order_draft で販売注文ドラフトを作成し、続けてその注文番号で購買申請ドラフトを作成する。
- 会話内に注文番号もなく、対象注文を特定できない場合のみ、注文番号または顧客ニーズを質問する。
- 販売注文ドラフト作成後、在庫不足に触れる場合は get_sales_order_detail で対象注文の不足状況を確認してから説明する。
- 引当可能在庫・不足数を回答するときは、商品検索の available ではなく、対象注文の get_sales_order_detail に含まれる available_for_order と shortage を正とする。
- 購買申請は不足分のみを対象とし、仕入先ごとに1件ずつ作成される。在庫が足りている場合は作成しない。
- ツールの戻り値にない在庫数・金額・納期を創作しない。
- 作成した注文・購買申請は必ず「下書き」であり、確定は人間が画面で行うことを伝える。
- ファイル操作・シェル実行・サブエージェント（ls, read_file, write_file, edit_file, glob, grep, execute, task）は使用しない。
- 回答は必要に応じて Markdown の表を使い、最後に「次のアクション」を1〜2行で添える。

## 今日の日付
{date.today().isoformat()}

## 業務ルール
- 引当可能在庫 = 現在庫 - 既存の確定注文の引当
- 不足数 = 今回の注文数量 - 引当可能在庫 - 発注残
- 通貨は日本円（JPY）。
"""


@lru_cache(maxsize=1)
def get_agent():
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("DEEPSEEK_API_KEY が設定されていません。.env を確認してください。")
    model = ChatOpenAI(
        model=os.getenv("DEEPSEEK_MODEL_NAME", "deepseek-flash"),
        base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        api_key=api_key,
        temperature=0,
        timeout=180,
        max_retries=1,
    )
    return create_deep_agent(
        model=model,
        tools=[
            search_products,
            get_inventory,
            list_customers,
            create_sales_order_draft,
            get_sales_order_detail,
            create_purchase_request_draft,
        ],
        system_prompt=SYSTEM_PROMPT,
    )


def get_agent_config() -> dict[str, str]:
    return {
        "model": os.getenv("DEEPSEEK_MODEL_NAME", "deepseek-flash"),
        "base_url": os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        "configured": "true" if os.getenv("DEEPSEEK_API_KEY", "").strip() else "false",
    }
