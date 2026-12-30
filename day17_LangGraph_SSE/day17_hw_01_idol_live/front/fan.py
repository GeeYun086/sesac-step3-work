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


def bubble(row):
    mine = row["sender"] == "fan"
    avatar = "" if mine else f'<img class="avatar" alt="" src="{escape(idol["image_url"])}">'
    who = "나" if mine else escape(idol["name"])
    image = row.get("photo_url")
    photo = f'<img class="received" src="{escape(image)}" alt="{who}의 사진">' if image else ""
    return (
        f'<div class="line {"me" if mine else ""}">{avatar}<div class="bubble">'
        f"<label>{who}</label><time>{row['sent_at'][11:16]}</time>"
        f"<p>{escape(row['message'])}</p>{photo}</div></div>"
    )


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
        if button.button("삭제", key=f"delete{idx}", type="tertiary"):
            state.confirm = idx
        if state.get("confirm") == idx:
            st.caption("메모를 지워도 최근 대화에 남은 내용은 기억할 수 있어요.")
            with st.container(horizontal=True):
                if st.button("삭제 확인", key=f"yes{idx}", type="primary"):
                    delete(idx)
                    st.rerun()
                if st.button("취소", key=f"no{idx}"):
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
        ui.calendar(number)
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
            waiting = st.empty()
    st.caption("사진은 모든 아이돌을 합해 하루 최대 3장까지 받을 수 있어요. (한국 시각 기준)")
    st.chat_input(f"{idol['name']}에게 메시지 보내기", key="composer", disabled=busy, on_submit=submit)
    if busy:
        message = state.pop("pending")
        photo = any(word in message for word in ["사진", "셀카", "그려", "이미지"])
        notice = (
            wait_lines.get(number, "기다려 주세요.") + "  ·  사진은 1분 이상 걸릴 수 있어요."
            if photo
            else "답변을 기다리고 있어요."
        )
        with waiting.container(), st.spinner(notice, show_time=True):
            api.send_message(state.token, number, message)
        st.rerun()
