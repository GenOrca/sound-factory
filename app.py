"""VARCO Sound Factory – Streamlit UI for indie game sound production."""

import io
import os
import zipfile
import streamlit as st
import varco_client as vc
from dotenv import load_dotenv
from i18n import t

load_dotenv()

st.set_page_config(page_title="Sound Factory", page_icon="🎮", layout="wide")

with st.sidebar:
    st.title("Sound Factory")
    st.caption("AI Sound API Tool for Game Dev")
    lang = st.selectbox("Language", ["English", "한국어"], key="lang")
    L = "en" if lang == "English" else "ko"
    st.divider()
    env_key = os.getenv("VARCO_API_KEY", "").strip()
    if env_key:
        api_key = env_key
        st.success(t(L, "api_key_loaded"))
    else:
        api_key = st.text_input("VARCO API Key", type="password").strip()
        if not api_key:
            st.warning(t(L, "api_key_warning"))
    st.divider()
    st.markdown(
        "**Pipeline Tips**\n"
        "- SFX: Text to Sound → Variation → Mono to Stereo\n"
        "- Ambience: Text to Sound → Mono to Stereo → Looping\n"
        "- Voice: Enhance → Conversion → Mono to Stereo"
    )


def _require_key():
    if not api_key:
        st.error(t(L, "api_key_error"))
        st.stop()


def _show_audio(audio_bytes: bytes, label: str = "Result", idx: int = 0):
    st.audio(audio_bytes, format="audio/wav")
    st.download_button(
        f"💾 {label} {t(L, 'download')}",
        data=audio_bytes,
        file_name=f"{label.lower().replace(' ', '_')}_{idx}.wav",
        mime="audio/wav",
        key=f"dl_{label}_{idx}",
    )


def _show_multi_audio(audio_list: list[bytes], label: str = "Sample"):
    cols = st.columns(len(audio_list))
    for i, (col, audio) in enumerate(zip(cols, audio_list)):
        with col:
            st.markdown(f"**{label} {i + 1}**")
            _show_audio(audio, f"{label}_{i + 1}", i)

    if len(audio_list) > 1:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            for i, audio in enumerate(audio_list):
                zf.writestr(f"{label.lower()}_{i + 1}.wav", audio)
        st.download_button(
            f"📦 {t(L, 'download_all_zip')}",
            data=buf.getvalue(),
            file_name=f"{label.lower()}_all.zip",
            mime="application/zip",
            key=f"zip_{label}",
        )


tabs = st.tabs([
    "🔫 Text to Sound",
    "🎲 Variation",
    "🔊 Mono to Stereo",
    "🔁 Looping",
    "👹 Conversion",
    "✨ Enhance",
    "⚡ Pipeline",
])

# ━━ Tab 1: Text to Sound ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tabs[0]:
    st.header("Text to Sound")
    st.caption(t(L, "tts_caption"))

    prompt = st.text_area(
        t(L, "tts_prompt"),
        placeholder=t(L, "tts_placeholder"),
        height=100,
    )
    col1, col2 = st.columns(2)
    with col1:
        num_sample = st.slider(t(L, "tts_num_sample"), 1, 3, 1, key="tts_num")
    with col2:
        version = st.selectbox(t(L, "tts_version"), ["v2", "v1"], key="tts_ver")

    if st.button(t(L, "tts_button"), key="tts_gen", type="primary"):
        _require_key()
        with st.spinner(t(L, "tts_spinner")):
            results = vc.text_to_sound(api_key, prompt, num_sample, version)
        st.success(t(L, "tts_success", n=len(results)))
        _show_multi_audio(results, "TextToSound")

# ━━ Tab 2: Variation ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tabs[1]:
    st.header("Variation")
    st.caption(t(L, "var_caption"))

    src_file = st.file_uploader(t(L, "var_source"), type=["wav", "mp3", "ogg"], key="var_src")
    col1, col2 = st.columns(2)
    with col1:
        var_num = st.slider(t(L, "var_num"), 1, 3, 1, key="var_num")
    with col2:
        var_str = st.slider(t(L, "var_strength"), 0.0, 3.0, 1.0, 0.1, key="var_str")

    with st.expander(t(L, "var_region")):
        var_begin = st.number_input(t(L, "var_begin"), 0.0, step=0.1, key="var_begin")
        var_end = st.number_input(t(L, "var_end"), 0.0, step=0.1, key="var_end")

    if st.button(t(L, "var_button"), key="var_gen", type="primary"):
        _require_key()
        if not src_file:
            st.error(t(L, "upload_error"))
            st.stop()
        inc_begin = var_begin if var_end > var_begin else None
        inc_end = var_end if var_end > var_begin else None
        with st.spinner(t(L, "var_spinner")):
            results = vc.variation(
                api_key, src_file.read(), var_num, var_str, inc_begin, inc_end
            )
        st.success(t(L, "var_success", n=len(results)))
        _show_multi_audio(results, "Variation")

# ━━ Tab 3: Mono to Stereo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tabs[2]:
    st.header("Mono to Stereo")
    st.caption(t(L, "m2s_caption"))

    m2s_file = st.file_uploader(t(L, "m2s_source"), type=["wav", "mp3", "ogg"], key="m2s_src")

    if st.button(t(L, "m2s_button"), key="m2s_gen", type="primary"):
        _require_key()
        if not m2s_file:
            st.error(t(L, "upload_error"))
            st.stop()
        with st.spinner(t(L, "m2s_spinner")):
            result = vc.mono_to_stereo(api_key, m2s_file.read())
        st.success(t(L, "m2s_success"))
        _show_audio(result, "Stereo")

# ━━ Tab 4: Looping ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tabs[3]:
    st.header("Looping")
    st.caption(t(L, "loop_caption"))

    loop_file = st.file_uploader(t(L, "loop_source"), type=["wav", "mp3", "ogg"], key="loop_src")

    with st.expander(t(L, "loop_preserve")):
        loop_begin = st.number_input(t(L, "loop_begin"), 0.0, step=0.1, key="loop_begin")
        loop_end = st.number_input(t(L, "loop_end"), 0.0, step=0.1, key="loop_end")

    if st.button(t(L, "loop_button"), key="loop_gen", type="primary"):
        _require_key()
        if not loop_file:
            st.error(t(L, "upload_error"))
            st.stop()
        p_begin = loop_begin if loop_end > loop_begin else None
        p_end = loop_end if loop_end > loop_begin else None
        with st.spinner(t(L, "loop_spinner")):
            result = vc.looping(api_key, loop_file.read(), p_begin, p_end)
        st.success(t(L, "loop_success"))
        _show_audio(result, "Loop")

# ━━ Tab 5: Conversion ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tabs[4]:
    st.header("Conversion")
    st.caption(t(L, "conv_caption"))

    col1, col2 = st.columns(2)
    with col1:
        conv_src = st.file_uploader(t(L, "conv_source"), type=["wav", "mp3", "ogg"], key="conv_src")
    with col2:
        conv_ref = st.file_uploader(t(L, "conv_reference"), type=["wav", "mp3", "ogg"], key="conv_ref")

    col1, col2 = st.columns(2)
    with col1:
        conv_ratio = st.slider(t(L, "conv_ratio"), 0.0, 2.0, 1.0, 0.1, key="conv_ratio")
    with col2:
        conv_enhance = st.checkbox(t(L, "conv_enhance"), key="conv_enh")

    if st.button(t(L, "conv_button"), key="conv_gen", type="primary"):
        _require_key()
        if not conv_src or not conv_ref:
            st.error(t(L, "upload_both_error"))
            st.stop()
        with st.spinner(t(L, "conv_spinner")):
            result = vc.conversion(
                api_key, conv_src.read(), conv_ref.read(), conv_ratio, conv_enhance
            )
        st.success(t(L, "conv_success"))
        _show_audio(result, "Converted")

# ━━ Tab 6: Enhance ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tabs[5]:
    st.header("Enhance")
    st.caption(t(L, "enh_caption"))

    enh_file = st.file_uploader(t(L, "enh_source"), type=["wav", "mp3", "ogg"], key="enh_src")

    if st.button(t(L, "enh_button"), key="enh_gen", type="primary"):
        _require_key()
        if not enh_file:
            st.error(t(L, "upload_error"))
            st.stop()
        with st.spinner(t(L, "enh_spinner")):
            result = vc.enhance(api_key, enh_file.read())
        st.success(t(L, "enh_success"))
        _show_audio(result, "Enhanced")

# ━━ Tab 7: Pipeline ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tabs[6]:
    st.header("Pipeline Workflow")
    st.caption(t(L, "pipe_caption"))

    pipe_options = [
        f"🔫 {t(L, 'pipe_sfx')}",
        f"🌧️ {t(L, 'pipe_amb')}",
        f"👹 {t(L, 'pipe_voice')}",
    ]
    pipe_mode = st.selectbox(t(L, "pipe_select"), pipe_options, key="pipe_mode")

    st.divider()

    if "SFX" in pipe_mode:
        st.subheader(t(L, "pipe_sfx_header"))
        sfx_prompt = st.text_area(
            t(L, "pipe_sfx_prompt"),
            placeholder=t(L, "pipe_sfx_placeholder"),
            key="pipe_sfx_prompt",
        )
        col1, col2 = st.columns(2)
        with col1:
            sfx_var_num = st.slider(t(L, "pipe_sfx_var_num"), 1, 3, 3, key="pipe_sfx_var")
        with col2:
            sfx_var_str = st.slider(t(L, "pipe_sfx_strength"), 0.0, 3.0, 1.0, 0.1, key="pipe_sfx_str")
        sfx_stereo = st.checkbox(t(L, "pipe_sfx_stereo"), value=True, key="pipe_sfx_stereo")

        if st.button(t(L, "pipe_run"), key="pipe_sfx_run", type="primary"):
            _require_key()
            progress = st.progress(0, t(L, "pipe_sfx_step1"))
            base = vc.text_to_sound(api_key, sfx_prompt, 1, "v2")
            progress.progress(33, t(L, "pipe_sfx_step2"))
            variants = vc.variation(api_key, base[0], sfx_var_num, sfx_var_str)
            all_audio = base + variants
            if sfx_stereo:
                progress.progress(66, t(L, "pipe_sfx_step3"))
                all_audio = [vc.mono_to_stereo(api_key, a) for a in all_audio]
            progress.progress(100, t(L, "pipe_done"))
            st.success(t(L, "pipe_sfx_success", n=len(all_audio)))
            _show_multi_audio(all_audio, "SFX")

    elif pipe_mode == pipe_options[1]:
        st.subheader(t(L, "pipe_amb_header"))
        amb_prompt = st.text_area(
            t(L, "pipe_amb_prompt"),
            placeholder=t(L, "pipe_amb_placeholder"),
            key="pipe_amb_prompt",
        )
        amb_stereo = st.checkbox(t(L, "pipe_amb_stereo"), value=True, key="pipe_amb_stereo")
        amb_loop = st.checkbox(t(L, "pipe_amb_loop"), value=True, key="pipe_amb_loop")

        if st.button(t(L, "pipe_run"), key="pipe_amb_run", type="primary"):
            _require_key()
            step = 1
            total = 1 + int(amb_stereo) + int(amb_loop)
            progress = st.progress(0, t(L, "pipe_amb_step_gen", s=step, t=total))
            audio = vc.text_to_sound(api_key, amb_prompt, 1, "v2")[0]
            if amb_stereo:
                step += 1
                progress.progress(int(step / total * 100), t(L, "pipe_amb_step_stereo", s=step, t=total))
                audio = vc.mono_to_stereo(api_key, audio)
            if amb_loop:
                step += 1
                progress.progress(int(step / total * 100), t(L, "pipe_amb_step_loop", s=step, t=total))
                audio = vc.looping(api_key, audio)
            progress.progress(100, t(L, "pipe_done"))
            st.success(t(L, "pipe_amb_success"))
            _show_audio(audio, "Ambience_Loop")

    elif pipe_mode == pipe_options[2]:
        st.subheader(t(L, "pipe_voice_header"))
        col1, col2 = st.columns(2)
        with col1:
            mv_src = st.file_uploader(t(L, "pipe_voice_source"), type=["wav", "mp3", "ogg"], key="pipe_mv_src")
        with col2:
            mv_ref = st.file_uploader(t(L, "pipe_voice_ref"), type=["wav", "mp3", "ogg"], key="pipe_mv_ref")
        col1, col2 = st.columns(2)
        with col1:
            mv_ratio = st.slider(t(L, "pipe_voice_ratio"), 0.0, 2.0, 1.0, 0.1, key="pipe_mv_ratio")
        with col2:
            mv_stereo = st.checkbox(t(L, "pipe_voice_stereo"), value=True, key="pipe_mv_stereo")

        if st.button(t(L, "pipe_run"), key="pipe_mv_run", type="primary"):
            _require_key()
            if not mv_src or not mv_ref:
                st.error(t(L, "upload_both_error"))
                st.stop()
            progress = st.progress(0, t(L, "pipe_voice_step1"))
            src_bytes = mv_src.read()
            ref_bytes = mv_ref.read()
            enhanced = vc.enhance(api_key, src_bytes)
            progress.progress(33, t(L, "pipe_voice_step2"))
            converted = vc.conversion(api_key, enhanced, ref_bytes, mv_ratio, False)
            if mv_stereo:
                progress.progress(66, t(L, "pipe_voice_step3"))
                converted = vc.mono_to_stereo(api_key, converted)
            progress.progress(100, t(L, "pipe_done"))
            st.success(t(L, "pipe_voice_success"))
            _show_audio(converted, "Monster_Voice")
