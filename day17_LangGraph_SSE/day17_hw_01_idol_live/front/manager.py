from datetime import datetime, time

import api_client as api
import streamlit as st
import styles as ui

state = st.session_state
idols = api.get_idols()
if not idols:
    st.info("등록된 아이돌이 없어요.")
    st.stop()
today = datetime.now(ui.KST).date()
ui.title("MANAGER  /  SCHEDULE", "일정 관리")
left, right = st.columns([4, 6], gap="medium")
with left, st.container(border=True):
    ui.section("새 일정 등록", "plus")
    with st.form("schedule", border=False):
        number = st.selectbox(
            "아이돌", list(idols), index=ui.default_index(idols), format_func=lambda n: idols[n]["name"], key="artist"
        )
        title = st.text_input("일정 제목", placeholder="방송이나 공연 이름을 입력하세요")
        kind = st.selectbox("일정 종류", ["라이브 방송", "팬미팅", "콘서트", "신곡 공개"], accept_new_options=True)
        date_col, time_col = st.columns(2)
        date = date_col.date_input("날짜", value=today, format="YYYY-MM-DD")
        clock = time_col.time_input("시간 (KST)", value=time(20), step=60)
        if st.form_submit_button("일정 등록", type="primary", width="stretch", icon=":material/add:"):
            start = datetime.combine(date, clock)
            if not title.strip() or not kind.strip():
                st.warning("제목과 일정 종류를 입력해 주세요.")
            else:
                try:
                    api.create_schedule(
                        state.token, number, title.strip(), kind.strip(), start.isoformat(timespec="minutes")
                    )
                except api.ApiError as exc:
                    if exc.status == 401:
                        raise
                    st.error(str(exc))
                else:
                    state.filter_id = number
                    state.month = date.replace(day=1)
                    st.success("일정을 등록했어요.")
with right, st.container(border=True):
    ui.section("등록된 일정", "calendar")
    selected = st.selectbox(
        "조회할 아이돌", [0, *idols], key="filter_id", format_func=lambda n: idols[n]["name"] if n else "전체 아이돌"
    )
    ui.calendar(selected, manager=True)
