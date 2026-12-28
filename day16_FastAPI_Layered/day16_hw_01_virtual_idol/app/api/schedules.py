from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from app.api.deps import ConnectionDep
from app.api.schemas import IDOL_ERRORS, Schedule
from app.services import schedule_service

router = APIRouter(prefix="/schedules", tags=["일정"])


@router.get("", summary="아이돌과 월로 일정 찾기", responses=IDOL_ERRORS)
def read_schedules(
    db: ConnectionDep,
    idol_number: Annotated[int | None, Query(gt=0)] = None,
    month: Annotated[str | None, Query(
        pattern=r"^[0-9]{4}-(0[1-9]|1[0-2])$", description="조회 연월 (YYYY-MM)"
    )] = None,
) -> list[Schedule]:
    if month and month.startswith("0000-"):
        raise HTTPException(status_code=422, detail="유효한 연월을 입력해야 합니다.")
    return [Schedule(**row) for row in schedule_service.list_schedules(db, idol_number, month)]
