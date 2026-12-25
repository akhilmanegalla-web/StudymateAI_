"""
Chat Q&A Component for AI StudyMate (Session 3 Frontend).

Provides a document Q&A interface with chat history, starter prompts,
dedicated source citation cards, and honest demonstration responses.
No RAG or PDF-grounded LLM backend is connected in this milestone.
"""

from datetime import datetime
import streamlit as st


SAMPLE_PROMPTS = [
    "Summarize the main topic of this document",
    "What are the key definitions mentioned?",
    "List important points for exam revision",
]

NOT_FOUND_MESSAGE = "I could not find this information in your uploaded document."


def _build_demo_response(user_question: str, filename: str) -> dict:
    """
    Create a clearly labelled demonstration response without inventing citations.

    Future RAG integration will replace this helper with real document retrieval
    and Gemini-generated grounded answers containing verified page numbers.
    """
    normalized = user_question.strip().lower()

    # Allow mentors/students to test the required "not found" fallback behavior.
    fallback_triggers = [
        "not found",
        "unrelated",
        "missing info",
        "cricket",
        "weather",
        "recipe",
    ]
    if any(trigger in normalized for trigger in fallback_triggers):
        return {
            "role": "assistant",
            "content": NOT_FOUND_MESSAGE,
            "is_demo": True,
            "is_not_found": True,
            "source_file": filename,
            "source_page": "No matching page (fallback demonstration)",
            "timestamp": datetime.now().strftime("%I:%M %p"),
        }

    return {
        "role": "assistant",
        "content": (
            "[Demonstration Preview — Not a real PDF-grounded AI answer yet]\n\n"
            f"You asked: \"{user_question.strip()}\"\n\n"
            "In this Session 3 milestone, the Chat Q&A interface is complete and "
            f"connected to your uploaded file ({filename}), while the Retrieval-Augmented "
            "Generation (RAG) backend is scheduled for a future session. Once connected, "
            "AI StudyMate will search only the extracted text from your uploaded PDF, "
            "generate a grounded answer using Google Gemini, and cite the exact verified "
            "page number(s) here."
        ),
        "is_demo": True,
        "is_not_found": False,
        "source_file": filename,
        "source_page": "Pending RAG integration (no page number invented)",
        "timestamp": datetime.now().strftime("%I:%M %p"),
    }


def _append_exchange(question: str, filename: str) -> None:
    """Append a user question and its clearly labelled demo response to history."""
    cleaned = question.strip()
    if not cleaned:
        return

    st.session_state["chat_history"].append(
        {
            "role": "user",
            "content": cleaned,
            "timestamp": datetime.now().strftime("%I:%M %p"),
        }
    )
    st.session_state["chat_history"].append(_build_demo_response(cleaned, filename))


def render_chat_tab() -> None:
    """Render the Chat Q&A tab inside the main Streamlit application."""
    st.subheader("Document Chat Q&A")
    st.caption(
        "Ask questions about your uploaded study material. "
        "Mode: Demonstration UI Preview (RAG + Gemini grounding planned for future milestone)."
    )

    is_processed = st.session_state.get("processing_status") == "Successfully processed"
    filename = st.session_state.get("uploaded_filename")
    pdf_summary = st.session_state.get("pdf_summary")

    if not is_processed or not filename or not pdf_summary:
        with st.container(border=True):
            st.markdown("#### No Document Ready for Q&A")
            st.info(
                "Please upload a PDF document and click **Process Document** in the "
                "left sidebar before starting a chat session."
            )
            st.markdown("**What you will see here after uploading a PDF:**")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown("**1. Guided Questions**")
                st.caption("Ask naturally or pick a starter prompt to explore your notes.")
            with col2:
                st.markdown("**2. Grounded Responses**")
                st.caption(
                    "Future answers will strictly come from your PDF — never guessing "
                    "outside the source."
                )
            with col3:
                st.markdown("**3. Source Citations**")
                st.caption(
                    "Every future answer will display the verified filename and exact "
                    "page number."
                )
        return

    # Active document context bar + clear chat action.
    header_col1, header_col2 = st.columns([4, 1], vertical_alignment="center")
    with header_col1:
        st.info(
            f"**Active Document:** {filename}  |  "
            f"**Pages Indexed:** {pdf_summary['total_pages']}  |  "
            "**Status:** Demo responses only (not RAG-grounded yet)"
        )
    with header_col2:
        if st.button(
            "Clear Chat",
            key="clear_chat_btn",
            width="stretch",
            disabled=len(st.session_state.get("chat_history", [])) == 0,
        ):
            st.session_state["chat_history"] = []
            st.toast("Chat history cleared.", icon="🧹")
            st.rerun()

    # Starter prompt buttons for quick, intuitive interaction.
    st.markdown("**Quick Starter Prompts**")
    prompt_cols = st.columns(len(SAMPLE_PROMPTS) + 1)
    for idx, prompt_text in enumerate(SAMPLE_PROMPTS):
        with prompt_cols[idx]:
            if st.button(prompt_text, key=f"starter_prompt_{idx}", width="stretch"):
                _append_exchange(prompt_text, filename)
                st.rerun()
    with prompt_cols[-1]:
        if st.button(
            "Test 'Not Found' Fallback",
            key="starter_prompt_fallback",
            width="stretch",
        ):
            _append_exchange("What is today's weather forecast?", filename)
            st.rerun()

    st.divider()

    # Chat history area.
    chat_history = st.session_state.get("chat_history", [])
    if not chat_history:
        with st.container(border=True):
            st.markdown("#### Start a Conversation")
            st.write(
                f"Your document **{filename}** has been processed with PyMuPDF "
                f"({pdf_summary['total_pages']} page(s)). Type a question below or "
                "click a starter prompt above to preview the Q&A and citation layout."
            )
            st.caption(
                "Grounding rule: When information is missing from the uploaded PDF, "
                f'AI StudyMate responds: "{NOT_FOUND_MESSAGE}"'
            )
    else:
        for message in chat_history:
            role = message["role"]
            with st.chat_message(role):
                st.caption(
                    f"{'Student' if role == 'user' else 'AI StudyMate (Demo Preview)'} "
                    f"• {message.get('timestamp', '')}"
                )
                st.write(message["content"])

                if role == "assistant":
                    with st.container(border=True):
                        cite_col1, cite_col2 = st.columns(2)
                        with cite_col1:
                            st.markdown("**Source Citation**")
                            st.caption(f"Document: {message.get('source_file', filename)}")
                        with cite_col2:
                            st.markdown("**Page Reference**")
                            st.caption(f"Page: {message.get('source_page', 'Pending RAG')}")

                        if message.get("is_not_found"):
                            st.warning(
                                "Fallback behavior demonstrated: no source citation is "
                                "invented when information is not found."
                            )
                        else:
                            st.caption(
                                "Demonstration Data: Real page-level citations will be "
                                "generated after RAG integration."
                            )

    # Chat input bar pinned below the conversation area.
    user_input = st.chat_input(
        "Ask a question about your uploaded document...",
        key="chat_question_input",
    )
    if user_input:
        _append_exchange(user_input, filename)
        st.rerun()
