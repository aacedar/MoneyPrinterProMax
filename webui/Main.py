import os
import sys
import streamlit as st

# 项目根目录加入路径
root_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
if root_dir not in sys.path:
    sys.path.append(root_dir)

from app.config import config
from app.utils import utils
from webui.ui import inject_base_theme, top_nav

st.set_page_config(page_title="MoneyPrinterProMax", page_icon="🤖", layout="wide")
inject_base_theme()
top_nav(active_key="home")

i18n_dir = os.path.join(root_dir, "webui", "i18n")
locales = utils.load_locales(i18n_dir)

if "ui_language" not in st.session_state:
    st.session_state["ui_language"] = config.ui.get("language", utils.get_system_locale())

def tr(key: str) -> str:
    loc = locales.get(st.session_state.get("ui_language", "zh-CN"), {})
    return loc.get("Translation", {}).get(key, key)

# 头部：标题 + 语言
col1, col2 = st.columns([4, 1])
with col1:
    st.markdown("""
        <div style="display:flex;align-items:center;gap:10px;">
                <span style="font-size:28px;font-weight:700;">C大AI 生成式媒体工作台</span>
                <span style="color:#888;">MoneyPrinterTurbo</span>
            </div>
        """, unsafe_allow_html=True)
with col2:
    display_languages = [f"{code} - {locales[code].get('Language')}" for code in locales.keys()]
    idx = 0
    try:
        idx = [l.split(" - ")[0] for l in display_languages].index(st.session_state["ui_language"])
    except Exception:
        pass
    selected_language = st.selectbox("Language / 语言", options=display_languages, index=idx, label_visibility="collapsed")
    code = selected_language.split(" - ")[0]
    st.session_state["ui_language"] = code
    config.ui["language"] = code

st.markdown("""
<style>
.feature-card{border:1px solid var(--border);border-radius:14px;padding:18px;background:var(--card);transition:all .2s ease;box-shadow:var(--shadow)}
.feature-card:hover{transform:translateY(-2px)}
.feature-title{font-weight:700;font-size:16px;margin:6px 0}
.feature-desc{color:var(--muted);font-size:13px;min-height:36px}
.feature-icon{font-size:22px}
.grid-gap{gap:16px}
</style>
""", unsafe_allow_html=True)

def card(icon: str, title: str, desc: str, page_path: str | None):
    with st.container():
        st.markdown("<div class='feature-card'>", unsafe_allow_html=True)
        c1, c2 = st.columns([1, 5])
        with c1:
            st.markdown(f"<div class='feature-icon'>{icon}</div>", unsafe_allow_html=True)
        with c2:
            st.markdown(f"<div class='feature-title'>{title}</div>", unsafe_allow_html=True)
            st.markdown(f"<div class='feature-desc'>{desc}</div>", unsafe_allow_html=True)
            if page_path:
                st.page_link(page_path, label=tr("Open"))
            else:
                st.button(tr("即将上线"), disabled=True, key=f"soon_{title}")
        st.markdown("</div>", unsafe_allow_html=True)

st.subheader("语音与字幕")
row = st.columns(3)
with row[0]:
    card("🗣️", "AI语音转文字", "语音/音频/视频转文字与 SRT 字幕", "pages/02_AI语音转文字.py")
with row[1]:
    card("🔊", "AI文字转语音", "多语音合成与试听、下载", "pages/03_AI文字转语音.py")
with row[2]:
    card("📝", "AI字幕生成", "从音频生成字幕或润色脚本文本并导出SRT", "pages/04_AI字幕生成.py")

st.subheader("视频处理")
row2 = st.columns(3)
with row2[0]:
    card("🎬", "AI视频生成", "主题驱动脚本/素材/配音/字幕一体生成", "pages/01_AI视频生成.py")
with row2[1]:
    card("🌐", "AI视频翻译", "视频多语翻译与配音", None)
with row2[2]:
    card("✂️", "AI视频剪辑", "基础剪切/裁剪/合并", None)

st.subheader("在线工具")
row3 = st.columns(3)
with row3[0]:
    card("📺", "在线录屏", "浏览器端录屏", None)
with row3[1]:
    card("📑", "脚本润色生成", "对输入脚本进行口播友好润色", "pages/05_脚本润色生成.py")
with row3[2]:
    card("🎵", "AI人声分离", "人声/伴奏分离", None)

config.save_config()

# 公司级别首页介绍区
st.markdown("""
<div class='mp-card'>
  <h3>为什么选择 C大AI？</h3>
  <div style='display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;'>
    <div>
      <div class='mp-kbd'>一体化生成</div>
      <div style='margin-top:6px;color:var(--text-2)'>从“主题/脚本”到“配音/字幕/素材/合成”全链路自动化，一键产出成片，显著提升生产效率。</div>
    </div>
    <div>
      <div class='mp-kbd'>品质可控</div>
      <div style='margin-top:6px;color:var(--text-2)'>脚本润色、字幕纠错、画幅自适配与多转场支持，结合 BGM 混音，保证观感与节奏。</div>
    </div>
    <div>
      <div class='mp-kbd'>多模型接入</div>
      <div style='margin-top:6px;color:var(--text-2)'>支持 OpenAI、Azure、DeepSeek、Moonshot、Gemini、Ollama、SiliconFlow 等，按需灵活切换。</div>
    </div>
    <div>
      <div class='mp-kbd'>可扩展架构</div>
      <div style='margin-top:6px;color:var(--text-2)'>FastAPI + Streamlit，任务编排可选 Redis 并发，接口与页面解耦，易于二次开发与部署。</div>
    </div>
    <div>
      <div class='mp-kbd'>素材灵活</div>
      <div style='margin-top:6px;color:var(--text-2)'>Pexels/Pixabay 高清无版权素材或本地素材，自动切片与拼接，长度匹配音频。</div>
    </div>
    <div>
      <div class='mp-kbd'>跨平台友好</div>
      <div style='margin-top:6px;color:var(--text-2)'>支持 Docker/本地启动，Windows/macOS/Linux 一键运行，配置集中可视化。</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)
