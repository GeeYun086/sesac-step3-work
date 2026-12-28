from pydantic import BaseModel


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
