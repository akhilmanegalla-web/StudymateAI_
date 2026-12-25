"""
Summary Component for AI StudyMate (Session 3 Frontend).

Displays topic-wise summaries, important concepts, key points, and
quick revision notes using clearly labelled demonstration data.
Ready for future Google Gemini integration using extracted PDF pages.
"""

import time
import pandas as pd
import streamlit as st


DEMO_TOPIC_SUMMARIES = [
    {
        "topic": "1. Core Fundamentals & Architecture",
        "overview": (
            "Introduces the foundational problem the study material solves, defines core "
            "terminology, and explains how individual system components work together "
            "from input to output."
        ),
        "takeaway": "Focus on the relationship between inputs, processing stages, and expected outputs.",
    },
    {
        "topic": "2. Key Processes & Workflow",
        "overview": (
            "Walks step by step through the standard workflow described in the notes, "
            "highlighting validation checks, error-handling paths, and best practices "
            "for reliable execution."
        ),
        "takeaway": "Review the sequence of steps in order — exam questions often test stage order.",
    },
    {
        "topic": "3. Real-World Applications & Limitations",
        "overview": (
            "Discusses where these concepts are applied in practical software systems, "
            "alongside common trade-offs, performance constraints, and areas requiring "
            "careful security or verification."
        ),
        "takeaway": "Be prepared to explain one real-world use case and one key limitation.",
    },
]

DEMO_IMPORTANT_CONCEPTS = [
    {
        "term": "Document Grounding",
        "definition": "Ensuring AI answers rely strictly on verified source text instead of guessing.",
    },
    {
        "term": "Page-Level Traceability",
        "definition": "Linking every extracted paragraph to its exact 1-based PDF page number.",
    },
    {
        "term": "Structured Extraction",
        "definition": "Converting raw document bytes into clean, reusable Python dictionaries.",
    },
    {
        "term": "Error Resilience",
        "definition": "Handling blank, scanned, encrypted, or corrupted PDFs gracefully with clear messages.",
    },
]

DEMO_KEY_POINTS = [
    "Break lengthy study documents into topic-wise sections for faster comprehension.",
    "Always verify important definitions directly against the original source page.",
    "Combine short summaries with active recall quizzes to retain concepts longer.",
    "Flag scanned or image-only PDFs early because they require OCR before text analysis.",
    "Keep AI-generated notes organised by chapter or concept for quick exam revision.",
]

DEMO_REVISION_NOTES = [
    {"Topic": "Core Definitions", "Priority": "High", "Review Action": "Memorize key terms and purpose"},
    {"Topic": "Workflow Sequence", "Priority": "High", "Review Action": "Draw the input-to-output flow"},
    {"Topic": "Edge Cases & Limits", "Priority": "Medium", "Review Action": "Note 2 limitations and solutions"},
    {"Topic": "Practical Examples", "Priority": "Medium", "Review Action": "Connect each concept to a real app"},
]


def render_summary_tab() -> None:
    """Render the Summary tab inside the main Streamlit application."""
    st.subheader("Smart Study Summary")
    st.caption(
        "Structured notes for rapid revision. "
        "Mode: Demonstration Data (Gemini summary generation planned for future milestone)."
    )

    is_processed = st.session_state.get("processing_status") == "Successfully processed"
    filename = st.session_state.get("uploaded_filename")
    pdf_summary = st.session_state.get("pdf_summary")

    if not is_processed or not filename or not pdf_summary:
        with st.container(border=True):
            st.markdown("#### Upload a Document to Generate a Summary")
            st.info(
                "Please upload a PDF document and click **Process Document** in the "
                "left sidebar first. Once processed, you can preview the structured "
                "summary interface here."
            )
            st.caption(
                "Future milestone: Google Gemini will automatically summarize the actual "
                "text extracted by PyMuPDF."
            )
        return

    # Real document metadata strip (powered by PyMuPDF extraction).
    meta_col1, meta_col2, meta_col3, meta_col4 = st.columns(4)
    with meta_col1:
        with st.container(border=True):
            st.metric("Source Document", "Loaded")
            st.caption(filename)
    with meta_col2:
        with st.container(border=True):
            st.metric("Total Pages", pdf_summary["total_pages"])
            st.caption("Extracted via PyMuPDF")
    with meta_col3:
        with st.container(border=True):
            st.metric("Pages With Text", pdf_summary["pages_with_text"])
            st.caption(f"{len(pdf_summary['empty_pages'])} empty page(s)")
    with meta_col4:
        with st.container(border=True):
            st.metric("Word Count", f"{pdf_summary['total_words']:,}")
            st.caption("Ready for Gemini input")

    # Controls row.
    btn_col1, btn_col2, spacer = st.columns([2, 1.5, 4.5])
    with btn_col1:
        generate_clicked = st.button(
            "Generate Summary",
            type="primary",
            key="generate_summary_btn",
            width="stretch",
        )
    with btn_col2:
        reset_clicked = st.button(
            "Reset Summary",
            key="reset_summary_btn",
            width="stretch",
            disabled=not st.session_state.get("summary_generated", False),
        )

    if generate_clicked:
        with st.spinner("Preparing demonstration summary layout..."):
            time.sleep(0.5)
        st.session_state["summary_generated"] = True
        st.toast("Demonstration summary loaded.", icon="📝")
        st.rerun()

    if reset_clicked:
        st.session_state["summary_generated"] = False
        st.rerun()

    if not st.session_state.get("summary_generated", False):
        with st.container(border=True):
            st.markdown("#### Ready to Summarize")
            st.write(
                f"**{filename}** is extracted and stored in session state. "
                "Click **Generate Summary** above to preview how topic-wise summaries, "
                "important concepts, key points, and quick revision notes will be presented."
            )
        return

    st.warning(
        "**Demonstration Data Notice:** The summary sections below use sample placeholder "
        "content for the Session 3 UI milestone. They were not generated from your PDF by "
        "Gemini yet."
    )

    # Topic-wise Summary section.
    st.markdown("### Topic-wise Summary")
    for idx, section in enumerate(DEMO_TOPIC_SUMMARIES):
        with st.expander(section["topic"], expanded=(idx == 0)):
            st.write(section["overview"])
            st.caption(f"Exam Focus: {section['takeaway']}")

    # Important Concepts & Key Points side by side.
    left_col, right_col = st.columns(2)
    with left_col:
        st.markdown("### Important Concepts")
        for concept in DEMO_IMPORTANT_CONCEPTS:
            with st.container(border=True):
                st.markdown(f"**{concept['term']}**")
                st.caption(concept["definition"])

    with right_col:
        st.markdown("### Key Points")
        with st.container(border=True):
            for point in DEMO_KEY_POINTS:
                st.markdown(f"- {point}")
        st.caption(
            "Tip: In future versions, each point will be linked back to the PDF page "
            "where it appears."
        )

    # Quick Revision Notes table.
    st.markdown("### Quick Revision Notes")
    revision_df = pd.DataFrame(DEMO_REVISION_NOTES)
    st.dataframe(
        revision_df,
        hide_index=True,
        width="stretch",
    )
