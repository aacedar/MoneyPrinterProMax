import os
import sys
import streamlit as st

root_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
root_dir = os.path.dirname(root_dir)
if root_dir not in sys.path:
    sys.path.append(root_dir)

from app.services import llm
from app.config import config
from app.utils import utils
from webui.ui import inject_base_theme, top_nav

st.set_page_config(page_title="脚本润色生成", page_icon="📑", layout="wide")
inject_base_theme()
top_nav(active_key="polish")
i18n_dir = os.path.join(root_dir, "webui", "i18n")
locales = utils.load_locales(i18n_dir)

def tr(key):
    loc = locales.get(config.ui.get("language", "zh-CN"), {})
    return loc.get("Translation", {}).get(key, key)

st.title("脚本润色生成")

col1, col2 = st.columns(2)
with col1:
    raw_text = st.text_area("输入原始脚本", height=360)
with col2:
    lang = st.selectbox("目标语言(可选)", ["", "zh-CN", "en-US", "ja-JP", "de-DE", "fr-FR"], index=0)
    if st.button("润色生成", type="primary"):
        if not raw_text:
            st.warning("请输入原始脚本")
            st.stop()
        with st.spinner("润色中..."):
            polished = llm.polish_script(raw_text, language=lang)
        st.subheader("润色结果")
        st.text_area("", value=polished, height=360)

