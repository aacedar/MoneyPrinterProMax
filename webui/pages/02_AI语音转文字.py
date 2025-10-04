import os
import sys
import streamlit as st

root_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
root_dir = os.path.dirname(root_dir)
if root_dir not in sys.path:
    sys.path.append(root_dir)

from webui.ui import inject_base_theme, top_nav

# 必须放在页面最前面
st.set_page_config(page_title="语音转文字", page_icon="🗣️", layout="wide")
inject_base_theme()
top_nav(active_key="stt")

st.title("语音转文字（建设中）")
st.info("功能规划：上传音/视频，自动转写为文本，并支持 SRT 字幕导出与下载。敬请期待。")

