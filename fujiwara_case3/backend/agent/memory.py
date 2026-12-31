"""販売エージェントの記憶をファイルで管理する.

- 短期記憶: セッションごとの会話履歴（data/memory/short_term/<session_id>.json）
- 長期記憶: セッションをまたいで保持する知識（data/memory/long_term.json）

いずれも JSON ファイルへ原子的に書き込むため、サーバを再起動しても会話と知識が残る。
"""
from __future__ import annotations

import json
import os
import re
import threading
import uuid
from contextvars import ContextVar
from datetime import datetime
from pathlib import Path

from ..config import LONG_TERM_MEMORY_PATH, SHORT_TERM_MEMORY_DIR

SESSION_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,80}$")
CATEGORIES = ("顧客", "商品", "ルール", "決定", "その他")

SHORT_TERM_MAX_TURNS = 60       # ファイルに残す最大発話数（古いものから削除）
PROMPT_HISTORY_TURNS = 12       # プロンプトへ引き継ぐ直近の発話数
PROMPT_HISTORY_CHARS = 1500     # 引き継ぐ 1 発話あたりの最大文字数
TURN_MAX_CHARS = 8000           # 保存する 1 発話の最大文字数
LONG_TERM_MAX_ENTRIES = 200
PROMPT_LONG_TERM_ENTRIES = 20
PROMPT_LONG_TERM_CHARS = 200

_lock = threading.RLock()

# 実行中の会話のセッションID。ツールから参照して長期記憶の出所を記録する
current_session_id: ContextVar[str] = ContextVar("agent_session_id", default="")


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _read_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return default
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default
    return data if isinstance(data, dict) else default


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def _session_path(session_id: str) -> Path:
    value = (session_id or "").strip()
    if not SESSION_ID_PATTERN.match(value):
        raise ValueError("セッションIDの形式が不正です。")
    return SHORT_TERM_MEMORY_DIR / f"{value}.json"


# ---------------------------------------------------------------------------
# 短期記憶（会話履歴）
# ---------------------------------------------------------------------------
def _empty_session(session_id: str) -> dict:
    stamp = _now()
    return {"session_id": session_id, "created_at": stamp, "updated_at": stamp, "turns": []}


def load_session(session_id: str) -> dict:
    """セッションの会話履歴を読み込む（未作成なら空の履歴を返す）."""
    path = _session_path(session_id)
    with _lock:
        data = _read_json(path, {})
    turns = data.get("turns")
    if not isinstance(turns, list):
        turns = []
    base = _empty_session(session_id)
    base["turns"] = [turn for turn in turns if isinstance(turn, dict) and turn.get("content")]
    base["created_at"] = data.get("created_at") or base["created_at"]
    base["updated_at"] = data.get("updated_at") or base["updated_at"]
    return base


def append_turn(session_id: str, role: str, content: str, tools: list[str] | None = None) -> dict:
    """会話の 1 発話を履歴ファイルへ追記する."""
    text = (content or "").strip()
    if not text:
        return load_session(session_id)
    turn = {"role": role, "content": text[:TURN_MAX_CHARS], "at": _now()}
    if tools:
        turn["tools"] = list(dict.fromkeys(tools))

    path = _session_path(session_id)
    with _lock:
        session = load_session(session_id)
        session["turns"].append(turn)
        session["turns"] = session["turns"][-SHORT_TERM_MAX_TURNS:]
        session["updated_at"] = turn["at"]
        _write_json(path, session)
    return session


def clear_session(session_id: str) -> bool:
    """セッションの短期記憶（履歴ファイル）を削除する."""
    path = _session_path(session_id)
    with _lock:
        if not path.exists():
            return False
        path.unlink()
    return True


def turn_count(session_id: str) -> int:
    return len(load_session(session_id)["turns"])


def history_messages(session_id: str, limit: int = PROMPT_HISTORY_TURNS) -> list[dict[str, str]]:
    """プロンプトへ渡す直近の会話履歴をメッセージ形式で返す."""
    turns = load_session(session_id)["turns"][-limit:]
    messages: list[dict[str, str]] = []
    for turn in turns:
        role = turn.get("role")
        if role not in ("user", "assistant"):
            continue
        content = str(turn.get("content") or "").strip()
        if not content:
            continue
        messages.append({"role": role, "content": content[:PROMPT_HISTORY_CHARS]})
    return messages


# ---------------------------------------------------------------------------
# 長期記憶（セッションをまたぐ知識）
# ---------------------------------------------------------------------------
def load_long_term() -> list[dict]:
    """長期記憶の一覧を新しい順で返す."""
    with _lock:
        data = _read_json(LONG_TERM_MEMORY_PATH, {})
    entries = data.get("entries")
    if not isinstance(entries, list):
        return []
    rows = [row for row in entries if isinstance(row, dict) and row.get("content")]
    rows.sort(key=lambda row: row.get("updated_at") or row.get("created_at") or "", reverse=True)
    return rows


def _normalize(text: str) -> str:
    return re.sub(r"\s+", "", (text or "")).lower()


def add_long_term(
    content: str,
    category: str = "その他",
    session_id: str = "",
    source: str = "agent",
) -> dict:
    """長期記憶を追加する（同一内容は重複登録せず更新日時のみ更新）."""
    text = (content or "").strip()
    if not text:
        raise ValueError("保存する内容が空です。")
    label = category if category in CATEGORIES else "その他"
    stamp = _now()

    with _lock:
        entries = load_long_term()
        normalized = _normalize(text)
        for entry in entries:
            if _normalize(str(entry.get("content"))) == normalized:
                entry["updated_at"] = stamp
                entry["category"] = label
                _write_json(LONG_TERM_MEMORY_PATH, {"entries": entries})
                return {**entry, "duplicated": True}

        entry = {
            "id": f"m-{uuid.uuid4().hex[:12]}",
            "category": label,
            "content": text[:1000],
            "source": source,
            "session_id": session_id,
            "created_at": stamp,
            "updated_at": stamp,
        }
        entries.append(entry)
        entries = entries[-LONG_TERM_MAX_ENTRIES:]
        _write_json(LONG_TERM_MEMORY_PATH, {"entries": entries})
    return {**entry, "duplicated": False}


def delete_long_term(entry_id: str) -> bool:
    """長期記憶を 1 件削除する."""
    with _lock:
        entries = load_long_term()
        remaining = [entry for entry in entries if entry.get("id") != entry_id]
        if len(remaining) == len(entries):
            return False
        _write_json(LONG_TERM_MEMORY_PATH, {"entries": remaining})
    return True


def search_long_term(query: str, limit: int = 10) -> list[dict]:
    """キーワードで長期記憶を検索する（一致しない場合は新しい順の先頭を返す）."""
    entries = load_long_term()
    tokens = [token for token in re.split(r"[\s　,、。・/]+", (query or "").strip()) if token]
    if not tokens:
        return entries[:limit]
    lowered = [token.lower() for token in tokens]
    scored = []
    for entry in entries:
        haystack = f"{entry.get('category', '')}{entry.get('content', '')}".lower()
        score = sum(haystack.count(token) for token in lowered)
        if score > 0:
            scored.append((score, entry))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [entry for _, entry in scored[:limit]]


def long_term_count() -> int:
    return len(load_long_term())


def render_long_term(limit: int = PROMPT_LONG_TERM_ENTRIES) -> str:
    """長期記憶をプロンプト用の箇条書きへ整形する."""
    rows = load_long_term()[:limit]
    return "\n".join(
        f"- [{row.get('category', 'その他')}] {str(row.get('content'))[:PROMPT_LONG_TERM_CHARS]}" for row in rows
    )


def system_memory_block() -> str:
    """システムメッセージとして渡す長期記憶のブロック（記憶が無ければ空文字）."""
    memory_text = render_long_term()
    if not memory_text:
        return ""
    return (
        "# 長期記憶（過去の会話から保存された情報）\n"
        "以下はファイルに保存された、以前の会話で確定した知識です。回答の前提として利用してください。\n"
        f"{memory_text}\n"
        "新しい知識を得たら save_long_term_memory で追記し、古い記憶を確認したい場合は "
        "search_long_term_memory / list_long_term_memory を使う。"
    )
