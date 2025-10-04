from __future__ import annotations

import streamlit as st


def inject_base_theme():
    st.markdown(
        """
<style>
/* 基础色板 */
:root{
  --brand:#10b981; /* 主题绿 */
  --brand-600:#059669;
  --text-1:#111827; /* 标题 */
  --text-2:#374151; /* 正文 */
  --muted:#6b7280; /* 次要 */
  --bg:#f8fafc; /* 背景 */
  --card:#ffffff; /* 卡片 */
  --border:#e5e7eb; /* 边框 */
  --shadow:0 8px 24px rgba(16,185,129,.12);
}

/* 页面背景与字体 */
.stApp{background:var(--bg)}
.stApp h1,.stApp h2,.stApp h3{color:var(--text-1)}
.stApp, .stMarkdown p{color:var(--text-2)}

/* 卡片组件 */
.mp-card{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:16px;box-shadow:var(--shadow)}
.mp-card-head{display:flex;align-items:center;gap:10px;margin-bottom:8px}
.mp-card-title{font-weight:700}
.mp-kbd{padding:2px 8px;border:1px solid var(--border);border-radius:6px;background:#fff;color:var(--muted);font-size:12px}

/* 主按钮 */
.stButton>button[kind="primary"]{background:var(--brand);border-radius:10px;border:none}
.stButton>button[kind="primary"]:hover{background:var(--brand-600)}

/* 输入框圆角与边框 */
.stTextArea textarea, .stTextInput input, .stSelectbox>div>div{border-radius:10px}

/* 栅格间隙辅助类 */
.gap-16{gap:16px}

/* 强制移除侧边栏节点 */
#root [data-testid="stSidebar"], #root [data-testid="stSidebarNav"]{display:none !important; width:0 !important; visibility:hidden !important; position:absolute !important; left:-99999px !important}
#root [data-testid="stAppViewContainer"]{margin-left:0 !important}

/* 顶部导航样式 */
.mp-topnav{display:flex;align-items:center;justify-content:space-between;margin-bottom:16px}
.mp-brand{display:flex;align-items:center;gap:8px;font-weight:800;color:var(--text-1);}
.mp-brand .logo{width:10px;height:10px;background:var(--brand);border-radius:50%}
.mp-tabs{display:flex;gap:12px;align-items:center}
.mp-tab{padding:8px 12px;border-radius:10px;background:rgba(17,24,39,.04);color:var(--text-2);border:none}
.mp-tab a{color:inherit;text-decoration:none}
.mp-tab:hover{background:rgba(16,185,129,.12)}
.mp-tab.active{background:var(--brand);color:#fff}
/* 清除 page_link 内部默认圆角边框/阴影 */
.mp-tab :is(button,a){background:transparent!important;border:none!important;box-shadow:none!important;padding:0!important;margin:0!important}
[data-testid="stPageLink"], [data-testid="stPageLink"] *{background:transparent!important;border:none!important;box-shadow:none!important}
</style>
""",
        unsafe_allow_html=True,
    )


def card(title: str, icon: str | None = None, body: str | None = None):
    st.markdown("<div class='mp-card'>", unsafe_allow_html=True)
    st.markdown(
        f"<div class='mp-card-head'><span>{icon or ''}</span><span class='mp-card-title'>{title}</span></div>",
        unsafe_allow_html=True,
    )
    if body:
        st.write(body)
    return st.container()


def top_nav(active_key: str = "home"):
    st.markdown("<div class='mp-topnav'>", unsafe_allow_html=True)
    st.markdown("<div class='mp-brand'><span class='logo'></span><span>C大AI</span></div>", unsafe_allow_html=True)
    col = st.columns([1,9,2])
    with col[1]:
        tabs = [
            {"label": "主页", "path": "Main.py", "key": "home"},
            {"label": "AI视频生成", "path": "pages/01_AI视频生成.py", "key": "video"},
            {"label": "脚本润色", "path": "pages/05_脚本润色生成.py", "key": "polish"},
            {"label": "文字转语音", "path": "pages/03_AI文字转语音.py", "key": "tts"},
            {"label": "字幕生成", "path": "pages/04_AI字幕生成.py", "key": "subtitle"},
            {"label": "语音转文字", "path": "pages/02_AI语音转文字.py", "key": "stt"},
            {"label": "日常对话", "path": "pages/06_日常对话.py", "key": "chat"},
            {"label": "文本翻译", "path": "pages/07_文本翻译.py", "key": "translate"},
        ]
        cols = st.columns(len(tabs))
        for i, t in enumerate(tabs):
            with cols[i]:
                if t["key"] == active_key:
                    st.markdown(f"<div class='mp-tab active'>{t['label']}</div>", unsafe_allow_html=True)
                else:
                    st.markdown("<div class='mp-tab'>", unsafe_allow_html=True)
                    st.page_link(t["path"], label=t["label"])
                    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


