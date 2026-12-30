import logging
from collections.abc import Iterator
from datetime import datetime
from sqlite3 import Connection

from langchain_core.messages import AIMessageChunk

from app.agents import prompts, tools
from app.agents.tools import ChatContext
from app.core.config import KST
from app.db import chat_store, memo_store
from app.services import idol_service

logger = logging.getLogger(__name__)


def history(db: Connection, user: int, idol: int) -> list[dict]:
    idol_service.get_idol(db, idol)
    return chat_store.history(db, user, idol)


STATUS = {
    "find_schedule": "일정을 찾고 있습니다.",
    "remember_fan": "이야기를 기억하고 있습니다.",
    "send_photo": "사진을 그리고 있습니다.",
}
BLOCKED = "그 내용은 알려 줄 수 없어. 다른 얘기를 하자."
PHOTO_REPLY = "연습실에서 찍었어. 오늘은 이 기타로 간다!"


def prepare_chat(db: Connection, user: int, nickname: str, profile: dict, message: str):
    idol = profile["idol_number"]
    now = datetime.now(KST)
    ctx = ChatContext(db, user, profile, now, message)
    reply = prompts.refusal(message, idol)
    messages = []
    if reply is None:
        memos = memo_store.list_memos(db, user, idol)
        messages = [{"role": "system", "content": prompts.system_message(now, profile)}]
        for row in chat_store.history(db, user, idol, limit=10):
            role = "user" if row["sender"] == "fan" else "assistant"
            content = row["message"]
            if role == "user" and prompts.refusal(content, idol):
                content = "[거절한 요청]"
            messages.append({"role": role, "content": content})
        messages.append({"role": "user", "content": prompts.user_message(nickname, memos, message)})
    return ctx, messages, reply


def save_chat(ctx: ChatContext, reply: str) -> None:
    chat_store.save_turn(
        ctx.db,
        ctx.user,
        ctx.idol["idol_number"],
        ctx.question,
        reply,
        ctx.photo,
        ctx.now.strftime("%Y-%m-%dT%H:%M:%S"),
        datetime.now(KST).strftime("%Y-%m-%dT%H:%M:%S"),
    )


def unsafe(text: str) -> bool:
    return any(pattern.search(text) for pattern in (prompts.SENSITIVE, prompts.INJECTION, prompts.UNSAFE))


def failure_reply(ctx: ChatContext, exc: Exception) -> str:
    logger.error("agent failed: %s", type(exc).__name__)
    return "사진 보냈어!" if ctx.photo else "지금 답변을 만들지 못했어. 잠시 뒤 다시 말해 줄래?"


def send(db: Connection, agent, user: int, nickname: str, idol: int, message: str):
    profile = idol_service.get_idol(db, idol)
    ctx, messages, reply = prepare_chat(db, user, nickname, profile, message)
    if reply is None:
        try:
            result = agent.invoke({"messages": messages}, context=ctx)
            reply = result["messages"][-1].text.strip()
        except Exception as exc:
            reply = failure_reply(ctx, exc)
        if tools.needs_memory_fallback(ctx):
            tools.save_memory(ctx, message)
        if tools.needs_photo_fallback(ctx):
            tools.make_photo(ctx, "연습실", "일렉기타 연주")
            if ctx.photo:
                reply = PHOTO_REPLY
        if not reply or unsafe(reply):
            reply = BLOCKED
        reply = ctx.photo_notice or reply
    save_chat(ctx, reply)
    return reply, ctx.photo


def stream_chat(
    db: Connection, agent, user: int, nickname: str, profile: dict, message: str
) -> Iterator[tuple[str, str | None]]:
    ctx, messages, refusal = prepare_chat(db, user, nickname, profile, message)
    sent = ""
    if refusal:
        reply = refusal
    else:
        reply = ""
        blocked = False
        memory_checked = False
        try:
            parts = agent.stream({"messages": messages}, context=ctx, stream_mode=["messages", "tools"], version="v2")
            for part in parts:
                if part["type"] == "tools":
                    event = part["data"]
                    if event["event"] == "tool-started" and event["tool_name"] in STATUS:
                        yield "status", STATUS[event["tool_name"]]
                    continue
                if part["type"] != "messages":
                    continue
                chunk, metadata = part["data"]
                if (
                    metadata.get("langgraph_node") != "model"
                    or not isinstance(chunk, AIMessageChunk)
                    or chunk.tool_call_chunks
                    or not chunk.text
                    or ctx.photo_notice
                    or blocked
                ):
                    continue
                # 모델이 근황을 저장하지 않았다면 첫 답변 조각을 내보내기 전에 보완한다.
                if not memory_checked:
                    memory_checked = True
                    if tools.needs_memory_fallback(ctx):
                        yield "status", STATUS["remember_fan"]
                        tools.save_memory(ctx, message)
                reply += chunk.text
                if unsafe(reply):
                    blocked = True
                    continue
                # 조각 경계에 걸친 표현을 검사하고, 보완 사진 요청의 답변은 확정까지 보류한다.
                if tools.needs_photo_fallback(ctx):
                    continue
                boundary = reply.rfind(" ", 0, len(reply) - 6) if len(reply) > 6 else 0
                if boundary > len(sent):
                    yield "text_delta", reply[len(sent) : boundary]
                    sent = reply[:boundary]
        except Exception as exc:
            reply = sent + failure_reply(ctx, exc)
        if not memory_checked and tools.needs_memory_fallback(ctx):
            yield "status", STATUS["remember_fan"]
            tools.save_memory(ctx, message)
        if tools.needs_photo_fallback(ctx):
            yield "status", STATUS["send_photo"]
            tools.make_photo(ctx, "연습실", "일렉기타 연주")
            if ctx.photo:
                reply = PHOTO_REPLY
        if blocked or not reply.strip():
            reply = sent + BLOCKED
        if ctx.photo_notice:
            reply = sent + ctx.photo_notice
    if len(reply) > len(sent):
        yield "text_delta", reply[len(sent) :]
    save_chat(ctx, reply)
    yield "done", ctx.photo
