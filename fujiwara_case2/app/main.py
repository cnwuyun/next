"""FastAPI アプリケーション。"""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

load_dotenv()

from . import agent as agent_module  # noqa: E402
from . import db  # noqa: E402

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="NEXTY Electronics 進銷存システム", version="1.0.0")

_chat_histories: dict[str, list[dict[str, str]]] = {}
_chat_lock = threading.Lock()
_MAX_HISTORY_MESSAGES = 24


class SalesOrderItemIn(BaseModel):
    product_code: str
    quantity: int = Field(gt=0)
    unit_price: float | None = None


class SalesOrderIn(BaseModel):
    customer_name: str
    required_date: str = ""
    notes: str = ""
    status: str = "下書き"
    items: list[SalesOrderItemIn]


class StatusIn(BaseModel):
    status: str


class ChatIn(BaseModel):
    session_id: str = "default"
    message: str


@app.on_event("startup")
def _startup() -> None:
    db.init_db()


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"status": "ok", **agent_module.get_agent_config()}


@app.get("/api/summary")
def summary() -> dict:
    return db.dashboard_summary()


@app.get("/api/categories")
def categories() -> dict:
    return {"items": db.list_categories()}


@app.get("/api/customers")
def customers(keyword: str = "") -> dict:
    return {"items": db.list_customers(keyword)}


@app.get("/api/suppliers")
def suppliers() -> dict:
    return {"items": db.list_suppliers()}


@app.get("/api/products")
def products(keyword: str = "") -> dict:
    return {"items": db.list_inventory(keyword=keyword)}


@app.get("/api/inventory")
def inventory(keyword: str = "", category: str = "", low_only: bool = False) -> dict:
    items = db.list_inventory(keyword=keyword, category=category, low_only=low_only)
    return {
        "items": items,
        "total": len(items),
        "low_count": sum(1 for i in items if i["stock_status"] == "不足"),
    }


@app.get("/api/inventory/{code}")
def inventory_item(code: str) -> dict:
    item = db.get_inventory_item(code)
    if item is None:
        raise HTTPException(status_code=404, detail="商品が見つかりません")
    return item


@app.get("/api/sales-orders")
def sales_orders(status: str = "", keyword: str = "") -> dict:
    return {"items": db.list_sales_orders(status=status, keyword=keyword)}


@app.post("/api/sales-orders")
def create_sales_order(payload: SalesOrderIn) -> dict:
    try:
        return db.create_sales_order(
            customer_name=payload.customer_name,
            items=[i.model_dump() for i in payload.items],
            required_date=payload.required_date,
            notes=payload.notes,
            created_by="手動",
            status=payload.status,
        )
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/sales-orders/{order_no}")
def sales_order_detail(order_no: str) -> dict:
    try:
        return db.get_sales_order(order_no)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.patch("/api/sales-orders/{order_no}/status")
def change_sales_order_status(order_no: str, payload: StatusIn) -> dict:
    try:
        return db.update_sales_order_status(order_no, payload.status)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/purchase-requests")
def purchase_requests(status: str = "", keyword: str = "") -> dict:
    return {"items": db.list_purchase_requests(status=status, keyword=keyword)}


@app.get("/api/purchase-requests/{request_no}")
def purchase_request_detail(request_no: str) -> dict:
    try:
        return db.get_purchase_request(request_no)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.patch("/api/purchase-requests/{request_no}/status")
def change_purchase_request_status(request_no: str, payload: StatusIn) -> dict:
    try:
        return db.update_purchase_request_status(request_no, payload.status)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _extract_reply(messages: list[Any]) -> str:
    for message in reversed(messages):
        if type(message).__name__ != "AIMessage":
            continue
        content = getattr(message, "content", "")
        if isinstance(content, str) and content.strip():
            return content.strip()
        if isinstance(content, list):
            parts = []
            for part in content:
                if isinstance(part, dict) and part.get("type") == "text":
                    parts.append(str(part.get("text", "")))
                elif isinstance(part, str):
                    parts.append(part)
            text = "".join(parts).strip()
            if text:
                return text
    return ""


@app.post("/api/chat")
def chat(payload: ChatIn) -> dict:
    message = payload.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="メッセージを入力してください")
    try:
        agent = agent_module.get_agent()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(
            status_code=503,
            detail=f"AIエージェントを初期化できませんでした: {exc}",
        ) from exc

    with _chat_lock:
        history = list(_chat_histories.get(payload.session_id, []))

    messages = history + [{"role": "user", "content": message}]
    actions: list[dict[str, Any]] = []
    token = agent_module.ACTION_SINK.set(actions)
    try:
        result = agent.invoke(
            {"messages": messages},
            config={"configurable": {"thread_id": payload.session_id}, "recursion_limit": 50},
        )
        reply = _extract_reply(result.get("messages", []))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"エージェントの実行に失敗しました: {exc}") from exc
    finally:
        agent_module.ACTION_SINK.reset(token)

    if not reply:
        reply = "処理を完了しました。作成した内容は各一覧画面で確認できます。"

    with _chat_lock:
        updated = history + [
            {"role": "user", "content": message},
            {"role": "assistant", "content": reply},
        ]
        _chat_histories[payload.session_id] = updated[-_MAX_HISTORY_MESSAGES:]

    return {"reply": reply, "actions": actions, "session_id": payload.session_id}


@app.post("/api/chat/reset")
def reset_chat(payload: dict[str, str] | None = None) -> dict:
    session_id = (payload or {}).get("session_id", "default")
    with _chat_lock:
        _chat_histories.pop(session_id, None)
    return {"status": "ok"}


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")
