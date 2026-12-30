import api_client as api
import streamlit as st
import styles as ui

left, right = st.columns([1.15, 1], gap="large", vertical_alignment="center")
with left:
    ui.portrait(api.get_idol(4), hero=True)
with right, st.container(border=True, key="signin"):
    ui.title("BACKSTAGE PASS", "아이돌을 만나는 곳")
    signin, signup = st.tabs(["로그인", "회원가입"])
    with signin, st.form("login", border=False):
        username = st.text_input("아이디", key="username")
        password = st.text_input("비밀번호", type="password", key="password")
        if st.form_submit_button("로그인", type="primary", width="stretch"):
            st.session_state.token = api.login(username, password)
            st.rerun()
    with signup, st.form("signup", border=False, clear_on_submit=True):
        new_id = st.text_input("아이디", key="new_id", placeholder="영문 소문자와 숫자 3~20자")
        new_pw = st.text_input("비밀번호", type="password", key="new_pw", placeholder="8~50자")
        nickname = st.text_input("닉네임", placeholder="1~20자", key="nickname")
        if st.form_submit_button("팬으로 가입하기", type="primary", width="stretch"):
            api.signup(new_id, new_pw, nickname)
            st.success("가입했어요. 로그인 탭에서 시작해 주세요.")
