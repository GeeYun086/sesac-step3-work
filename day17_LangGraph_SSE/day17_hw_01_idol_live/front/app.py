from html import escape

import api_client as api
import streamlit as st
import styles as ui

st.set_page_config(page_title="IGNITE · Virtual Idol", layout="wide", initial_sidebar_state="collapsed")
state = st.session_state


def logout():
    state.clear()


ui.theme()
try:
    user = api.get_me(state.token) if state.get("token") else None
    if user is None:
        page = st.Page("login.py", title="로그인", default=True)
    elif user["role"] == "manager":
        page = st.Page("manager.py", title="매니저 페이지", icon=":material/calendar_month:", default=True)
    else:
        page = st.Page("fan.py", title="팬 페이지", icon=":material/forum:", default=True)

    nav = st.navigation([page], position="hidden")
    with st.container(horizontal=True, vertical_alignment="center", key="topbar"):
        st.html(ui.LOGO, width="stretch")
        if user:
            st.page_link(page, width="content", disabled=bool(state.get("pending")))
            st.html(f'<span class="account">{escape(user["nickname"])} 님</span>', width="content")
            st.button("로그아웃", on_click=logout, icon=":material/logout:", disabled=bool(state.get("pending")))
    if state.pop("expired", False):
        st.warning("로그인이 만료됐어요. 다시 로그인해 주세요.")
    nav.run()
except api.ApiError as exc:
    state.pop("pending", None)
    if exc.status == 401 and state.get("token"):
        logout()
        state.expired = True
        st.rerun()
    st.error(str(exc))
    st.button("다시 불러오기")
