from collections.abc import Iterator

from fastapi import APIRouter, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent

from app.api.deps import ChatIdolDep, ConnectionDep, FanDep, IdolNumber
from app.api.schemas import ChatMessage, ChatRequest, ChatResponse, errors
from app.core.deps import AgentDep
from app.services import chat_service

router = APIRouter(prefix="/chats", tags=["대화"], responses=errors(401, 403, 404, 422))


def photo_url(request: Request, path: str | None) -> str | None:
    return str(request.url_for("photos", path=path)) if path else None


@router.post("/{idol_number}/messages", summary="아이돌에게 말 보내기")
def send_message(
    request: Request, idol_number: IdolNumber, body: ChatRequest, fan: FanDep, db: ConnectionDep, agent: AgentDep
) -> ChatResponse:
    reply, photo = chat_service.send(db, agent, fan["user_number"], fan["nickname"], idol_number, body.message)
    return ChatResponse(reply=reply, photo_url=photo_url(request, photo))


@router.get("/{idol_number}/messages", summary="지난 대화와 사진 보기")
def messages(request: Request, idol_number: IdolNumber, fan: FanDep, db: ConnectionDep) -> list[ChatMessage]:
    rows = chat_service.history(db, fan["user_number"], idol_number)
    return [ChatMessage(photo_url=photo_url(request, row.pop("photo_path")), **row) for row in rows]


@router.post(
    "/{idol_number}/messages/stream",
    response_class=EventSourceResponse,
    summary="아이돌의 답을 실시간으로 받기",
)
def stream_message(
    request: Request, body: ChatRequest, fan: FanDep, idol: ChatIdolDep, db: ConnectionDep, agent: AgentDep
) -> Iterator[ServerSentEvent]:
    events = chat_service.stream_chat(db, agent, fan["user_number"], fan["nickname"], idol, body.message)
    for event, value in events:
        if event == "done":
            data = {"photo_url": photo_url(request, value)}
        elif event == "status":
            data = {"message": value}
        else:
            data = {"text": value}
        yield ServerSentEvent(event=event, data=data)
