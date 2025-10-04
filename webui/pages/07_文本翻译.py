import os
import sys
import streamlit as st

root_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
root_dir = os.path.dirname(root_dir)
if root_dir not in sys.path:
    sys.path.append(root_dir)

from webui.ui import inject_base_theme, top_nav
from app.services import llm

st.set_page_config(page_title="文本翻译", page_icon="🔤", layout="wide")
inject_base_theme()
top_nav(active_key="translate")

st.title("文本翻译")
st.markdown("<div class='mp-card'>", unsafe_allow_html=True)
src = st.text_area("输入需翻译的文本", height=240, key="translate_text_top")
target_lang = st.selectbox("目标语言", ["中文(简体)", "英文", "日语", "韩语", "德语", "法语"], index=0)
if st.button("开始翻译", key="btn_translate_top"):
    if src.strip():
        if target_lang.startswith("中文"):
            prompt = f"Translate to Simplified Chinese, keep original meaning, no extra notes: {src}"
        else:
            prompt = f"Translate into {target_lang} while preserving meaning, no extra notes: {src}"
        result = llm._generate_response(prompt)
        st.text_area("翻译结果", value=result, height=240)
st.markdown("</div>", unsafe_allow_html=True)

