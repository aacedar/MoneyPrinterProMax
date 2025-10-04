import os
import sys
import streamlit as st

root_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
root_dir = os.path.dirname(root_dir)
if root_dir not in sys.path:
    sys.path.append(root_dir)

from app.config import config
from app.services import voice
from app.services import llm
from app.utils import utils
from webui.ui import inject_base_theme, card, top_nav

st.set_page_config(page_title="AI文字转语音", page_icon="🔊", layout="wide")
inject_base_theme()
top_nav(active_key="tts")
i18n_dir = os.path.join(root_dir, "webui", "i18n")
locales = utils.load_locales(i18n_dir)

def tr(key):
    loc = locales.get(config.ui.get("language", "zh-CN"), {})
    return loc.get("Translation", {}).get(key, key)

st.markdown("""
<style>
.panel{display:flex;gap:16px}
.panel>.left{flex:2}
.panel>.right{flex:1}
</style>
""", unsafe_allow_html=True)

st.title("AI文字转语音")

# 仅保留“文字转语音”功能
with st.container():
    left, right = st.columns([2, 1])
    # 左侧：文本与文件上传
    with left:
        st.markdown("<div class='mp-card'>", unsafe_allow_html=True)
        uploaded = st.file_uploader("上传TXT 文件 (UTF-8)", type=["txt"], key="tts_txt")
        if uploaded is not None:
            try:
                file_text = uploaded.read().decode("utf-8", errors="ignore")
                st.session_state["tts_text"] = file_text
                st.success("已加载文本")
            except Exception:
                st.warning("无法读取文件，请确保为 UTF-8 编码")
        text = st.text_area("输入文本", value=st.session_state.get("tts_text", ""), height=360, key="tts_textarea")
        st.session_state["tts_text"] = text
        st.markdown("</div>", unsafe_allow_html=True)

    # 右侧：声音、参数、预览
    with right:
        st.markdown("<div class='mp-card'>", unsafe_allow_html=True)
        mode = st.radio("配音模式", options=["单人配音", "多人配音"], index=0, horizontal=True)

        tts_server = st.selectbox("TTS服务器", ["azure-tts-v1", "azure-tts-v2", "siliconflow"], index=0)

    # 分类筛选
        categories = [
        ("中文", ["zh-CN", "zh-HK", "zh-TW"]),
        ("英文", ["en-"]),
        ("日语", ["ja-"]),
        ("韩语", ["ko-"]),
        ("德语", ["de-"]),
        ("法语", ["fr-"]),
        ("更多", [])
    ]
        cat_names = [c[0] for c in categories]
        cat_idx = st.segmented_control("声音类别", options=cat_names, selection_mode="single", default=cat_names[0]) if hasattr(st, 'segmented_control') else st.selectbox("声音类别", cat_names, index=0)
        selected_cat = cat_idx if isinstance(cat_idx, str) else cat_names[cat_idx]
        patterns = dict(categories).get(selected_cat, [])

        if "azure" in tts_server:
            all_voices = voice.get_all_azure_voices()
        else:
            all_voices = voice.get_siliconflow_voices()

        def match_patterns(name: str) -> bool:
            if not patterns:
                return True
            return any(name.lower().startswith(p.lower()) for p in patterns)

        filtered = [v for v in all_voices if match_patterns(v)]
        choice = st.selectbox("选择声音", options=filtered or all_voices)

        speed = st.slider("语速设置", min_value=0.5, max_value=2.0, value=1.0, step=0.1)
        volume = st.slider("音量设置", min_value=0.6, max_value=2.0, value=1.0, step=0.1)

    # 背景音乐占位（试听不混音，仅供展示）
        song_dir = utils.song_dir()
        songs = ["无", "随机"]
        try:
            for f in os.listdir(song_dir):
                if f.lower().endswith(".mp3"):
                    songs.append(f)
        except Exception:
            pass
        bgm = st.selectbox("背景音乐", options=songs, index=0)

        col_a, col_b = st.columns(2)
        with col_a:
            start = st.button("开始转换", type="primary", key="tts_start")
        with col_b:
            quick = st.button("快速试听", key="tts_preview")

    if 'quick' in locals() and 'start' in locals() and (quick or start):
        content = text or tr("Voice Example")
        try:
            tmp = utils.storage_dir("temp", create=True)
            out = os.path.join(tmp, "tmp-tts.mp3")
            # 若选择了 Azure V2 语音但未配置密钥，则回退到 V1
            if choice and voice.is_azure_v2_voice(choice) and (not config.azure.get("speech_key") or not config.azure.get("speech_region")):
                st.warning("未配置 Azure 语音密钥，已自动回退到 V1 语音合成。", icon="⚠️")
                choice = voice.is_azure_v2_voice(choice)  # 返回去掉 -V2 的名称

            # 若选择 SiliconFlow 但未配置 key，直接提示并中止
            if choice and voice.is_siliconflow_voice(choice) and not config.siliconflow.get("api_key"):
                st.error("未配置 SiliconFlow API Key，请在右侧或配置文件中设置。")
                st.stop()

            sub_maker = voice.tts(text=content, voice_name=choice or "zh-CN-XiaoxiaoNeural-Female", voice_rate=speed, voice_file=out, voice_volume=volume)
            if sub_maker and os.path.exists(out):
                st.audio(out)
                if start:
                    st.download_button("下载音频", data=open(out, "rb").read(), file_name="tts.mp3", mime="audio/mpeg")
            else:
                st.error("语音合成失败，请更换声音或检查网络/密钥配置。")
        except Exception as e:
            st.error(str(e))
    st.markdown("</div>", unsafe_allow_html=True)

