import os
import sys
import streamlit as st

root_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
root_dir = os.path.dirname(root_dir)
if root_dir not in sys.path:
    sys.path.append(root_dir)

from webui.ui import inject_base_theme, top_nav
from app.services import llm

st.set_page_config(page_title="日常对话", page_icon="💬", layout="wide")
inject_base_theme()
top_nav(active_key="chat")

st.title("日常对话")
st.markdown("<div class='mp-card'>", unsafe_allow_html=True)
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []
for role, content in st.session_state["chat_history"]:
    st.markdown(f"**{role}**: {content}")
user_msg = st.text_area("输入你的问题", height=120)
if st.button("发送", key="chat_send_top"):
    if user_msg.strip():
        st.session_state["chat_history"].append(("用户", user_msg))
        reply = llm._generate_response(user_msg)
        st.session_state["chat_history"].append(("C大AI", reply))
        st.experimental_rerun()
st.markdown("</div>", unsafe_allow_html=True)

