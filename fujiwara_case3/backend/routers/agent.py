"""販売エージェント API（SSE・会話履歴・長期記憶）."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import StreamingResponse

from ..agent import memory
from ..agent.runtime import stream_agent_reply, suggestions
from ..schemas import ChatRequest

router = APIRouter(prefix="/api/agent", tags=["agent"])


@router.post("/chat")
async def chat(payload: ChatRequest):
    return StreamingResponse(
        stream_agent_reply(payload.session_id, payload.message),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/suggestions")
def get_suggestions():
    return {"suggestions": suggestions()}


@router.get("/sessions/{session_id}/history")
def get_history(session_id: str):
    """セッションの会話履歴（短期記憶）を返す."""
    try:
        session = memory.load_session(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "session_id": session_id,
        "created_at": session["created_at"],
        "updated_at": session["updated_at"],
        "turn_count": len(session["turns"]),
        "turns": session["turns"],
    }


@router.delete("/sessions/{session_id}/history", status_code=204)
def delete_history(session_id: str):
    """セッションの会話履歴ファイルを削除する."""
    try:
        memory.clear_session(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return Response(status_code=204)


@router.get("/memory")
def get_memory():
    """長期記憶（セッション横断の知識）の一覧を返す."""
    entries = memory.load_long_term()
    return {"count": len(entries), "entries": entries}


@router.delete("/memory/{entry_id}", status_code=204)
def delete_memory(entry_id: str):
    if not memory.delete_long_term(entry_id):
        raise HTTPException(status_code=404, detail="指定された記憶が見つかりません。")
    return Response(status_code=204)
