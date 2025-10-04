import os
import sys
from uuid import uuid4
import streamlit as st

root_dir = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
root_dir = os.path.dirname(root_dir)
if root_dir not in sys.path:
    sys.path.append(root_dir)

from app.config import config
from app.models.schema import (
    MaterialInfo,
    VideoAspect,
    VideoConcatMode,
    VideoParams,
    VideoTransitionMode,
)
from app.services import llm, voice
from app.services import task as tm
from app.utils import utils
from webui.ui import inject_base_theme, top_nav

st.set_page_config(page_title="AI视频生成", page_icon="🎬", layout="wide")
inject_base_theme()
top_nav(active_key="video")

i18n_dir = os.path.join(root_dir, "webui", "i18n")
locales = utils.load_locales(i18n_dir)

def tr(key):
    loc = locales.get(config.ui.get("language", "zh-CN"), {})
    return loc.get("Translation", {}).get(key, key)

support_locales = ["zh-CN","zh-HK","zh-TW","de-DE","en-US","fr-FR","vi-VN","th-TH"]

font_dir = os.path.join(root_dir, "resource", "fonts")
song_dir = os.path.join(root_dir, "resource", "songs")

def get_all_fonts():
    fonts = []
    for _, _, files in os.walk(font_dir):
        for file in files:
            if file.endswith(".ttf") or file.endswith(".ttc"):
                fonts.append(file)
    fonts.sort()
    return fonts

st.title("AI视频生成")

panel = st.columns(3)
left_panel, middle_panel, right_panel = panel

params = VideoParams(video_subject="")
uploaded_files = []

with left_panel:
    with st.container(border=True):
        st.write(tr("Video Script Settings"))
        params.video_subject = st.text_input(tr("Video Subject"), value="").strip()
        video_languages = [(tr("Auto Detect"), "")] + [(code, code) for code in support_locales]
        idx = st.selectbox(tr("Script Language"), options=range(len(video_languages)), format_func=lambda i: video_languages[i][0], index=0)
        params.video_language = video_languages[idx][1]

        if st.button(tr("Generate Video Script and Keywords")):
            with st.spinner(tr("Generating Video Script and Keywords")):
                script = llm.generate_script(video_subject=params.video_subject, language=params.video_language)
                terms = llm.generate_terms(params.video_subject, script)
                if "Error: " in script:
                    st.error(tr(script))
                elif "Error: " in terms:
                    st.error(tr(terms))
                else:
                    st.session_state["video_script"] = script
                    st.session_state["video_terms"] = ", ".join(terms)
        params.video_script = st.text_area(tr("Video Script"), value=st.session_state.get("video_script", ""), height=280)
        if st.button(tr("Generate Video Keywords")):
            if not params.video_script:
                st.error(tr("Please Enter the Video Subject"))
                st.stop()
            with st.spinner(tr("Generating Video Keywords")):
                terms = llm.generate_terms(params.video_subject, params.video_script)
                if "Error: " in terms:
                    st.error(tr(terms))
                else:
                    st.session_state["video_terms"] = ", ".join(terms)
        params.video_terms = st.text_area(tr("Video Keywords"), value=st.session_state.get("video_terms", ""))

with middle_panel:
    with st.container(border=True):
        st.write(tr("Video Settings"))
        video_concat_modes = [(tr("Sequential"), "sequential"),(tr("Random"), "random")]
        video_sources = [(tr("Pexels"), "pexels"),(tr("Pixabay"), "pixabay"),(tr("Local file"), "local")]
        idx = st.selectbox(tr("Video Source"), options=range(len(video_sources)), format_func=lambda i: video_sources[i][0], index=0)
        params.video_source = video_sources[idx][1]
        if params.video_source == "local":
            uploaded_files = st.file_uploader("Upload Local Files", type=["mp4","mov","avi","flv","mkv","jpg","jpeg","png"], accept_multiple_files=True)
        idx = st.selectbox(tr("Video Concat Mode"), options=range(len(video_concat_modes)), format_func=lambda i: video_concat_modes[i][0], index=1)
        params.video_concat_mode = VideoConcatMode(video_concat_modes[idx][1])

        video_transition_modes = [
            (tr("None"), VideoTransitionMode.none.value),
            (tr("Shuffle"), VideoTransitionMode.shuffle.value),
            (tr("FadeIn"), VideoTransitionMode.fade_in.value),
            (tr("FadeOut"), VideoTransitionMode.fade_out.value),
            (tr("SlideIn"), VideoTransitionMode.slide_in.value),
            (tr("SlideOut"), VideoTransitionMode.slide_out.value),
        ]
        idx = st.selectbox(tr("Video Transition Mode"), options=range(len(video_transition_modes)), format_func=lambda i: video_transition_modes[i][0], index=0)
        params.video_transition_mode = VideoTransitionMode(video_transition_modes[idx][1])

        video_aspect_ratios = [(tr("Portrait"), VideoAspect.portrait.value),(tr("Landscape"), VideoAspect.landscape.value)]
        idx = st.selectbox(tr("Video Ratio"), options=range(len(video_aspect_ratios)), format_func=lambda i: video_aspect_ratios[i][0], index=0)
        params.video_aspect = VideoAspect(video_aspect_ratios[idx][1])
        params.video_clip_duration = st.selectbox(tr("Clip Duration"), options=[2,3,4,5,6,7,8,9,10], index=1)
        params.video_count = st.selectbox(tr("Number of Videos Generated Simultaneously"), options=[1,2,3,4,5], index=0)

with right_panel:
    with st.container(border=True):
        st.write(tr("Subtitle Settings"))
        params.subtitle_enabled = st.checkbox(tr("Enable Subtitles"), value=True)
        font_names = get_all_fonts()
        params.font_name = st.selectbox(tr("Font"), font_names, index=0 if font_names else None)
        subtitle_positions = [(tr("Top"), "top"),(tr("Center"), "center"),(tr("Bottom"), "bottom"),(tr("Custom"), "custom")]
        idx = st.selectbox(tr("Position"), options=range(len(subtitle_positions)), format_func=lambda i: subtitle_positions[i][0], index=2)
        params.subtitle_position = subtitle_positions[idx][1]
        if params.subtitle_position == "custom":
            custom_position = st.text_input(tr("Custom Position (% from top)"), value="70.0")
            try:
                params.custom_position = float(custom_position)
            except Exception:
                st.error(tr("Please enter a valid number"))
        params.text_fore_color = st.color_picker(tr("Font Color"), "#FFFFFF")
        params.font_size = st.slider(tr("Font Size"), 30, 100, 60)
        params.stroke_color = st.color_picker(tr("Stroke Color"), "#000000")
        params.stroke_width = st.slider(tr("Stroke Width"), 0.0, 10.0, 1.5)

start = st.button(tr("Generate Video"), type="primary", use_container_width=True)
if start:
    config.save_config()
    task_id = str(uuid4())
    if uploaded_files:
        local_videos_dir = utils.storage_dir("local_videos", create=True)
        for file in uploaded_files:
            file_path = os.path.join(local_videos_dir, f"{file.file_id}_{file.name}")
            with open(file_path, "wb") as f:
                f.write(file.getbuffer())
            m = MaterialInfo(provider="local", url=file_path)
            if not params.video_materials:
                params.video_materials = []
            params.video_materials.append(m)

    result = tm.start(task_id=task_id, params=params)
    if not result or "videos" not in result:
        st.error(tr("Video Generation Failed"))
        st.stop()
    video_files = result.get("videos", [])
    st.success(tr("Video Generation Completed"))
    if video_files:
        cols = st.columns(len(video_files))
        for i, url in enumerate(video_files):
            cols[i].video(url)

