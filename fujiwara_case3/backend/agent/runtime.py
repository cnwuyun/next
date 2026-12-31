"""販売エージェントの実行と SSE 変換."""
from __future__ import annotations

import asyncio
import json
import threading
import time
import uuid
from typing import AsyncIterator

from deepagents import create_deep_agent
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver

from ..config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL_NAME
from . import memory
from .prompt import build_system_prompt
from .tools import AGENT_TOOLS, TOOL_LABELS, WRITE_TOOLS

_agent = None
_lock = threading.Lock()
_checkpointer = InMemorySaver()


def _build_agent():
    if not DEEPSEEK_API_KEY:
        raise RuntimeError("DEEPSEEK_API_KEY が設定されていません。.env を確認してください。")
    llm = ChatOpenAI(
        model=DEEPSEEK_MODEL_NAME,
        api_key=DEEPSEEK_API_KEY,
        base_url=DEEPSEEK_BASE_URL,
        temperature=0.1,
        timeout=90,
        max_retries=1,
        streaming=True,
    )
    return create_deep_agent(
        model=llm,
        tools=AGENT_TOOLS,
        system_prompt=build_system_prompt(),
        checkpointer=_checkpointer,
    )


def get_agent():
    global _agent
    if _agent is None:
        with _lock:
            if _agent is None:
                _agent = _build_agent()
    return _agent


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def _content_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("type") in ("text", "text_delta"):
                parts.append(item.get("text") or "")
        return "".join(parts)
    return ""


def _chunk_text(chunk) -> str:
    return _content_text(getattr(chunk, "content", ""))


def _chunk_reasoning(chunk) -> str:
    """モデルが推論内容（reasoning_content）を返す場合に取り出す."""
    kwargs = getattr(chunk, "additional_kwargs", None) or {}
    value = kwargs.get("reasoning_content") or kwargs.get("reasoning")
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return _content_text(value)
    return ""


def _tool_text(output) -> str:
    content = getattr(output, "content", output)
    text = _content_text(content) if not isinstance(content, str) else content
    text = (text or "").strip().replace("\n", " ")
    return text[:400]


def _short_args(args) -> str:
    if not isinstance(args, dict):
        return ""
    keys = ("month", "product_code", "plan_id", "new_qty", "quantity", "required_date", "received_date", "customer_name", "status")
    picked = {key: args[key] for key in keys if key in args}
    if not picked:
        picked = {key: value for key, value in list(args.items())[:3]}
    return json.dumps(picked, ensure_ascii=False)[:160]


def _friendly_error(exc: Exception) -> str:
    name = type(exc).__name__
    text = str(exc)
    lowered = text.lower()
    if "api_key" in lowered or "401" in text or "authentication" in lowered or "unauthorized" in lowered:
        return "AIモデルの認証に失敗しました。.env の DEEPSEEK_API_KEY を確認してください。"
    if "timeout" in lowered or "timed out" in lowered:
        return "AIモデルの応答がタイムアウトしました。少し待って再度お試しください。"
    if "connect" in lowered or "network" in lowered:
        return "AIモデルに接続できませんでした。ネットワークと DEEPSEEK_BASE_URL を確認してください。"
    if "integrityerror" in name.lower() or "unique constraint" in lowered:
        return "データの登録処理が競合しました。もう一度お試しください。"
    first_line = text.split("\n")[0]
    return f"エージェントの実行中にエラーが発生しました（{name}）: {first_line[:160]}"


async def stream_agent_reply(session_id: str, message: str) -> AsyncIterator[str]:
    started = time.time()
    yield _sse("meta", {"session_id": session_id})

    try:
        history = memory.history_messages(session_id)
        # 応答が失敗しても質問は残るよう、先にユーザー発話をファイルへ保存する
        memory.append_turn(session_id, "user", message)
    except ValueError as exc:
        yield _sse("error", {"message": str(exc)})
        yield _sse("done", {"elapsed_ms": 0, "changed": False})
        return

    try:
        agent = get_agent()
    except Exception as exc:  # noqa: BLE001
        yield _sse("error", {"message": _friendly_error(exc)})
        yield _sse("done", {"elapsed_ms": 0, "changed": False})
        return

    # 短期記憶（ファイルの履歴）を毎回プロンプトへ載せるため、スレッドは 1 リクエスト限りにする
    config = {"configurable": {"thread_id": f"{session_id}:{uuid.uuid4().hex[:8]}"}, "recursion_limit": 40}
    messages: list[dict] = []
    memory_block = memory.system_memory_block()
    if memory_block:
        messages.append({"role": "system", "content": memory_block})
    messages.extend(history)
    messages.append({"role": "user", "content": message})
    inputs = {"messages": messages}

    changed = False
    answer_parts: list[str] = []
    tools_used: list[str] = []
    token = memory.current_session_id.set(session_id)

    try:
        async for event in agent.astream_events(inputs, config=config, version="v2"):
            kind = event.get("event")
            node = ((event.get("metadata") or {}).get("langgraph_node") or "").lower()

            if kind == "on_chat_model_stream":
                if "summar" in node:
                    continue
                chunk = event.get("data", {}).get("chunk")
                reasoning = _chunk_reasoning(chunk)
                if reasoning:
                    yield _sse("thinking", {"text": reasoning})
                text = _chunk_text(chunk)
                if text:
                    answer_parts.append(text)
                    yield _sse("token", {"text": text})
            elif kind == "on_tool_start":
                name = event.get("name", "")
                if name in TOOL_LABELS:
                    tools_used.append(name)
                    yield _sse(
                        "tool_call",
                        {"name": name, "label": TOOL_LABELS[name], "args": _short_args(event.get("data", {}).get("input"))},
                    )
            elif kind == "on_tool_end":
                name = event.get("name", "")
                if name in TOOL_LABELS:
                    yield _sse(
                        "tool_result",
                        {"name": name, "label": TOOL_LABELS[name], "summary": _tool_text(event.get("data", {}).get("output"))},
                    )
                    if name in WRITE_TOOLS:
                        changed = True
                        entities = {
                            "register_forecast_notice": ["forecast_notices"],
                            "update_sales_plan": ["sales_plans"],
                            "create_purchase_request": ["purchase_requests"],
                        }.get(name, [])
                        yield _sse("data_changed", {"entities": entities})
    except asyncio.CancelledError:
        raise
    except Exception as exc:  # noqa: BLE001
        yield _sse("error", {"message": _friendly_error(exc)})
    finally:
        memory.current_session_id.reset(token)
        try:
            memory.append_turn(session_id, "assistant", "".join(answer_parts), tools_used)
        except (OSError, ValueError):
            pass
        yield _sse("done", {"elapsed_ms": int((time.time() - started) * 1000), "changed": changed})


def suggestions() -> list[dict]:
    return [
        {
            "title": "内示増の確認",
            "prompt": "内示が増えている商品を教えてください。不足数量と発注が必要かどうかも確認したいです。",
        },
        {
            "title": "不足数量の試算",
            "prompt": "来月の不足数量を、受注残・内示残・在庫の内訳つきで試算してください。",
        },
        {
            "title": "決裁待ちの確認",
            "prompt": "承認待ちの購買申請を金額の大きい順に教えてください。",
        },
        {
            "title": "内示増の反映",
            "prompt": "内示が増えた分の販売計画を更新して、不足分の購買申請を作成してください。",
        },
    ]
