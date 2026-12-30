from html import escape

import api_client as api
import streamlit as st
import styles as ui

state = st.session_state
wait_lines = {
    1: "잠깐만 기다려 줘. 예쁘게 담아 볼게, 응!",
    2: "제일 귀여운 포즈 찾고 있어!!",
    3: "사진 요청을 확인했습니다. 잠시 기다려 주세요.",
    4: "기다려 봐. 멋지게 찍어 줄게.",
}


def bubble(row, writing=False):
    mine = row["sender"] == "fan"
    avatar = "" if mine else f'<img class="avatar" alt="" src="{escape(idol["image_url"])}">'
    who = "나" if mine else escape(idol["name"])
    image = row.get("photo_url")
    photo = f'<img class="received" src="{escape(image)}" alt="{who}의 사진을 불러오지 못했어요.">' if image else ""
    cursor = '<span class="typing"></span>' if writing else ""
    return (
        f'<div class="line {"me" if mine else ""}">{avatar}<div class="bubble">'
        f"<label>{who}</label><time>{row['sent_at'][11:16]}</time>"
        f"<p>{escape(row['message'])}{cursor}</p>{photo}</div></div>"
    )


def show_status(notice, events):
    """다음 이벤트를 기다리는 동안 서버가 알려 준 작업을 표시한다."""
    with status_slot.container():
        if "사진" in notice:
            ui.photo_wait(idol, wait_lines.get(number, "잠깐만 기다려 줘."))
        st.caption(notice)
        with st.spinner("경과 시간", show_time=True):
            return next(events)


def show_stream(message):
    events = api.stream_message(state.token, number, message)
    row = {"sender": "idol", "message": "", "sent_at": ""}
    status_slot.caption("답변을 기다리고 있어요…")
    event, value = next(events)
    while event != "done":
        if event == "status":
            event, value = show_status(value, events)
        else:
            status_slot.empty()
            row["message"] += value
            reply_slot.html(bubble(row, writing=True))
            event, value = next(events)
    status_slot.empty()
    reply_slot.html(bubble(row))
    if value:
        photo_slot.html(f'<img class="received" src="{escape(value)}" alt="사진을 불러오지 못했어요.">')


def queue(message):
    if message.strip() and not state.get("pending"):
        state.pending = message.strip()


def submit():
    queue(state.composer)


def delete(number):
    api.delete_memo(state.token, number)
    state.pop("confirm", None)


def show_memos():
    ui.section("나에 대한 메모", "memo")
    rows = api.get_memos(state.token, number)
    if not rows:
        st.caption("아직 기억한 내용이 없어요.")
    for row in rows:
        idx = row["memo_number"]
        text, button = st.columns([5, 1], vertical_alignment="center")
        text.text(row["content"])
        if button.button("삭제", key=f"delete{idx}", type="tertiary", disabled=busy):
            state.confirm = idx
        if state.get("confirm") == idx:
            st.caption("메모를 지워도 최근 대화에 남은 내용은 기억할 수 있어요.")
            with st.container(horizontal=True):
                if st.button("삭제 확인", key=f"yes{idx}", type="primary", disabled=busy):
                    delete(idx)
                    st.rerun()
                if st.button("취소", key=f"no{idx}", disabled=busy):
                    state.pop("confirm")
                    st.rerun()


idols = api.get_idols()
if not idols:
    st.info("등록된 아이돌이 없어요.")
    st.stop()
busy = bool(state.get("pending"))
profile, room, side = st.columns([22, 51, 27], gap="medium")
with profile.container(border=True, key="profile"):
    st.html('<div class="eyebrow">MY IDOL</div>')
    number = st.selectbox(
        "아이돌 선택",
        list(idols),
        index=ui.default_index(idols),
        format_func=lambda n: idols[n]["name"],
        key="idol",
        label_visibility="collapsed",
        disabled=busy,
    )
    idol = api.get_idol(number)
    accent = ui.COLORS.get(number, "#ff5260")
    st.html(f"<style>:root{{--glow:{accent}}}</style>")
    ui.portrait(idol)
    tags = "".join(f"<span>{escape(item)}</span>" for item in idol["likes"])
    st.html(
        f'<div class="bio"><b>{escape(idol["name"])}</b>　<em>{idol["age"]}세</em>'
        f'<br>{escape(idol["world"])}</div><div class="tags">{tags}</div>'
        f'<div class="quote">“{escape(idol["catchphrase"])}”</div>'
    )

with side:
    with st.container(border=True, key="calendar"):
        ui.section("일정", "calendar")
        ui.calendar(number, disabled=busy)
    with st.container(border=True, key="memory"):
        show_memos()

with room.container(border=True, key="room"):
    ui.section(f"{idol['name']}와의 대화" if number in (1, 2) else f"{idol['name']}과의 대화", "chat")
    messages = api.get_messages(state.token, number)
    with st.container(height=575, border=False, autoscroll=True, key="thread"):
        if not messages and not busy:
            with st.container(key="welcome"):
                st.subheader(f"{idol['name']}에게 첫 메시지를 보내 보세요")
                for question in ["다음 라이브 언제야?", "오늘 뭐 하고 있어?", "연습실 사진 보내 줘"]:
                    st.button(question, on_click=queue, args=(question,), width="stretch")
        if messages:
            st.html("".join(bubble(row) for row in messages))
        if busy:
            st.html(bubble({"sender": "fan", "message": state.pending, "sent_at": ""}))
            status_slot = st.empty()
            reply_slot = st.empty()
            photo_slot = st.empty()
        if error := state.pop("stream_error", None):
            st.warning(error)
    st.caption("사진은 모든 아이돌을 합해 하루 최대 3장까지 받을 수 있어요. (한국 시각 기준)")
    st.chat_input(f"{idol['name']}에게 메시지 보내기", key="composer", disabled=busy, on_submit=submit)
    if busy:
        message = state.pop("pending")
        try:
            show_stream(message)
        except api.ApiError as exc:
            if exc.status == 401:
                raise
            state.stream_error = str(exc)
        st.rerun()
