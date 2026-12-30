from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class IdolSummary(BaseModel):
    idol_number: int
    name: str
    image_url: str


class IdolProfile(IdolSummary):
    age: int
    personality: str
    speaking_style: str
    world: str
    look: str
    likes: list[str]
    catchphrase: str


class Schedule(BaseModel):
    schedule_number: int
    idol_number: int
    idol_name: str
    title: str
    kind: str
    starts_at: str


class ErrorResponse(BaseModel):
    detail: str


IDOL_ERRORS = {
    404: {"model": ErrorResponse, "description": "존재하지 않는 아이돌"},
    422: {"model": ErrorResponse, "description": "잘못된 요청 값"},
}


class SignupRequest(BaseModel):
    login_id: str = Field(pattern=r"^[a-z0-9]{3,20}$")
    password: str = Field(min_length=8, max_length=50, pattern=r"\S")
    nickname: str = Field(min_length=1, max_length=20, pattern=r"\S")


class LoginRequest(BaseModel):
    login_id: str = Field(pattern=r"\S")
    password: str = Field(pattern=r"\S")


class CurrentUser(BaseModel):
    nickname: str
    role: Literal["fan", "manager"]


class SignupResponse(CurrentUser):
    login_id: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class Memo(BaseModel):
    memo_number: int
    idol_number: int
    content: str


class ScheduleCreate(BaseModel):
    idol_number: int = Field(strict=True, gt=0)
    title: str = Field(pattern=r"\S")
    kind: str = Field(pattern=r"\S")
    starts_at: str = Field(pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}$")

    @field_validator("starts_at")
    @classmethod
    def valid_time(cls, value: str) -> str:
        datetime.strptime(value, "%Y-%m-%dT%H:%M")
        return value


def errors(*codes: int) -> dict:
    return {code: {"model": ErrorResponse} for code in codes}


class ChatRequest(BaseModel):
    message: str = Field(pattern=r"\S")


class ChatResponse(BaseModel):
    reply: str
    photo_url: str | None


class ChatMessage(BaseModel):
    sender: Literal["fan", "idol"]
    message: str
    photo_url: str | None
    sent_at: str
