# 버추얼 아이돌 챗봇 최종 API 명세

[요청과 응답 예시 보기](api-spec.html)

## 공통 규칙

- 기본 주소는 `http://127.0.0.1:8000`이며 요청과 응답 본문은 JSON이다. 선택 표시가 없는 요청 값은 필수다.
- 번호는 양의 정수이며 시각은 한국 표준시(KST)를 사용한다. 목록에 결과가 없으면 `200`과 빈 배열 `[]`을 반환한다.
- 로그인 회원, 팬, 매니저는 요청 헤더에 `Authorization: Bearer {토큰}`을 넣는다. 토큰은 발급 후 **1시간** 동안 유효하며 만료되면 `401`을 반환한다. 다시 로그인해 새 토큰을 받는다.
- 역할은 팬(`fan`)과 매니저(`manager`)로 구분한다. 대화와 메모는 토큰으로 확인한 팬과 선택한 아이돌별로 구분한다. 메모 삭제 시 소유자도 확인한다.
- 오류 응답은 `{"detail":"아이돌을 찾을 수 없습니다."}`처럼 이유를 문자열로 반환한다. 성공·오류 응답 모두 비밀번호를 포함하지 않는다.
- 사진 주소는 브라우저에서 열 수 있는 URL이다. 대화에서는 사진 주소를 답변과 분리하고 사진이 없으면 `photo_url`에 `null`을 반환한다.

## 아이돌 `app/api/idols.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/idols` | 아이돌 목록 보기 | 누구나 | 없음 | 번호순 목록 · `idol_number`, `name`, `image_url` | 200 조회 성공. 등록된 아이돌이 없으면 [] |
| GET | `/idols/{idol_number}` | 프로필과 사진 주소 보기 | 누구나 | 경로 `idol_number` | `idol_number`, `name`, `age`, `personality`, `speaking_style`, `world`, `look`, `likes`(문자열 배열), `catchphrase`, `image_url` | 200 프로필 조회 성공<br>404 없는 아이돌 번호<br>422 번호가 양의 정수가 아님 |

## 일정 `app/api/schedules.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/schedules` | 아이돌과 월로 일정 찾기 | 누구나 | 선택 쿼리 `idol_number`, `month`(유효한 `YYYY-MM`). 둘 다 생략하면 전체, 함께 지정하면 두 조건 모두 적용 | 시작 시각순 목록 · `schedule_number`, `idol_number`, `idol_name`, `title`, `kind`, `starts_at`(한국 시각 `YYYY-MM-DDTHH:mm`) | 200 시작 시각순 조회. 일치하는 일정이 없으면 []<br>404 없는 아이돌 번호<br>422 잘못된 번호 또는 연월 (예: 1월, 2027-13) |

## 회원 `app/api/auth.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/auth/signup` | 팬으로 가입하기 | 누구나 | 본문 문자열 3개<br>`login_id`(영문 소문자와 숫자만, 3~20자)<br>`password`(8~50자, 공백만 입력 불가)<br>`nickname`(1~20자, 공백만 입력 불가) | `login_id`, `nickname`, `role`(서버가 `fan`으로 지정) | 201 팬 계정 생성<br>409 이미 사용 중인 아이디<br>422 필수 값 누락, 문자열이 아닌 값, 허용 길이 위반, 아이디에 허용되지 않은 문자 사용 또는 공백만 입력 |
| POST | `/auth/login` | 로그인하고 토큰 받기 | 누구나 | 본문 `login_id`, `password`(문자열) | `access_token`(발급 후 1시간 유효), `token_type`(`bearer`) | 200 인증 성공 및 토큰 발급<br>401 아이디 또는 비밀번호 불일치<br>422 입력 누락, 빈 값 또는 잘못된 자료형 |
| GET | `/auth/me` | 내 닉네임과 역할 보기 | 로그인 회원 | 인증 헤더만 사용 | `nickname`, `role`(`fan` 또는 `manager`) | 200 현재 회원 조회 성공<br>401 토큰 누락, 잘못된 토큰 또는 만료 |

## 대화 `app/api/chats.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/chats/{idol_number}/messages` | 아이돌에게 말 보내기 | 팬 | 인증 헤더, 경로 `idol_number`, 본문 `message`(빈 문자열·공백만 입력 불가) | `reply`(답변 문자열), `photo_url`(URL 또는 `null`) | 200 답변 성공. 사진이 없으면 photo_url은 null<br>401 토큰 누락, 잘못된 토큰 또는 만료<br>403 매니저가 팬 전용 기능 요청<br>404 없는 아이돌 번호<br>422 번호 형식 오류 또는 메시지 누락, 비문자열, 빈 문자열, 공백뿐인 메시지 |
| GET | `/chats/{idol_number}/messages` | 지난 대화와 사진 보기 | 팬 | 인증 헤더, 경로 `idol_number` | 오래된 순 목록 · `sender`(`fan` 또는 `idol`), `message`, `photo_url`(URL 또는 `null`), `sent_at`(`YYYY-MM-DDTHH:mm:ss`) | 200 내 대화를 오래된 순으로 반환. 기록이 없으면 []<br>401 토큰 누락, 잘못된 토큰 또는 만료<br>403 매니저가 팬 전용 기능 요청<br>404 없는 아이돌 번호<br>422 번호가 양의 정수가 아님 |
| POST | `/chats/{idol_number}/messages/stream` | 아이돌의 답을 실시간으로 받기 | 팬 | 인증 헤더, 경로 `idol_number`, JSON 본문 `message`(공백 외 문자가 있는 문자열) | 200 `text/event-stream`으로 SSE 이벤트 전송 | 200 검증 성공 후 스트림 시작<br>401 토큰 누락, 잘못된 토큰 또는 만료<br>403 매니저가 팬 전용 실시간 대화를 요청함<br>404 없는 아이돌 번호<br>422 `idol_number`가 양의 정수가 아니거나 메시지 누락, 비문자열, 빈 문자열 또는 공백뿐인 메시지 |

### 실시간 대화 요청과 SSE 이벤트

~~~http
POST /chats/4/messages/stream
Authorization: Bearer {토큰}
Content-Type: application/json
Accept: text/event-stream

{"message":"연습실에서 기타 치는 사진 보여 줘!"}
~~~

서버는 스트림을 시작하기 전에 요청을 검증한다. 401, 403, 404, 422인 경우 이벤트를 보내지 않고 공통 JSON 오류 응답을 반환한다. 이 API의 성공 응답은 공통 JSON 응답 형식의 예외로, 각 SSE 이벤트의 `data`에 JSON을 담는다.

| 이름 (`event`) | 내용 (`data`) | 보내는 때 |
|---|---|---|
| `status` | 현재 작업을 안내하는 문자열. 예시 `{"message":"사진을 그리고 있습니다"}` | 도구를 시작할 때마다 보낸다. 사진은 그리기 직전에 안내하며, 도구를 쓰지 않으면 생략한다. |
| `text_delta` | 새 답변 조각. 예시 `{"text":" 어때?"}` | 글이 나올 때마다 새 조각만 보낸다. 화면은 안내를 지우고 앞뒤 공백을 유지해 답변을 이어 붙인다. |
| `done` | 사진이 있으면 `{"photo_url":"http://127.0.0.1:8000/photos/example.png"}`, 없으면 `{"photo_url":null}` | 답변을 모두 보낸 뒤 마지막에 한 번만 보낸다. |

각 이벤트는 빈 줄로 끝낸다. 마지막 `done`도 `data` 줄 뒤에 빈 줄을 보낸 다음 연결을 닫는다.

## 메모 `app/api/memos.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/memos` | 아이돌이 남긴 내 메모 보기 | 팬 | 인증 헤더, 필수 쿼리 `idol_number` | 내 메모 목록 · `memo_number`, `idol_number`, `content` | 200 내 메모 조회 성공. 메모가 없으면 []<br>401 토큰 누락, 잘못된 토큰 또는 만료<br>403 매니저가 팬 전용 기능 요청<br>404 없는 아이돌 번호<br>422 idol_number 누락 또는 양의 정수가 아님 |
| DELETE | `/memos/{memo_number}` | 내 메모 지우기 | 팬 | 인증 헤더, 경로 `memo_number` | 본문 없음 | 204 삭제 성공. 응답 본문 없음<br>401 토큰 누락, 잘못된 토큰 또는 만료<br>403 매니저가 팬 전용 기능 요청<br>404 없는 메모 또는 다른 팬의 메모<br>422 번호가 양의 정수가 아님 |

## 매니저 `app/api/manager.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/manager/schedules` | 아이돌 일정 등록하기 | 매니저 | 인증 헤더, 본문 `idol_number`, `title`과 `kind`(빈칸이 아닌 문자열), `starts_at`(한국 시각 `YYYY-MM-DDTHH:mm`) | 서버가 번호를 부여하고 아이돌 이름을 조회해 반환 · `schedule_number`, `idol_number`, `idol_name`, `title`, `kind`, `starts_at` | 201 일정 생성<br>401 토큰 누락, 잘못된 토큰 또는 만료<br>403 팬이 일정 등록 요청<br>404 없는 아이돌 번호<br>409 같은 아이돌에게 같은 시작 시각의 일정이 이미 있음<br>422 필수 값 누락, 빈 값, 번호 오류 또는 유효하지 않은 날짜·시각 (예: 내일) |
