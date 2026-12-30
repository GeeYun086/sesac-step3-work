from fastapi import APIRouter, HTTPException

from app.api.deps import ConnectionDep, UserDep
from app.api.schemas import (
    CurrentUser, LoginRequest, SignupRequest, SignupResponse, TokenResponse, errors,
)
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["회원"])


@router.post("/signup", status_code=201, responses=errors(409, 422), summary="팬으로 가입하기")
def signup(body: SignupRequest, db: ConnectionDep) -> SignupResponse:
    if not auth_service.signup(db, body.login_id, body.password, body.nickname):
        raise HTTPException(409, "이미 사용 중인 아이디입니다.")
    return SignupResponse(login_id=body.login_id, nickname=body.nickname, role="fan")


@router.post("/login", responses=errors(401, 422), summary="로그인하고 토큰 받기")
def login(body: LoginRequest, db: ConnectionDep) -> TokenResponse:
    token = auth_service.login(db, body.login_id, body.password)
    if token is None:
        raise HTTPException(401, "아이디 또는 비밀번호가 올바르지 않습니다.")
    return TokenResponse(access_token=token)


@router.get("/me", responses=errors(401), summary="내 닉네임과 역할 보기")
def me(user: UserDep) -> CurrentUser:
    return CurrentUser(nickname=user["nickname"], role=user["role"])
