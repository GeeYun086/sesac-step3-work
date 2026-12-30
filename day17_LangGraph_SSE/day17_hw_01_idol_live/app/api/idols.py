from typing import Annotated

from fastapi import APIRouter, Path, Request

from app.api.deps import ConnectionDep
from app.api.schemas import IDOL_ERRORS, IdolProfile, IdolSummary
from app.services import idol_service

router = APIRouter(prefix="/idols", tags=["아이돌"])


def with_image_url(request: Request, idol: dict) -> dict:
    url = request.url_for("profiles", path=idol["image"])
    return {**idol, "image_url": str(url)}


@router.get("", summary="아이돌 목록 보기")
def read_idols(request: Request, db: ConnectionDep) -> list[IdolSummary]:
    return [IdolSummary(**with_image_url(request, idol)) for idol in idol_service.list_idols(db)]


@router.get("/{idol_number}", summary="프로필과 사진 주소 보기", responses=IDOL_ERRORS)
def read_idol(
    request: Request, db: ConnectionDep, idol_number: Annotated[int, Path(gt=0)]
) -> IdolProfile:
    idol = idol_service.get_idol(db, idol_number)
    return IdolProfile(**with_image_url(request, idol))
