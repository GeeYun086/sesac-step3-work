from typing import Annotated

from fastapi import APIRouter, Path, Request

from app.api.deps import ConnectionDep, FanDep
from app.api.schemas import ChatMessage, ChatRequest, ChatResponse, errors
from app.core.deps import AgentDep
from app.services import chat_service

router = APIRouter(prefix="/chats", tags=["대화"], responses=errors(401, 403, 404, 422))
IdolNumber = Annotated[int, Path(gt=0)]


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
