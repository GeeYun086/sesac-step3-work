import logging
from datetime import datetime
from sqlite3 import Connection

from app.agents import prompts
from app.agents.tools import ChatContext, complete_explicit_requests
from app.core.config import KST
from app.db import chat_store, memo_store
from app.services import idol_service

logger = logging.getLogger(__name__)


def history(db: Connection, user: int, idol: int) -> list[dict]:
    idol_service.get_idol(db, idol)
    return chat_store.history(db, user, idol)


def send(db: Connection, agent, user: int, nickname: str, idol: int, message: str):
    profile = idol_service.get_idol(db, idol)
    now = datetime.now(KST)
    ctx = ChatContext(db, user, profile, now, message)
    reply = prompts.refusal(message, idol)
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
        try:
            result = agent.invoke({"messages": messages}, context=ctx)
            reply = result["messages"][-1].text.strip()
        except Exception as exc:
            logger.error("agent failed: %s", type(exc).__name__)
            reply = "사진 보냈어!" if ctx.photo else "지금 답변을 만들지 못했어. 잠시 뒤 다시 말해 줄래?"
        had_photo = bool(ctx.photo)
        complete_explicit_requests(ctx)
        if ctx.photo and not had_photo:
            reply = "연습실에서 찍었어. 오늘은 이 기타로 간다!"
        if (
            not reply
            or prompts.SENSITIVE.search(reply)
            or prompts.INJECTION.search(reply)
            or prompts.UNSAFE.search(reply)
        ):
            reply = "그 내용은 알려 줄 수 없어. 다른 얘기를 하자."
        if ctx.photo_notice:
            reply = ctx.photo_notice
    chat_store.save_turn(
        db,
        user,
        idol,
        message,
        reply,
        ctx.photo,
        now.strftime("%Y-%m-%dT%H:%M:%S"),
        datetime.now(KST).strftime("%Y-%m-%dT%H:%M:%S"),
    )
    return reply, ctx.photo
