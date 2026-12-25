"""
AI StudyMate — Document Q&A + Learning Companion.

Main Streamlit application combining:
  - Day 1 Technical Foundation: Real PDF upload & PyMuPDF page-wise text extraction.
  - Session 3 Frontend Milestone: Complete 5-section Streamlit SaaS-style interface
    (Sidebar PDF Upload, Chat Q&A, Summary, Interactive Quiz, Progress Dashboard).

Built strictly with native Streamlit components (no HTML, CSS, or JavaScript).
"""

from pathlib import Path
import streamlit as st

from pdf_processor import PDFProcessingError, process_pdf_bytes
from components.chat import render_chat_tab
from components.summary import render_summary_tab
from components.quiz import render_quiz_tab
from components.dashboard import render_dashboard_tab


# ---------------------------------------------------------------------------
# Brand Logo Asset Paths (native Streamlit image integration)
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
LOGO_DIR = BASE_DIR / "assets" / "logo"
PRIMARY_LOGO_PATH = LOGO_DIR / "studymate_primary.png"
ICON_LOGO_PATH = LOGO_DIR / "studymate_icon.png"


# ---------------------------------------------------------------------------
# Page Configuration (must be the first Streamlit command in app.py)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI StudyMate — Document Learning Companion",
    page_icon=str(ICON_LOGO_PATH) if ICON_LOGO_PATH.exists() else "📘",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------------------------
def initialize_session_state() -> None:
    """Create default keys in st.session_state so data persists across tabs."""
    defaults = {
        "uploaded_pdf_bytes": None,
        "uploaded_filename": None,
        "extracted_pages": [],
        "pdf_summary": None,
        "processing_status": "No document uploaded",
        "processing_error": None,
        "chat_history": [],
        "summary_generated": False,
        "quiz_generated": False,
        "quiz_submitted": False,
        "quiz_selections": {},
        "quiz_score": None,
        "quiz_total": 5,
        "session_quiz_attempts": 0,
        "uploader_key_version": 0,
        "uploader_had_file": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_document_state() -> None:
    """Clear the active PDF and reset document-dependent states cleanly."""
    st.session_state["uploaded_pdf_bytes"] = None
    st.session_state["uploaded_filename"] = None
    st.session_state["extracted_pages"] = []
    st.session_state["pdf_summary"] = None
    st.session_state["processing_status"] = "No document uploaded"
    st.session_state["processing_error"] = None
    st.session_state["chat_history"] = []
    st.session_state["summary_generated"] = False
    st.session_state["uploader_had_file"] = False
    # Incrementing the widget key cleanly clears st.file_uploader.
    st.session_state["uploader_key_version"] += 1


# ---------------------------------------------------------------------------
# Sidebar — Section 1: PDF Upload & Real PyMuPDF Processing
# ---------------------------------------------------------------------------
def render_sidebar() -> None:
    """Render the branding, PDF uploader, processing actions, and status panel."""
    with st.sidebar:
        if ICON_LOGO_PATH.exists():
            pad_left, logo_col, pad_right = st.columns([0.35, 1.3, 0.35])
            with logo_col:
                st.image(str(ICON_LOGO_PATH), width="stretch")
        else:
            st.title("AI StudyMate")
        st.caption(
            "Your AI-Powered Document Learning Companion. "
            "Upload study PDFs, inspect extracted text, and explore your learning workspace."
        )
        st.divider()

        st.markdown("### 1. Upload Study Document")
        uploader_key = f"pdf_uploader_{st.session_state['uploader_key_version']}"
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=["pdf"],
            key=uploader_key,
            help="Only PDF files (.pdf) are supported. Files are processed in memory.",
        )

        # Synchronize upload status whenever the user picks or removes a file.
        if uploaded_file is not None:
            is_pdf_extension = uploaded_file.name.lower().endswith(".pdf")
            if not is_pdf_extension:
                st.error("Invalid file type. Please upload a PDF (.pdf) file only.")
                st.session_state["processing_status"] = "Processing failed"
                st.session_state["processing_error"] = "Only .pdf files are allowed."
            else:
                st.session_state["uploader_had_file"] = True
                file_bytes = uploaded_file.getvalue()
                # If a different file is selected, move status back to "PDF uploaded".
                if (
                    uploaded_file.name != st.session_state.get("uploaded_filename")
                    or file_bytes != st.session_state.get("uploaded_pdf_bytes")
                ):
                    st.session_state["uploaded_pdf_bytes"] = file_bytes
                    st.session_state["uploaded_filename"] = uploaded_file.name
                    st.session_state["extracted_pages"] = []
                    st.session_state["pdf_summary"] = None
                    st.session_state["processing_status"] = "PDF uploaded"
                    st.session_state["processing_error"] = None
                    st.session_state["chat_history"] = []
                    st.session_state["summary_generated"] = False
        elif st.session_state.get("uploader_had_file", False):
            # User removed file directly inside the uploader widget.
            reset_document_state()

        # Action buttons.
        process_disabled = uploaded_file is None or not uploaded_file.name.lower().endswith(".pdf")
        process_clicked = st.button(
            "Process Document",
            type="primary",
            width="stretch",
            disabled=process_disabled,
            key="process_document_btn",
        )
        clear_clicked = st.button(
            "Clear Document",
            width="stretch",
            disabled=st.session_state.get("uploaded_filename") is None,
            key="clear_document_btn",
        )

        if clear_clicked:
            reset_document_state()
            st.toast("Document cleared from session.", icon="🗑️")
            st.rerun()

        if process_clicked and uploaded_file is not None:
            st.session_state["processing_status"] = "Processing"
            st.session_state["processing_error"] = None

            with st.status("Processing PDF with PyMuPDF...", expanded=True) as status_box:
                st.write(f"Reading **{uploaded_file.name}** in memory...")
                try:
                    raw_bytes = uploaded_file.getvalue()
                    summary_result = process_pdf_bytes(raw_bytes, filename=uploaded_file.name)

                    st.write(
                        f"Extracted text from **{summary_result['total_pages']}** page(s)."
                    )
                    st.session_state["uploaded_pdf_bytes"] = raw_bytes
                    st.session_state["uploaded_filename"] = uploaded_file.name
                    st.session_state["extracted_pages"] = summary_result["pages"]
                    st.session_state["pdf_summary"] = summary_result
                    st.session_state["processing_status"] = "Successfully processed"
                    st.session_state["processing_error"] = None

                    if summary_result["needs_ocr"]:
                        status_box.update(
                            label="Processed — No Extractable Text (OCR Needed)",
                            state="complete",
                        )
                    else:
                        status_box.update(
                            label="Successfully processed!",
                            state="complete",
                        )
                    st.toast("PDF processed successfully!", icon="✅")

                except PDFProcessingError as exc:
                    st.session_state["extracted_pages"] = []
                    st.session_state["pdf_summary"] = None
                    st.session_state["processing_status"] = "Processing failed"
                    st.session_state["processing_error"] = str(exc)
                    status_box.update(label="Processing failed", state="error")
                    st.error(str(exc))

        st.divider()

        # Document status summary panel.
        st.markdown("### Document Status")
        status = st.session_state["processing_status"]
        filename = st.session_state.get("uploaded_filename")
        pdf_summary = st.session_state.get("pdf_summary")

        with st.container(border=True):
            if status == "No document uploaded":
                st.info(f"**Status:** {status}")
                st.caption("Upload a PDF above to begin.")
            elif status == "PDF uploaded":
                st.warning(f"**Status:** {status}")
                st.caption(f"File: {filename}")
                st.caption("Click **Process Document** to extract page-wise text.")
            elif status == "Processing":
                st.info(f"**Status:** {status}...")
            elif status == "Successfully processed" and pdf_summary:
                st.success(f"**Status:** {status}")
                st.caption(f"File: {filename}")
                col_a, col_b = st.columns(2)
                with col_a:
                    st.metric("Pages", pdf_summary["total_pages"])
                with col_b:
                    st.metric("Words", f"{pdf_summary['total_words']:,}")
                if pdf_summary["warning"]:
                    st.warning(pdf_summary["warning"])
            elif status == "Processing failed":
                st.error(f"**Status:** {status}")
                if st.session_state.get("processing_error"):
                    st.caption(st.session_state["processing_error"])

        st.divider()
        st.caption("Internship Project • DevNest.code")
        st.caption("Day 1 (PyMuPDF + Gemini) + Session 3 (Streamlit UI)")


# ---------------------------------------------------------------------------
# Main Workspace Header & Extracted PDF Preview (Day 1 Verification)
# ---------------------------------------------------------------------------
def render_header() -> None:
    """Render the clean SaaS-style header with official logo and KPI strip."""
    title_col, badge_col = st.columns([4, 1.4], vertical_alignment="center")
    with title_col:
        if PRIMARY_LOGO_PATH.exists():
            st.image(str(PRIMARY_LOGO_PATH), width=460)
        else:
            st.title("AI StudyMate")
            st.caption("Your AI-Powered Document Learning Companion.")
    with badge_col:
        with st.container(border=True):
            st.markdown("**Milestone Build**")
            st.caption("Day 1 + Session 3")

    filename = st.session_state.get("uploaded_filename")
    status = st.session_state.get("processing_status", "No document uploaded")
    pdf_summary = st.session_state.get("pdf_summary")

    total_pages = pdf_summary["total_pages"] if pdf_summary else 0
    total_words = f"{pdf_summary['total_words']:,}" if pdf_summary else "0"
    display_file = filename if filename else "None"
    if len(display_file) > 22:
        display_file = f"{display_file[:19]}..."

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        with st.container(border=True):
            st.metric("Active Document", display_file)
    with kpi2:
        with st.container(border=True):
            st.metric("Processing Status", status)
    with kpi3:
        with st.container(border=True):
            st.metric("Total Pages", total_pages)
    with kpi4:
        with st.container(border=True):
            st.metric("Extracted Words", total_words)

    # Collapsible page-by-page extraction inspector for Day 1 verification.
    if status == "Successfully processed" and pdf_summary:
        extracted_pages = st.session_state.get("extracted_pages", [])
        with st.expander(
            f"Inspect Extracted PDF Text — Page-by-Page ({len(extracted_pages)} page(s), Real PyMuPDF Output)",
            expanded=False,
        ):
            if pdf_summary["needs_ocr"]:
                st.warning(pdf_summary["warning"])
            elif pdf_summary["warning"]:
                st.warning(pdf_summary["warning"])

            if extracted_pages:
                page_options = [p["page_number"] for p in extracted_pages]
                sel_col, info_col = st.columns([1.2, 3.8], vertical_alignment="center")
                with sel_col:
                    selected_page_num = st.selectbox(
                        "Select Page Number",
                        options=page_options,
                        key="inspector_page_selector",
                    )
                selected_page = extracted_pages[selected_page_num - 1]
                page_text = selected_page["text"]

                with info_col:
                    st.caption(
                        f"Showing Page {selected_page['page_number']} of {len(extracted_pages)}  •  "
                        f"{len(page_text.split())} word(s)  •  {len(page_text)} character(s)"
                    )

                if page_text:
                    st.text_area(
                        label=f"Extracted Text (Page {selected_page_num})",
                        value=page_text,
                        height=220,
                        disabled=True,
                        key=f"extracted_preview_area_{selected_page_num}",
                    )
                else:
                    st.info(
                        f"Page {selected_page_num} contains no extractable text. "
                        "It may be blank or contain only scanned images (which require OCR)."
                    )


# ---------------------------------------------------------------------------
# App Entry Point
# ---------------------------------------------------------------------------
def main() -> None:
    """Assemble and run the complete AI StudyMate Streamlit application."""
    initialize_session_state()
    render_sidebar()
    render_header()

    st.write("")

    chat_tab, summary_tab, quiz_tab, dashboard_tab = st.tabs(
        [
            "💬 Chat Q&A",
            "📝 Summary",
            "🧠 Quiz",
            "📊 Learning Progress Dashboard",
        ]
    )

    with chat_tab:
        render_chat_tab()

    with summary_tab:
        render_summary_tab()

    with quiz_tab:
        render_quiz_tab()

    with dashboard_tab:
        render_dashboard_tab()

    st.divider()
    st.caption(
        "AI StudyMate • DevNest.code Generative AI Internship • "
        "PDF extraction uses real PyMuPDF output; Chat, Summary, Quiz, and Dashboard "
        "currently display clearly labelled demonstration data."
    )


if __name__ == "__main__":
    main()
