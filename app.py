"""Streamlit dashboard for Automatic Coin Detection & Counter."""

from __future__ import annotations

from typing import Any

import cv2
import pandas as pd
import streamlit as st

from src.config import (
    COURSE,
    PROJECT_NAME,
    PROJECT_TITLE,
    STUDENT_NAME,
    STUDENT_NIM,
    STUDY_PROGRAM,
    UNIVERSITY,
    DetectionConfig,
    default_config,
)
from src.pipeline import run_pipeline, stage_images_for_display
from src.utils import ImageValidationError, bgr_to_rgb, load_image_from_bytes

st.set_page_config(
    page_title=PROJECT_NAME,
    page_icon="🪙",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_session_state() -> None:
    if "config" not in st.session_state:
        st.session_state.config = default_config()
    if "result" not in st.session_state:
        st.session_state.result = None
    if "error_message" not in st.session_state:
        st.session_state.error_message = None


def _reset_parameters() -> None:
    st.session_state.config = default_config()
    st.session_state.result = None
    st.session_state.error_message = None


def _render_header() -> None:
    st.markdown(
        f"""
        <div style="padding: 0.5rem 0 1rem 0;">
            <h1 style="margin-bottom: 0.2rem;">{PROJECT_NAME}</h1>
            <p style="color: #555; margin: 0;">Digital Image Processing Laboratory</p>
            <p style="color: #666; margin-top: 0.4rem; font-size: 0.95rem;">
                {PROJECT_TITLE}
            </p>
            <p style="color: #777; font-size: 0.85rem; margin-top: 0.3rem;">
                {STUDENT_NAME} ({STUDENT_NIM}) · {STUDY_PROGRAM} · {UNIVERSITY} · {COURSE}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_sidebar():
    st.sidebar.header("Konfigurasi Deteksi")
    uploaded = st.sidebar.file_uploader(
        "Upload gambar koin (JPG / JPEG / PNG)",
        type=["jpg", "jpeg", "png"],
        help="Unggah foto atau gambar sintetik yang berisi objek koin.",
    )

    st.sidebar.subheader("Preprocessing")
    blur_kernel = st.sidebar.slider(
        "Gaussian Blur kernel",
        min_value=1,
        max_value=31,
        value=int(st.session_state.config.blur_kernel_size),
        step=2,
        help="Harus ganjil. Kernel lebih besar = lebih halus, detail berkurang.",
    )

    st.sidebar.subheader("Thresholding")
    threshold_method = st.sidebar.selectbox(
        "Metode thresholding",
        options=["otsu", "adaptive"],
        index=0 if st.session_state.config.threshold_method == "otsu" else 1,
        help="Otsu: global otomatis. Adaptive: cocok untuk pencahayaan tidak merata.",
    )
    foreground_polarity = st.sidebar.selectbox(
        "Foreground polarity",
        options=["dark", "light"],
        index=0 if st.session_state.config.foreground_polarity == "dark" else 1,
        help="'dark' jika koin lebih gelap dari latar; 'light' jika sebaliknya.",
    )
    adaptive_block = st.sidebar.slider(
        "Adaptive block size",
        min_value=3,
        max_value=51,
        value=int(st.session_state.config.adaptive_block_size),
        step=2,
        help="Hanya dipakai saat metode = adaptive. Harus ganjil >= 3.",
    )
    adaptive_c = st.sidebar.slider(
        "Adaptive C",
        min_value=-10.0,
        max_value=10.0,
        value=float(st.session_state.config.adaptive_c),
        step=0.5,
    )

    st.sidebar.subheader("Morphology")
    morph_kernel = st.sidebar.slider(
        "Morphology kernel",
        min_value=1,
        max_value=21,
        value=int(st.session_state.config.morph_kernel_size),
        step=2,
    )
    morph_iterations = st.sidebar.slider(
        "Morphology iterations",
        min_value=1,
        max_value=8,
        value=int(st.session_state.config.morph_iterations),
    )

    st.sidebar.subheader("Filter Objek")
    min_area = st.sidebar.number_input(
        "Minimum object area",
        min_value=0.0,
        value=float(st.session_state.config.min_area),
        step=50.0,
    )
    max_area = st.sidebar.number_input(
        "Maximum object area (0 = unlimited)",
        min_value=0.0,
        value=float(st.session_state.config.max_area),
        step=100.0,
    )
    min_circularity = st.sidebar.slider(
        "Minimum circularity",
        min_value=0.0,
        max_value=1.0,
        value=float(st.session_state.config.min_circularity),
        step=0.01,
        help="Lingkaran sempurna ≈ 1.0. Turunkan jika koin sedikit elips.",
    )

    col_a, col_b = st.sidebar.columns(2)
    process_clicked = col_a.button("Proses Gambar", type="primary", use_container_width=True)
    reset_clicked = col_b.button("Reset Parameter", use_container_width=True)

    if reset_clicked:
        _reset_parameters()
        st.rerun()

    config = DetectionConfig(
        blur_kernel_size=blur_kernel,
        threshold_method=threshold_method,
        foreground_polarity=foreground_polarity,
        adaptive_block_size=adaptive_block,
        adaptive_c=adaptive_c,
        morph_kernel_size=morph_kernel,
        morph_iterations=morph_iterations,
        min_area=min_area,
        max_area=max_area,
        min_circularity=min_circularity,
    )
    st.session_state.config = config

    return uploaded, process_clicked, config


def _metric_value(value: Any, digits: int | None = None) -> str:
    if value is None:
        return "N/A"
    if digits is not None and isinstance(value, (int, float)):
        return f"{value:.{digits}f}"
    return str(value)


def _render_metrics(result) -> None:
    metrics = result.metrics()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Coins Detected", metrics["coin_count"])
    c2.metric("Image Resolution", metrics["resolution"])
    c3.metric("Processing Time (s)", _metric_value(metrics["processing_time_sec"], 4))
    c4.metric(
        "Average Circularity",
        _metric_value(metrics["average_circularity"], 4),
    )


def _render_comparison(result) -> None:
    st.subheader("Image Comparison")
    left, right = st.columns(2)
    left.image(bgr_to_rgb(result.original_bgr), caption="Original Image", use_container_width=True)
    right.image(bgr_to_rgb(result.annotated), caption="Detection Result", use_container_width=True)


def _render_pipeline_stages(result) -> None:
    st.subheader("Processing Pipeline")
    stages = stage_images_for_display(result)
    labels = [
        ("original", "1. Original Image"),
        ("grayscale", "2. Grayscale"),
        ("blur", "3. Gaussian Blur"),
        ("binary", "4. Binary Threshold"),
        ("morph", "5. Morphological Processing"),
        ("annotated", "6. Final Detection"),
    ]
    for i in range(0, len(labels), 3):
        cols = st.columns(3)
        for col, (key, title) in zip(cols, labels[i : i + 3]):
            with col:
                st.markdown(f"**{title}**")
                st.caption(result.stage_descriptions.get(key, ""))
                st.image(bgr_to_rgb(stages[key]), use_container_width=True)


def _render_details(result) -> None:
    st.subheader("Detection Details")
    rows = result.candidates_table_rows()
    if not rows:
        st.info("Tidak ada objek koin yang memenuhi kriteria filter.")
        return

    detail_cols = ["Coin ID", "Area", "Perimeter", "Circularity", "Center X", "Center Y"]
    frame = pd.DataFrame(rows)[detail_cols]
    st.dataframe(frame, use_container_width=True, hide_index=True)

    csv_bytes = frame.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Export CSV",
        data=csv_bytes,
        file_name="coin_detection_results.csv",
        mime="text/csv",
    )


def _render_parameters(config: DetectionConfig) -> None:
    with st.expander("Parameter Algoritma Aktif", expanded=False):
        st.json(config.to_dict())


def _encode_png(image_bgr) -> bytes:
    ok, buffer = cv2.imencode(".png", image_bgr)
    if not ok:
        raise RuntimeError("Gagal mengencode gambar hasil deteksi.")
    return buffer.tobytes()


def _render_footer() -> None:
    st.markdown("---")
    st.markdown(
        f"""
        <div style="text-align: center; color: #777; font-size: 0.85rem;">
            <p><strong>{PROJECT_NAME}</strong> — Project UAS {COURSE}</p>
            <p>{STUDENT_NAME} · NIM {STUDENT_NIM} · {UNIVERSITY}</p>
            <p>Teknologi: Python · OpenCV · NumPy · Pillow · Streamlit · Pandas · Pytest</p>
            <p>Pendekatan: Classical Image Processing (tanpa deep learning)</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    _init_session_state()
    _render_header()
    uploaded, process_clicked, config = _render_sidebar()

    if uploaded is None:
        st.info(
            "Unggah gambar koin melalui sidebar, atur parameter bila perlu, "
            "lalu klik **Proses Gambar**."
        )
        st.markdown(
            """
            **Pipeline singkat:**
            Image Acquisition → Grayscale → Gaussian Blur → Thresholding →
            Morphological Operations → Contour Detection → Filtering → Coin Counting
            """
        )
        _render_footer()
        return

    if process_clicked or st.session_state.result is None:
        try:
            image_bytes = uploaded.getvalue()
            image_bgr = load_image_from_bytes(image_bytes, filename=uploaded.name)
            result = run_pipeline(image_bgr, config=config)
            st.session_state.result = result
            st.session_state.error_message = None
        except ImageValidationError as exc:
            st.session_state.result = None
            st.session_state.error_message = str(exc)
        except ValueError as exc:
            st.session_state.result = None
            st.session_state.error_message = str(exc)
        except Exception as exc:  # noqa: BLE001 — surface unexpected runtime errors in UI
            st.session_state.result = None
            st.session_state.error_message = f"Terjadi kesalahan pemrosesan: {exc}"

    if st.session_state.error_message:
        st.error(st.session_state.error_message)
        _render_footer()
        return

    result = st.session_state.result
    if result is None:
        st.warning("Belum ada hasil. Klik **Proses Gambar**.")
        _render_footer()
        return

    _render_metrics(result)
    _render_comparison(result)
    _render_pipeline_stages(result)
    _render_details(result)
    _render_parameters(result.config)

    st.download_button(
        "Download Detection Result (PNG)",
        data=_encode_png(result.annotated),
        file_name="coin_detection_result.png",
        mime="image/png",
    )

    _render_footer()


if __name__ == "__main__":
    main()
