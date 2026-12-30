from base64 import b64encode
from datetime import datetime, timedelta, timezone
from html import escape

import api_client as api
import streamlit as st

KST = timezone(timedelta(hours=9))
COLORS = {1: "#a69bff", 2: "#ffb44d", 3: "#75bcff", 4: "#ff5260"}
NAMES = {1: "LUMI", 2: "BORI", 3: "ZERO", 4: "KAZEN"}
LOGO = """<div class="logo">IGNITE
<small>VIRTUAL IDOL</small></div>"""
ICONS = {
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7 3v5m10-5v5M3 11h18"/>',
    "memo": '<path d="M4 4h16v11l-5 5H4z M15 20v-5h5M8 9h8M8 13h4"/>',
    "plus": '<path d="M12 4v16M4 12h16"/>',
    "chat": '<path d="M21 11a9 8 0 1 0-16 5l-2 5 6-2a9 8 0 0 0 12-8Z M8 11h8"/>',
}


def theme():
    st.html("""<style>
    :root{--glow:#ff6572;--ink:#f7f7fb;--muted:#c8c6d6}
    .stApp{background:radial-gradient(ellipse at 17% 0%,#33141e66,transparent 45%),#0d0d12;
        font-family:"Malgun Gothic",sans-serif}
    header[data-testid=stHeader], #MainMenu,footer{display:none}
    .stMainBlockContainer{padding:1.2rem 3.25% 2rem;max-width:1600px}
    .st-key-topbar{padding:0 0 15px;border-bottom:1px solid #ffffff18;margin-bottom:10px}
    .logo{display:flex;align-items:center;color:#fff;font:italic 1000 29px Arial;letter-spacing:-1px}
    .logo:before{content:"";width:27px;height:35px;background:#ff4658;margin-right:6px;
        clip-path:polygon(68% 0,0 62%,38% 62%,24% 100%,100% 32%,60% 32%)}
    .logo small,.eyebrow{font:700 11px Arial;letter-spacing:2px;color:var(--glow)}
    .logo small{color:#a29da8;margin-left:18px;letter-spacing:3px}
    .account{color:#c9c7d0;font-size:14px;white-space:nowrap}
    .st-key-topbar [data-testid=stPageLink] a{background:#ffffff0d}
    .section,.heading,.center,.event b,.bubble p,
    .stApp [data-testid=stPageLink] :is(a,p,span),
    .stApp [data-testid=stWidgetLabel] p,.stApp [data-testid=stText],
    .stApp [data-testid=stHeading] h3,.stApp [role=tab]:not([aria-selected=true]) p,
    .stApp button[kind=tertiary],.stApp button[kind=tertiary] :is(span,p){color:var(--ink)}
    .stApp [data-testid=stCaptionContainer] p,.stApp [data-testid=stSpinner] p{color:var(--muted)}
    .stApp [role=tab][aria-selected=true] p,.stApp button[kind=tertiary]:hover{color:var(--glow)}
    [data-testid=stVerticalBlockBorderWrapper],[data-testid=stVerticalBlock][style*="border: 1px"]{
        border-color:#ffffff15!important;background:#17171f;border-radius:18px!important}
    .st-key-profile,.st-key-room,.st-key-calendar,.st-key-memory,.st-key-signin{
        background:#17171f;border-color:#ffffff15!important;border-radius:18px!important}
    .st-key-signin{padding:2.4rem!important}
    .stButton button,.stFormSubmitButton button{border-radius:10px}
    button[kind=primary],button[kind=primaryFormSubmit]{font-weight:700;color:white;background:#c92943}
    button[kind=primary]:hover,button[kind=primaryFormSubmit]:hover{background:#e03950}
    .section{display:flex;gap:9px;align-items:center;font-weight:750;font-size:19px}
    .section img{width:21px;height:21px}
    .heading{font-size:31px;letter-spacing:-1px;font-weight:800;margin:5px 0 12px}
    .portrait{height:clamp(220px,20vw,320px);position:relative;overflow:hidden;border-radius:13px;
        background:linear-gradient(145deg,#28232e,transparent),radial-gradient(ellipse at 55% 66%,var(--glow),#141218)}
    .portrait img{width:100%;height:98%;position:absolute;bottom:0;object-fit:contain;object-position:bottom}
    .portrait strong{position:absolute;bottom:0;left:0;width:100%;padding:50px 14px 10px;
        background:linear-gradient(transparent,#08070bea);color:white;font:italic 1000 34px Arial;letter-spacing:-1px}
    .hero{height:clamp(390px,66vh,680px)}.hero strong{font-size:clamp(48px,7vw,95px);padding-left:6%}
    .bio{font-size:14px;line-height:1.75;color:#ccc9d3;word-break:keep-all}
    .bio b{font-size:20px;color:#fff}.bio em{font-style:normal;color:var(--glow);font-size:14px}
    .tags span,.kind{background:#ffffff0b;border:1px solid #ffffff0c;padding:4px 8px;font-size:12px;
        display:inline-block;border-radius:8px;color:#d0cdd6;margin:4px 4px 0 0}
    .quote{color:var(--glow);font-weight:600;font-size:14px;margin-top:14px;word-break:keep-all}
    .event{display:flex;align-items:center;gap:13px;padding:14px 0;border-top:1px solid #ffffff13}
    .day{min-width:52px;border-radius:10px;padding:8px 4px;background:#ffffff08;text-align:center;
        color:var(--glow);font:bold 22px Arial}
    .day small{font-size:10px;display:block;letter-spacing:1px}
    .event b{display:block;font-size:15px;overflow-wrap:anywhere}
    .event time{font:13px Arial;color:#b5b3c1}.kind{color:var(--glow);margin-left:5px}
    .line{display:flex;gap:9px;align-items:flex-start;margin:4px 0 18px}
    .line.me{justify-content:flex-end;text-align:right}
    .avatar{width:38px;height:38px;background:#352b39;border-radius:50%;object-fit:cover}
    .bubble{max-width:82%;min-width:0}.bubble label{color:#dddbe6;font-size:13px;font-weight:bold}
    .bubble time{color:var(--muted);font:12px Arial;margin:0 6px}
    .bubble p{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.65;background:#272732;
        padding:11px 15px;margin:4px 0 0;border-radius:3px 16px 16px;text-align:left;font-size:15px}
    .me p{background:color-mix(in srgb,var(--glow) 37%,#25121e);border-radius:16px 3px 16px 16px}
    .received{display:block;border-radius:14px;margin-top:8px;width:100%;max-width:435px;max-height:360px;object-fit:contain}
    .center{font-weight:bold;text-align:center;padding-top:6px}
    .st-key-prev p,.st-key-next p{display:none}
    .st-key-prev button,.st-key-next button{padding:0!important;min-width:30px}

    .st-key-thread [data-testid=stHtml]{width:100%}
    .typing{display:inline-block;width:3px;height:1em;background:var(--glow);margin-left:4px;
        vertical-align:middle;animation:blink .8s steps(2) infinite}
    @keyframes blink{50%{opacity:.15}}
    .photo-wait{border:1px solid color-mix(in srgb,var(--glow) 38%,#282834);border-radius:16px;
        background:linear-gradient(115deg,color-mix(in srgb,var(--glow) 12%,#17171f),#1f1f2b);
        padding:18px 22px;color:var(--ink)}
    .photo-wait .artist{display:flex;align-items:center;gap:10px;font-weight:bold}
    .photo-wait .avatar{margin:0}.photo-wait .eyebrow{margin-left:auto}
    .photo-wait strong{display:block;margin-top:12px;font-size:17px}
    .photo-wait small{color:var(--muted);font-size:13px;letter-spacing:0;font-weight:400}
    .wave{height:46px;display:flex;align-items:center;gap:4px;margin:8px 0}
    .wave i{background:var(--glow);flex:1;border-radius:6px;animation:pulse .75s ease-in-out infinite alternate}
    .wave i:nth-child(3n){animation-delay:-.45s}.wave i:nth-child(4n){animation-delay:-.65s}
    .wave i:nth-child(5n){animation-duration:1.1s}
    @keyframes pulse{from{transform:scaleY(.25);opacity:.5}to{transform:scaleY(1);opacity:1}}
    @media(prefers-reduced-motion:reduce){.wave i,.typing{animation:none}}
    .st-key-welcome{text-align:center;padding:2rem 0}
    @media(max-width:850px){.logo small{display:none}.st-key-signin{padding:1rem!important}
    .stMainBlockContainer{padding:12px}.portrait{height:210px}.hero{height:280px}}
    </style>""")


def title(kicker, heading):
    st.html(f'<div class="eyebrow">{kicker}</div><div class="heading">{heading}</div>')


def section(text, icon):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
        f'stroke="#ff5260" stroke-width="1.8">{ICONS[icon]}</svg>'
    )
    src = b64encode(svg.encode()).decode()
    st.html(f'<div class="section"><img src="data:image/svg+xml;base64,{src}" alt="">{escape(text)}</div>')


def default_index(idols):
    return list(idols).index(4) if 4 in idols else 0


def portrait(idol, hero=False):
    english = NAMES.get(idol["idol_number"], escape(idol["name"]))
    st.html(
        f'<div class="portrait {"hero" if hero else ""}">'
        f'<img alt="{escape(idol["name"])}" src="{escape(idol["image_url"])}">'
        f"<strong>{english}</strong></div>"
    )
    if hero:
        st.html(f'<div class="quote">{escape(idol["catchphrase"])}</div>')


def photo_wait(idol, quote):
    bars = "".join(f'<i style="height:{12 + (i * 17) % 34}px"></i>' for i in range(48))
    st.html(
        f'<div class="photo-wait"><div class="artist">'
        f'<img class="avatar" alt="" src="{escape(idol["image_url"])}">{escape(idol["name"])}'
        '<span class="eyebrow">PHOTO IN PROGRESS</span></div>'
        f'<strong>{escape(quote)}</strong><div class="wave" aria-hidden="true">{bars}</div>'
        "<small>사진을 만드는 데 1분 이상 걸릴 수 있어요. 이 화면을 그대로 열어 두세요.</small></div>"
    )


def shift_month(step):
    date = st.session_state.month
    st.session_state.month = (date + timedelta(days=32 if step > 0 else -1)).replace(day=1)


def calendar(number, manager=False, disabled=False):
    month = st.session_state.setdefault("month", datetime.now(KST).date().replace(day=1))
    prev, label, nxt = st.columns([1, 3, 1], vertical_alignment="center")
    prev.button(
        "이전 달",
        icon=":material/chevron_left:",
        key="prev",
        on_click=shift_month,
        args=(-1,),
        type="tertiary",
        disabled=disabled,
    )
    label.html(f'<div class="center">{month.year}년 {month.month}월</div>')
    nxt.button(
        "다음 달",
        icon=":material/chevron_right:",
        key="next",
        on_click=shift_month,
        args=(1,),
        type="tertiary",
        disabled=disabled,
    )
    rows = api.get_schedules(number, month.strftime("%Y-%m"))
    if not rows:
        st.caption("이번 달에 등록된 일정이 없어요.")
    for row in rows:
        when = datetime.fromisoformat(row["starts_at"])
        name = row["idol_name"] + " · " if manager else ""
        st.html(
            f'<div class="event"><div class="day"><small>{when:%b}</small>{when:%d}</div>'
            f"<div><b>{escape(name + row['title'])}</b><time>{when:%H:%M} KST</time>"
            f'<span class="kind">{escape(row["kind"])}</span></div></div>'
        )
