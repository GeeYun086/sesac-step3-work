import json
import logging
import re
from _thread import LockType
from dataclasses import dataclass, field
from datetime import datetime
from sqlite3 import Connection
from threading import Lock

from langchain.tools import ToolRuntime, tool

from app.agents import photo_generator, prompts
from app.core.config import KST
from app.db import memo_store, photo_store, schedule_store

logger = logging.getLogger(__name__)


@dataclass
class ChatContext:
    db: Connection
    user: int
    idol: dict
    now: datetime
    question: str
    photo: str | None = None
    photo_notice: str | None = None
    # 한 요청의 도구가 병렬로 불려도 DB 연결은 동시에 사용하지 않습니다.
    remembered: bool = False
    lock: LockType = field(default_factory=Lock)


@tool
def find_schedule(runtime: ToolRuntime[ChatContext], kind: str = "") -> str:
    """지금 이후 일정을 조회한다. kind는 라이브 방송, 팬미팅, 신곡 공개 등. 전체는 빈 문자열."""
    ctx = runtime.context
    if "라이브" in ctx.question or kind == "라이브":
        kind = "라이브 방송"
    with ctx.lock:
        rows = schedule_store.upcoming(
            ctx.db, ctx.idol["idol_number"], ctx.now.strftime("%Y-%m-%dT%H:%M"), kind or None
        )
    logger.info("find_schedule count=%d", len(rows))
    return json.dumps(rows, ensure_ascii=False) if rows else "등록된 일정 없음"


@tool
def remember_fan(content: str, runtime: ToolRuntime[ChatContext]) -> str:
    """이번 메시지에서 팬이 직접 말한 새 근황이나 취향을 짧은 한 문장으로 저장한다."""
    return save_memory(runtime.context, content)


def save_memory(ctx: ChatContext, content: str) -> str:
    content = content.strip()
    if (
        not content
        or len(content) > 250
        or prompts.refusal(content, ctx.idol["idol_number"])
        or re.search(r"기억나|기억해\?|뭐 한다고|저장하지|기억하지", ctx.question)
    ):
        logger.info("remember_fan rejected")
        return "저장하지 않음"
    with ctx.lock:
        if ctx.remembered:
            return "이미 저장한 메모"
        memo_store.remember(ctx.db, ctx.user, ctx.idol["idol_number"], content)
        ctx.remembered = True
    logger.info("remember_fan saved")
    return "메모 저장 완료"


@tool
def send_photo(location: str, action: str, runtime: ToolRuntime[ChatContext]) -> str:
    """요청한 사진을 보낸다. location은 연습실, 무대, 라디오 방송국, 녹음실, 공원, 카페, 해변, 스튜디오 중 하나.
    action은 일렉기타 연주, 노래하기, 춤 연습, 라디오 진행, 산책, 손 흔들기, 셀카, 미소 짓기 중 하나."""
    return make_photo(runtime.context, location, action)


def wants_photo(question: str) -> bool:
    return bool(
        re.search(r"사진|그려|셀카|이미지", question)
        and re.search(r"보내|보여|그려|만들|부탁|줘|찍어", question)
        and not re.search(r"말아|지\s*마|필요\s*없|싫어|원하지", question)
    )


def make_photo(ctx: ChatContext, location: str, action: str) -> str:
    logger.info("send_photo requested")
    if "기타" in ctx.question and "연습실" in ctx.question:
        location, action = "연습실", "일렉기타 연주"
    if not wants_photo(ctx.question):
        return "명시적인 사진 요청 없음"
    if location not in photo_generator.LOCATIONS or action not in photo_generator.ACTIONS:
        ctx.photo_notice = "그 장면은 어려워. 무대 사진은 어때?"
        return ctx.photo_notice
    with ctx.lock:
        number = photo_store.reserve(ctx.db, ctx.user, ctx.idol["idol_number"], datetime.now(KST))
    if number is None:
        logger.info("send_photo quota exceeded")
        ctx.photo_notice = "오늘 사진은 세 장 다 보냈어. 내일 또 부탁해 줘!"
        return ctx.photo_notice
    try:
        ctx.photo = photo_generator.generate(ctx.idol, location, action)
    except Exception as exc:
        logger.warning("send_photo failed: %s", type(exc).__name__)
        ctx.photo_notice = "지금은 사진을 못 보냈어. 잠시 후 다시 부탁해 줘."
    finally:
        with ctx.lock:
            photo_store.finish(ctx.db, number, ctx.photo)
    if ctx.photo:
        logger.info("send_photo success")
    return ctx.photo_notice or "사진 생성 완료. 주소는 서버가 전달함"


def complete_explicit_requests(ctx: ChatContext) -> None:
    """모델이 명시적인 근황이나 사진 요청을 지나친 경우 같은 도구 로직을 한 번만 사용합니다."""
    q = ctx.question.strip()
    if not ctx.remembered and not re.search(r"[?？]|기억나|했는지|너는|너도|저장하지|기억하지", q):
        if re.search(r"면접\s*(봐|보|예정|있)|시험\s*(봐|보|예정|있)|배우고 있|좋아해|키우고 있", q):
            logger.info("remember_fan fallback")
            save_memory(ctx, q)
    if not ctx.photo and not ctx.photo_notice and "연습실" in q and "기타" in q and wants_photo(q):
        logger.info("send_photo fallback")
        make_photo(ctx, "연습실", "일렉기타 연주")
