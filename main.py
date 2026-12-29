
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

from core.compress import compress_file
from core.detector import detect_file
from core.strategy import choose_strategy
from core.verify import decompress_file
from processing.archive import decompress_folder_archive


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DFC | Dynamic File Compression",
    page_icon="🗜️",
    layout="wide"
)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def human(size):
    size = float(size)

    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024 or unit == "TB":
            return f"{size:.2f} {unit}"

        size /= 1024


def save_upload(upload, directory):
    safe_name = Path(upload.name).name
    path = Path(directory) / safe_name
    path.write_bytes(upload.getvalue())
    return path


# --------------------------------------------------
# APPLICATION HEADER
# --------------------------------------------------

st.title("🗜️ Dynamic File Compression Utility")

st.caption(
    "Content-aware compression • "
    "Integrity verification • Performance insights"
)


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Compress",
        "Decompress",
        "Analytics",
        "Algorithm visualizer",
        "About"
    ]
)


# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

if page == "Overview":

    st.subheader(
        "A smarter way to manage compressed data"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Compression codecs",
        "5"
    )

    col2.metric(
        "Integrity",
        "SHA-256"
    )

    col3.metric(
        "Interfaces",
        "CLI + API + UI"
    )

    st.markdown("""
    Dynamic File Compression Utility (DFC) analyses
    file characteristics, selects a suitable compression
    codec and records metadata for integrity verification.

    ### Real-world applications

    - CI/CD artifact packing
    - Log archiving
    - Data-lake cold storage
    - Edge-gateway data uploads
    - Analytics exports
    - Backup workflows
    """)

    st.info(
        "Choose Compress to process a real file. "
        "Pre-compressed formats are stored without "
        "recompressing them."
    )

    st.subheader("Compression workflow")

    st.code("""
Input File
    ↓
Content Detection
    ↓
Strategy Selection
    ↓
Compression Engine
    ↓
SHA-256 Metadata
    ↓
Compressed Output
    """)


# --------------------------------------------------
# COMPRESS
# --------------------------------------------------

elif page == "Compress":

    st.subheader("Compress a file")

    upload = st.file_uploader(
        "Choose a file",
        key="compress_upload"
    )

    mode = st.selectbox(
        "Compression mode",
        [
            "auto",
            "fast",
            "balanced",
            "max",
            "ndjson"
        ]
    )

    codec = st.selectbox(
        "Codec override",
        [
            "Automatic",
            "zstd",
            "gzip",
            "bz2",
            "lzma",
            "brotli",
            "store"
        ]
    )

    workers = st.slider(
        "Parallel Zstandard workers",
        min_value=0,
        max_value=8,
        value=0
    )

    if upload and st.button(
        "Compress file",
        type="primary"
    ):

        with tempfile.TemporaryDirectory() as td:

            try:

                source = save_upload(
                    upload,
                    td
                )

                with st.spinner(
                    "Compressing your file..."
                ):

                    result = compress_file(
                        source=source,
                        mode=mode,
                        codec=(
                            None
                            if codec == "Automatic"
                            else codec
                        ),
                        workers=workers
                    )

                output = Path(
                    result["output_path"]
                )

                manifest = Path(
                    result["manifest_path"]
                )

                st.success(
                    "Compression completed successfully."
                )

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Original size",
                    human(result["original_size"])
                )

                col2.metric(
                    "Compressed size",
                    human(result["compressed_size"])
                )

                col3.metric(
                    "Space saved",
                    f"{result['space_saved_percent']:.2f}%"
                )

                st.write(
                    f"**Codec:** {result['codec']}"
                )

                st.write(
                    f"**Compression level:** {result['level']}"
                )

                st.write(
                    f"**Parallel processing:** "
                    f"{result['parallel']}"
                )

                st.download_button(
                    "Download compressed file",
                    data=output.read_bytes(),
                    file_name=output.name,
                    mime="application/octet-stream"
                )

                st.download_button(
                    "Download DFC manifest",
                    data=manifest.read_bytes(),
                    file_name=manifest.name,
                    mime="application/json"
                )

            except Exception as error:

                st.error(
                    f"Compression failed: {error}"
                )


# --------------------------------------------------
# DECOMPRESS
# --------------------------------------------------

elif page == "Decompress":

    st.subheader(
        "Decompress and verify"
    )

    upload = st.file_uploader(
        "Choose a compressed file",
        key="decompress_upload"
    )

    manifest_upload = st.file_uploader(
        "Upload its DFC manifest (optional)",
        type=["json"],
        key="manifest_upload"
    )

    st.caption(
        "Supported extensions: .zst, .gz, .bz2, "
        ".xz, .br, .store and .tar.zst"
    )

    if upload and st.button(
        "Decompress",
        type="primary"
    ):

        with tempfile.TemporaryDirectory() as td:

            try:

                source = save_upload(
                    upload,
                    td
                )

                # Save the manifest using the exact
                # sidecar filename expected by verify.py.

                if manifest_upload:

                    manifest_path = Path(
                        str(source) + ".dfc.json"
                    )

                    manifest_path.write_bytes(
                        manifest_upload.getvalue()
                    )

                # ARCHIVE DECOMPRESSION

                if upload.name.lower().endswith(".tar.zst"):

                    result = decompress_folder_archive(
                        source,
                        Path(td) / "restored"
                    )

                    st.success(
                        "Archive extracted successfully."
                    )

                    st.info(
                        "The extracted files are available "
                        "inside the application's temporary "
                        "session storage. Use the CLI workflow "
                        "to access the restored folder locally."
                    )

                # NORMAL FILE DECOMPRESSION

                else:

                    result = decompress_file(
                        source,
                        Path(td) / "restored_output",
                        overwrite=True
                    )

                    output = Path(
                        result["output_path"]
                    )

                    st.success(
                        "Decompression completed."
                    )

                    if result["verified"]:

                        st.success(
                            "SHA-256 checksum and original "
                            "file size verified successfully."
                        )

                    else:

                        st.warning(
                            "The file was decompressed, but "
                            "integrity could not be confirmed. "
                            "Upload the matching DFC manifest "
                            "to perform verification."
                        )

                    st.download_button(
                        "Download restored file",
                        data=output.read_bytes(),
                        file_name="restored_file",
                        mime="application/octet-stream"
                    )

            except Exception as error:

                st.error(
                    f"Decompression failed: {error}"
                )


# --------------------------------------------------
# ANALYTICS
# --------------------------------------------------

elif page == "Analytics":

    st.subheader(
        "Operation telemetry"
    )

    telemetry_path = Path(
        "telemetry/operations.csv"
    )

    if (
        telemetry_path.exists()
        and telemetry_path.stat().st_size > 0
    ):

        try:

            dataframe = pd.read_csv(
                telemetry_path
            )

            if dataframe.empty:

                st.info(
                    "No operation records found."
                )

            else:

                st.dataframe(
                    dataframe,
                    use_container_width=True
                )

                if {
                    "codec",
                    "space_saved_percent"
                }.issubset(dataframe.columns):

                    chart = px.box(
                        dataframe,
                        x="codec",
                        y="space_saved_percent",
                        title="Space saved by codec"
                    )

                    st.plotly_chart(
                        chart,
                        use_container_width=True
                    )

        except Exception as error:

            st.error(
                f"Unable to read telemetry data: {error}"
            )

    else:

        st.info(
            "No telemetry records are available yet. "
            "Run compression to generate operation records."
        )


# --------------------------------------------------
# ALGORITHM VISUALIZER
# --------------------------------------------------

elif page == "Algorithm visualizer":

    st.subheader(
        "Content-aware strategy visualizer"
    )

    upload = st.file_uploader(
        "Choose a file to inspect",
        key="visualizer_upload"
    )

    if upload:

        with tempfile.TemporaryDirectory() as td:

            try:

                source = save_upload(
                    upload,
                    td
                )

                detection = detect_file(
                    source
                )

                plan = choose_strategy(
                    source,
                    "auto",
                    detection
                )

                st.subheader(
                    "File detection results"
                )

                st.json(
                    detection
                )

                st.subheader(
                    "Selected compression strategy"
                )

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Selected codec",
                    plan.codec
                )

                col2.metric(
                    "Compression level",
                    plan.level
                )

                col3.metric(
                    "Chunk size",
                    human(plan.chunk_size)
                )

                if detection["is_precompressed"]:

                    st.warning(
                        "The file is already compressed or "
                        "belongs to a pre-compressed format. "
                        "DFC will store it without recompression."
                    )

            except Exception as error:

                st.error(
                    f"File analysis failed: {error}"
                )


# --------------------------------------------------
# ABOUT
# --------------------------------------------------

elif page == "About":

    st.subheader(
        "About Dynamic File Compression Utility"
    )

    st.markdown("""
    **DFC** is a modular Python-based lossless
    compression utility.

    ### Core architecture

    Detector → Strategy → Compressor → Verifier → Metadata

    ### Technology

    - Python
    - Streamlit
    - Pandas
    - Plotly
    - Zstandard
    - Brotli
    - gzip
    - bzip2
    - LZMA

    ### Real-world applications

    - CI artifact packing
    - Log archiving
    - Data-lake cold storage
    - Edge gateway uploads
    - Analytics exports
    - Backup rotation

    ### Future extensions

    - Cloud streaming
    - AES-GCM encryption
    - Content-defined deduplication
    - Indexed random-access frames
    - Hardware acceleration

    These future extensions are not yet implemented
    in this version.
    """)
    
