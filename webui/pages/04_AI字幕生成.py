import os
import sys
import streamlit as st

root_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
root_dir = os.path.dirname(root_dir)
if root_dir not in sys.path:
    sys.path.append(root_dir)

from app.services import subtitle, voice
from app.config import config
from app.utils import utils
from webui.ui import inject_base_theme, top_nav

st.set_page_config(page_title="AI字幕生成", page_icon="📝", layout="wide")
inject_base_theme()
top_nav(active_key="subtitle")
i18n_dir = os.path.join(root_dir, "webui", "i18n")
locales = utils.load_locales(i18n_dir)

def tr(key):
    loc = locales.get(config.ui.get("language", "zh-CN"), {})
    return loc.get("Translation", {}).get(key, key)

st.title("AI字幕生成")

tab1, tab2 = st.tabs(["从音频生成字幕", "从脚本文本生成字幕"])

with tab1:
    up = st.file_uploader("上传音频文件 (mp3/wav)", type=["mp3", "wav"])
    if up is not None and st.button("生成字幕 (Whisper)", type="primary"):
        tmp = utils.storage_dir("temp", create=True)
        audio_file = os.path.join(tmp, up.name)
        with open(audio_file, "wb") as f:
            f.write(up.getbuffer())
        srt = f"{audio_file}.srt"
        with st.spinner("识别中..."):
            subtitle.create(audio_file=audio_file, subtitle_file=srt)
        st.success("字幕生成完成")
        st.download_button("下载字幕", data=open(srt, "rb").read(), file_name="subtitle.srt")

with tab2:
    text = st.text_area("输入脚本文本", height=260)
    if st.button("生成字幕 (基于TTS时间轴)"):
        if not text:
            st.warning("请输入脚本文本")
            st.stop()
        tmp = utils.storage_dir("temp", create=True)
        audio_file = os.path.join(tmp, "tmp-voice.mp3")
        sub_maker = voice.tts(text=text, voice_name="zh-CN-XiaoxiaoNeural-Female", voice_rate=1.0, voice_file=audio_file)
        srt = f"{audio_file}.srt"
        voice.create_subtitle(sub_maker=sub_maker, text=text, subtitle_file=srt)
        st.success("字幕生成完成")
        st.download_button("下载字幕", data=open(srt, "rb").read(), file_name="subtitle.srt")

