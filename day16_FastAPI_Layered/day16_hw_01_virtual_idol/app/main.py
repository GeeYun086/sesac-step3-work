import logging
from contextlib import asynccontextmanager, closing

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api import auth, chats, idols, manager, memos, schedules
from app.core.config import PHOTO_DIR, PROFILE_DIR
from app.db.connection import open_connection
from app.db.init_db import init_db
from app.services.auth_service import ensure_manager
from app.services.idol_service import IdolNotFound

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    with closing(open_connection()) as db:
        ensure_manager(db)
    yield


app = FastAPI(title="버추얼 아이돌 챗봇", lifespan=lifespan)
app.include_router(idols.router)
app.include_router(schedules.router)
app.include_router(auth.router)
app.include_router(memos.router)
app.include_router(manager.router)
app.include_router(chats.router)
PHOTO_DIR.mkdir(exist_ok=True)
app.mount("/photos", StaticFiles(directory=PHOTO_DIR), name="photos")
app.mount("/profiles", StaticFiles(directory=PROFILE_DIR), name="profiles")


@app.exception_handler(IdolNotFound)
async def idol_not_found(request: Request, exc: IdolNotFound):
    return JSONResponse(status_code=404, content={"detail": "아이돌을 찾을 수 없습니다."})


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError):
    field = exc.errors()[0]["loc"][-1]
    messages = {
        "idol_number": "아이돌 번호는 양의 정수여야 합니다.",
        "starts_at": "유효한 시각을 YYYY-MM-DDTHH:mm 형식으로 입력해야 합니다.",
        "login_id": "아이디를 확인해 주세요.",
        "month": "유효한 연월을 YYYY-MM 형식으로 입력해야 합니다.",
    }
    detail = messages.get(field, "요청 값을 확인해 주세요.")
    return JSONResponse(status_code=422, content={"detail": detail})
