"""화면에서 FastAPI로 보내는 요청. 인증 정보는 세션별로 전달한다."""

import httpx

BASE = "http://127.0.0.1:8000"


class ApiError(Exception):
    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


def request(method, path, token=None, *, params=None, body=None, timeout=15):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        response = httpx.request(
            method, BASE + path, params=params, json=body, headers=headers, timeout=timeout, trust_env=False
        )
    except httpx.TimeoutException:
        raise ApiError("응답 시간이 길어지고 있어요. 다시 보내기 전에 기록을 확인해 주세요.") from None
    except httpx.HTTPError:
        raise ApiError("API 서버에 연결하지 못했어요. 서버 실행 상태를 확인해 주세요.") from None
    if response.status_code == 204:
        return None
    try:
        data = response.json()
    except ValueError:
        raise ApiError("서버의 응답을 읽을 수 없어요.") from None
    if response.is_error:
        raise ApiError(data.get("detail", "요청을 처리하지 못했어요."), response.status_code)
    return data


def signup(login_id, password, nickname):
    return request("POST", "/auth/signup", body=dict(login_id=login_id, password=password, nickname=nickname))


def login(login_id, password):
    return request("POST", "/auth/login", body=dict(login_id=login_id, password=password))["access_token"]


def get_me(token):
    return request("GET", "/auth/me", token)


def get_idols():
    return {item["idol_number"]: item for item in request("GET", "/idols")}


def get_idol(number):
    return request("GET", f"/idols/{number}")


def get_schedules(number, month):
    params = {"month": month}
    if number:
        params["idol_number"] = number
    return request("GET", "/schedules", params=params)


def get_messages(token, number):
    return request("GET", f"/chats/{number}/messages", token)


def send_message(token, number, message):
    return request("POST", f"/chats/{number}/messages", token, body={"message": message}, timeout=360)


def get_memos(token, number):
    return request("GET", "/memos", token, params={"idol_number": number})


def delete_memo(token, number):
    request("DELETE", f"/memos/{number}", token)


def create_schedule(token, number, title, kind, starts_at):
    return request(
        "POST", "/manager/schedules", token, body=dict(idol_number=number, title=title, kind=kind, starts_at=starts_at)
    )
