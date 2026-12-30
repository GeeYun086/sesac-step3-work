"""화면에서 FastAPI로 보내는 요청. 인증 정보는 세션별로 전달한다."""

import json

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
    return read_json(response)


def read_json(response):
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


def parse_sse(lines):
    """빈 줄에서만 이벤트를 완성하고 주석과 연결 유지 신호는 건너뛴다."""
    fields = {"status": "message", "text_delta": "text", "done": "photo_url"}
    event, data = "", []
    for line in lines:
        if line:
            name, _, value = line.partition(":")
            if name == "event":
                event = value.removeprefix(" ")
            elif name == "data":
                data.append(value.removeprefix(" "))
            continue
        if data and event in fields:
            try:
                value = json.loads("\n".join(data))[fields[event]]
            except (ValueError, TypeError, KeyError):
                raise ApiError("대화 이벤트를 읽을 수 없어요. 지난 대화를 확인해 주세요.") from None
            if not isinstance(value, str) and not (event == "done" and value is None):
                raise ApiError("대화 이벤트의 값이 올바르지 않아요.")
            yield event, value
            if event == "done":
                return
        event, data = "", []
    raise ApiError("답변이 끝나기 전에 연결이 끊겼어요. 다시 보내기 전에 지난 대화를 확인해 주세요.")


def stream_message(token, number, message):
    headers = {"Authorization": f"Bearer {token}", "Accept": "text/event-stream"}
    try:
        with httpx.stream(
            "POST",
            f"{BASE}/chats/{number}/messages/stream",
            headers=headers,
            json={"message": message},
            timeout=httpx.Timeout(360, connect=10),
            trust_env=False,
        ) as response:
            if response.is_error:
                response.read()
                read_json(response)
            if response.headers.get("content-type", "").split(";")[0] != "text/event-stream":
                raise ApiError("실시간 대화 응답 형식을 확인해 주세요.")
            yield from parse_sse(response.iter_lines())
    except httpx.TimeoutException:
        raise ApiError("응답 시간이 길어지고 있어요. 다시 보내기 전에 기록을 확인해 주세요.") from None
    except httpx.HTTPError:
        raise ApiError("서버 연결이 끊겼어요. 다시 보내기 전에 기록을 확인해 주세요.") from None


def get_memos(token, number):
    return request("GET", "/memos", token, params={"idol_number": number})


def delete_memo(token, number):
    request("DELETE", f"/memos/{number}", token)


def create_schedule(token, number, title, kind, starts_at):
    return request(
        "POST", "/manager/schedules", token, body=dict(idol_number=number, title=title, kind=kind, starts_at=starts_at)
    )
