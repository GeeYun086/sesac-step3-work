from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, Response

from app.api.deps import ConnectionDep, FanDep
from app.api.schemas import Memo, errors
from app.services import memo_service

router = APIRouter(prefix="/memos", tags=["메모"], responses=errors(401, 403, 404, 422))


@router.get("", summary="아이돌이 남긴 내 메모 보기")
def read_memos(db: ConnectionDep, fan: FanDep, idol_number: Annotated[int, Query(gt=0)]) -> list[Memo]:
    rows = memo_service.list_memos(db, fan["user_number"], idol_number)
    return [Memo(**row) for row in rows]


@router.delete("/{memo_number}", status_code=204, summary="내 메모 지우기")
def delete_memo(db: ConnectionDep, fan: FanDep, memo_number: Annotated[int, Path(gt=0)]) -> Response:
    if not memo_service.delete_memo(db, fan["user_number"], memo_number):
        raise HTTPException(404, "메모를 찾을 수 없습니다.")
    return Response(status_code=204)
