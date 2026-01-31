"""VARCO Sound Factory – Streamlit UI for indie game sound production."""

import io
import os
import zipfile
import streamlit as st
import varco_client as vc
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Sound Factory", page_icon="🎮", layout="wide")

# ── Sidebar: API Key ───────────────────────────────────────────
with st.sidebar:
    st.title("Sound Factory")
    st.caption("VARCO Sound API Tool for Indie Game Dev")
    env_key = os.getenv("VARCO_API_KEY", "")
    api_key = st.text_input("VARCO API Key", value=env_key, type="password").strip()
    if not api_key:
        st.warning("API 키를 입력하세요.")
    st.divider()
    st.markdown(
        "**Pipeline Tips**\n"
        "- SFX: Text to Sound → Variation → Mono to Stereo\n"
        "- Ambience: Text to Sound → Mono to Stereo → Looping\n"
        "- Voice: Enhance → Conversion → Mono to Stereo"
    )


def _require_key():
    if not api_key:
        st.error("사이드바에서 API 키를 입력해 주세요.")
        st.stop()


def _show_audio(audio_bytes: bytes, label: str = "Result", idx: int = 0):
    st.audio(audio_bytes, format="audio/wav")
    st.download_button(
        f"💾 {label} 다운로드",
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
            "📦 전체 ZIP 다운로드",
            data=buf.getvalue(),
            file_name=f"{label.lower()}_all.zip",
            mime="application/zip",
            key=f"zip_{label}",
        )


# ── Tabs ───────────────────────────────────────────────────────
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
    st.caption("텍스트 프롬프트로 SFX / 앰비언스를 생성합니다.")

    prompt = st.text_area(
        "프롬프트",
        placeholder="예: Rapid automatic rifle gunfire with shell casings hitting concrete",
        height=100,
    )
    col1, col2 = st.columns(2)
    with col1:
        num_sample = st.slider("생성 샘플 수", 1, 3, 1, key="tts_num")
    with col2:
        version = st.selectbox("모델 버전", ["v2", "v1"], key="tts_ver")

    if st.button("생성", key="tts_gen", type="primary"):
        _require_key()
        with st.spinner("사운드 생성 중..."):
            results = vc.text_to_sound(api_key, prompt, num_sample, version)
        st.success(f"{len(results)}개 샘플 생성 완료")
        _show_multi_audio(results, "TextToSound")

# ━━ Tab 2: Variation ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tabs[1]:
    st.header("Variation")
    st.caption("원본 사운드의 톤을 유지하면서 변형 버전을 생성합니다.")

    src_file = st.file_uploader("원본 오디오", type=["wav", "mp3", "ogg"], key="var_src")
    col1, col2 = st.columns(2)
    with col1:
        var_num = st.slider("변형 수", 1, 3, 1, key="var_num")
    with col2:
        var_str = st.slider("변화 강도", 0.0, 3.0, 1.0, 0.1, key="var_str")

    with st.expander("영역 지정 (선택)"):
        var_begin = st.number_input("시작 (초)", 0.0, step=0.1, key="var_begin")
        var_end = st.number_input("끝 (초)", 0.0, step=0.1, key="var_end")

    if st.button("변형 생성", key="var_gen", type="primary"):
        _require_key()
        if not src_file:
            st.error("오디오 파일을 업로드하세요.")
            st.stop()
        inc_begin = var_begin if var_end > var_begin else None
        inc_end = var_end if var_end > var_begin else None
        with st.spinner("변형 생성 중..."):
            results = vc.variation(
                api_key, src_file.read(), var_num, var_str, inc_begin, inc_end
            )
        st.success(f"{len(results)}개 변형 생성 완료")
        _show_multi_audio(results, "Variation")

# ━━ Tab 3: Mono to Stereo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tabs[2]:
    st.header("Mono to Stereo")
    st.caption("모노 오디오를 입체적인 스테레오로 확장합니다.")

    m2s_file = st.file_uploader("모노 오디오", type=["wav", "mp3", "ogg"], key="m2s_src")

    if st.button("스테레오 변환", key="m2s_gen", type="primary"):
        _require_key()
        if not m2s_file:
            st.error("오디오 파일을 업로드하세요.")
            st.stop()
        with st.spinner("스테레오 변환 중..."):
            result = vc.mono_to_stereo(api_key, m2s_file.read())
        st.success("변환 완료")
        _show_audio(result, "Stereo")

# ━━ Tab 4: Looping ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tabs[3]:
    st.header("Looping")
    st.caption("끊김 없이 무한 반복 재생 가능한 루프 사운드를 생성합니다.")

    loop_file = st.file_uploader("오디오 파일", type=["wav", "mp3", "ogg"], key="loop_src")

    with st.expander("보존 영역 지정 (선택)"):
        loop_begin = st.number_input("시작 (초)", 0.0, step=0.1, key="loop_begin")
        loop_end = st.number_input("끝 (초)", 0.0, step=0.1, key="loop_end")

    if st.button("루프 생성", key="loop_gen", type="primary"):
        _require_key()
        if not loop_file:
            st.error("오디오 파일을 업로드하세요.")
            st.stop()
        p_begin = loop_begin if loop_end > loop_begin else None
        p_end = loop_end if loop_end > loop_begin else None
        with st.spinner("루프 생성 중..."):
            result = vc.looping(api_key, loop_file.read(), p_begin, p_end)
        st.success("루프 생성 완료")
        _show_audio(result, "Loop")

# ━━ Tab 5: Conversion ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tabs[4]:
    st.header("Conversion")
    st.caption("소스 오디오를 레퍼런스 스타일로 변환합니다. (몬스터/크리쳐 보이스 등)")

    col1, col2 = st.columns(2)
    with col1:
        conv_src = st.file_uploader("소스 오디오 (대사 녹음)", type=["wav", "mp3", "ogg"], key="conv_src")
    with col2:
        conv_ref = st.file_uploader("레퍼런스 오디오 (목표 스타일)", type=["wav", "mp3", "ogg"], key="conv_ref")

    col1, col2 = st.columns(2)
    with col1:
        conv_ratio = st.slider("변환 비율", 0.0, 2.0, 1.0, 0.1, key="conv_ratio")
    with col2:
        conv_enhance = st.checkbox("소스 노이즈 제거 (Enhance)", key="conv_enh")

    if st.button("변환", key="conv_gen", type="primary"):
        _require_key()
        if not conv_src or not conv_ref:
            st.error("소스와 레퍼런스 오디오를 모두 업로드하세요.")
            st.stop()
        with st.spinner("보이스 변환 중..."):
            result = vc.conversion(
                api_key, conv_src.read(), conv_ref.read(), conv_ratio, conv_enhance
            )
        st.success("변환 완료")
        _show_audio(result, "Converted")

# ━━ Tab 6: Enhance ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tabs[5]:
    st.header("Enhance")
    st.caption("배경 잡음을 제거하고 음질을 향상시킵니다.")

    enh_file = st.file_uploader("오디오 파일", type=["wav", "mp3", "ogg"], key="enh_src")

    if st.button("노이즈 제거", key="enh_gen", type="primary"):
        _require_key()
        if not enh_file:
            st.error("오디오 파일을 업로드하세요.")
            st.stop()
        with st.spinner("노이즈 제거 중..."):
            result = vc.enhance(api_key, enh_file.read())
        st.success("노이즈 제거 완료")
        _show_audio(result, "Enhanced")

# ━━ Tab 7: Pipeline ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tabs[6]:
    st.header("Pipeline Workflow")
    st.caption("여러 API를 순차적으로 연결하여 최종 에셋을 생성합니다.")

    pipe_mode = st.selectbox("파이프라인 선택", [
        "🔫 SFX 라이브러리: Text to Sound → Variation → Mono to Stereo",
        "🌧️ 앰비언스 루프: Text to Sound → Mono to Stereo → Looping",
        "👹 몬스터 보이스: Enhance → Conversion → Mono to Stereo",
    ], key="pipe_mode")

    st.divider()

    # ── Pipeline 1: SFX Library ──
    if "SFX" in pipe_mode:
        st.subheader("SFX 라이브러리 생성")
        sfx_prompt = st.text_area(
            "프롬프트",
            placeholder="예: Heavy shotgun blast with deep bass reverb",
            key="pipe_sfx_prompt",
        )
        col1, col2 = st.columns(2)
        with col1:
            sfx_var_num = st.slider("Variation 수", 1, 3, 3, key="pipe_sfx_var")
        with col2:
            sfx_var_str = st.slider("변화 강도", 0.0, 3.0, 1.0, 0.1, key="pipe_sfx_str")
        sfx_stereo = st.checkbox("Mono to Stereo 적용", value=True, key="pipe_sfx_stereo")

        if st.button("파이프라인 실행", key="pipe_sfx_run", type="primary"):
            _require_key()
            progress = st.progress(0, "Step 1/3: 사운드 생성 중...")
            base = vc.text_to_sound(api_key, sfx_prompt, 1, "v2")
            progress.progress(33, "Step 2/3: Variation 생성 중...")
            variants = vc.variation(api_key, base[0], sfx_var_num, sfx_var_str)
            all_audio = base + variants
            if sfx_stereo:
                progress.progress(66, "Step 3/3: 스테레오 변환 중...")
                all_audio = [vc.mono_to_stereo(api_key, a) for a in all_audio]
            progress.progress(100, "완료!")
            st.success(f"{len(all_audio)}개 SFX 에셋 생성 완료")
            _show_multi_audio(all_audio, "SFX")

    # ── Pipeline 2: Ambience Loop ──
    elif "앰비언스" in pipe_mode:
        st.subheader("앰비언스 루프 생성")
        amb_prompt = st.text_area(
            "프롬프트",
            placeholder="예: Distant artillery fire with rain in a ruined city",
            key="pipe_amb_prompt",
        )
        amb_stereo = st.checkbox("Mono to Stereo 적용", value=True, key="pipe_amb_stereo")
        amb_loop = st.checkbox("Looping 적용", value=True, key="pipe_amb_loop")

        if st.button("파이프라인 실행", key="pipe_amb_run", type="primary"):
            _require_key()
            step = 1
            total = 1 + int(amb_stereo) + int(amb_loop)
            progress = st.progress(0, f"Step {step}/{total}: 사운드 생성 중...")
            audio = vc.text_to_sound(api_key, amb_prompt, 1, "v2")[0]
            if amb_stereo:
                step += 1
                progress.progress(int(step / total * 100), f"Step {step}/{total}: 스테레오 변환 중...")
                audio = vc.mono_to_stereo(api_key, audio)
            if amb_loop:
                step += 1
                progress.progress(int(step / total * 100), f"Step {step}/{total}: 루프 생성 중...")
                audio = vc.looping(api_key, audio)
            progress.progress(100, "완료!")
            st.success("앰비언스 루프 생성 완료")
            _show_audio(audio, "Ambience_Loop")

    # ── Pipeline 3: Monster Voice ──
    elif "몬스터" in pipe_mode:
        st.subheader("몬스터 보이스 생성")
        col1, col2 = st.columns(2)
        with col1:
            mv_src = st.file_uploader("대사 녹음 (소스)", type=["wav", "mp3", "ogg"], key="pipe_mv_src")
        with col2:
            mv_ref = st.file_uploader("레퍼런스 (몬스터 음색)", type=["wav", "mp3", "ogg"], key="pipe_mv_ref")
        col1, col2 = st.columns(2)
        with col1:
            mv_ratio = st.slider("변환 비율", 0.0, 2.0, 1.0, 0.1, key="pipe_mv_ratio")
        with col2:
            mv_stereo = st.checkbox("Mono to Stereo 적용", value=True, key="pipe_mv_stereo")

        if st.button("파이프라인 실행", key="pipe_mv_run", type="primary"):
            _require_key()
            if not mv_src or not mv_ref:
                st.error("소스와 레퍼런스 오디오를 모두 업로드하세요.")
                st.stop()
            total = 2 + int(mv_stereo)
            progress = st.progress(0, "Step 1: Enhance (노이즈 제거) 중...")
            src_bytes = mv_src.read()
            ref_bytes = mv_ref.read()
            enhanced = vc.enhance(api_key, src_bytes)
            progress.progress(33, "Step 2: Conversion (스타일 변환) 중...")
            converted = vc.conversion(api_key, enhanced, ref_bytes, mv_ratio, False)
            if mv_stereo:
                progress.progress(66, "Step 3: Mono to Stereo 변환 중...")
                converted = vc.mono_to_stereo(api_key, converted)
            progress.progress(100, "완료!")
            st.success("몬스터 보이스 생성 완료")
            _show_audio(converted, "Monster_Voice")
