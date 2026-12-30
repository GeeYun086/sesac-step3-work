from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import ConnectionDep, require_manager
from app.api.schemas import Schedule, ScheduleCreate, errors
from app.services import schedule_service

router = APIRouter(prefix="/manager", tags=["매니저"], dependencies=[Depends(require_manager)])


@router.post("/schedules", status_code=201, responses=errors(401, 403, 404, 409, 422),
             summary="아이돌 일정 등록하기")
def create_schedule(body: ScheduleCreate, db: ConnectionDep) -> Schedule:
    schedule = schedule_service.create_schedule(db, **body.model_dump())
    if schedule is None:
        raise HTTPException(409, "같은 시각에 이미 등록된 일정이 있습니다.")
    return Schedule(**schedule)
