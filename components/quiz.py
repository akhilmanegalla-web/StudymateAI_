"""
Interactive Quiz Component for AI StudyMate (Session 3 Frontend).

Provides a fully functional MCQ quiz experience using sample demonstration
questions, persistent session state, duplicate-scoring protection, detailed
answer explanations, and a clean retake workflow.
"""

import streamlit as st


SAMPLE_QUIZ_QUESTIONS = [
    {
        "id": "q1",
        "topic": "OSI Model",
        "difficulty": "Easy",
        "question": "Which layer of the OSI Model is responsible for logical addressing and routing packets between networks?",
        "options": [
            "Data Link Layer",
            "Network Layer",
            "Transport Layer",
            "Session Layer",
        ],
        "correct_answer": "Network Layer",
        "explanation": (
            "The Network Layer (Layer 3) handles IP addressing and determines the best "
            "path to route data packets across different networks."
        ),
    },
    {
        "id": "q2",
        "topic": "Generative AI",
        "difficulty": "Easy",
        "question": "What does RAG stand for in modern AI document Q&A applications?",
        "options": [
            "Rapid Answer Generation",
            "Retrieval-Augmented Generation",
            "Recursive Algorithm Graph",
            "Remote API Gateway",
        ],
        "correct_answer": "Retrieval-Augmented Generation",
        "explanation": (
            "RAG retrieves relevant passages from trusted source documents first and "
            "then asks the AI model to answer using only that retrieved context."
        ),
    },
    {
        "id": "q3",
        "topic": "Python & PDFs",
        "difficulty": "Easy",
        "question": "Which module name is imported in Python to use PyMuPDF for extracting text from PDF files?",
        "options": [
            "pypdf",
            "fitz",
            "pdfreader",
            "docparse",
        ],
        "correct_answer": "fitz",
        "explanation": (
            "PyMuPDF is installed with `pip install PyMuPDF` and imported as `import fitz` "
            "in Python."
        ),
    },
    {
        "id": "q4",
        "topic": "API Security",
        "difficulty": "Medium",
        "question": "Why should your Gemini API key be stored inside a `.env` file instead of directly inside `app.py`?",
        "options": [
            "Because Python cannot read strings inside `app.py`",
            "Because Streamlit requires `.env` to draw buttons",
            "To keep private credentials out of source code and prevent accidental GitHub uploads",
            "To make the AI model respond faster",
        ],
        "correct_answer": (
            "To keep private credentials out of source code and prevent accidental GitHub uploads"
        ),
        "explanation": (
            "Adding `.env` to `.gitignore` ensures secret API keys stay only on your "
            "local machine and are never leaked in a public GitHub repository."
        ),
    },
    {
        "id": "q5",
        "topic": "Streamlit",
        "difficulty": "Medium",
        "question": "What is the main purpose of `st.session_state` in a Streamlit application?",
        "options": [
            "To style widgets with custom colors",
            "To preserve user data like chat history and quiz scores across reruns",
            "To replace Python virtual environments",
            "To publish the app automatically to GitHub",
        ],
        "correct_answer": (
            "To preserve user data like chat history and quiz scores across reruns"
        ),
        "explanation": (
            "Streamlit reruns the Python script from top to bottom on every interaction. "
            "`st.session_state` keeps important values alive between reruns and tab switches."
        ),
    },
]


def _reset_quiz_state(keep_generated: bool = True) -> None:
    """Clear quiz selections, submission status, and score for a fresh attempt."""
    st.session_state["quiz_generated"] = keep_generated
    st.session_state["quiz_submitted"] = False
    st.session_state["quiz_selections"] = {}
    st.session_state["quiz_score"] = None
    st.session_state["quiz_total"] = len(SAMPLE_QUIZ_QUESTIONS)

    for question in SAMPLE_QUIZ_QUESTIONS:
        radio_key = f"quiz_radio_{question['id']}"
        if radio_key in st.session_state:
            st.session_state[radio_key] = None


def render_quiz_tab() -> None:
    """Render the interactive Quiz tab inside the main Streamlit application."""
    st.subheader("Interactive Practice Quiz")
    st.caption(
        "Test your understanding with instant scoring and explanations. "
        "Mode: Demonstration Questions (sample MCQs — not generated from your uploaded PDF yet)."
    )

    is_processed = st.session_state.get("processing_status") == "Successfully processed"
    filename = st.session_state.get("uploaded_filename")

    if is_processed and filename:
        st.info(
            f"**Active Study File:** {filename}  |  "
            "Note: Questions below are **demonstration MCQs** for the Session 3 frontend "
            "milestone, not PDF-generated questions."
        )
    else:
        st.warning(
            "**Demonstration Mode:** No PDF is currently processed. You can still test "
            "the interactive quiz using the sample questions below. Upload a PDF in the "
            "sidebar to see the full workflow."
        )

    # Top action buttons.
    btn_col1, btn_col2, spacer = st.columns([2, 1.5, 4.5])
    with btn_col1:
        if st.button(
            "Generate Quiz",
            type="primary",
            key="generate_quiz_btn",
            width="stretch",
        ):
            _reset_quiz_state(keep_generated=True)
            st.toast("Sample quiz ready — 5 MCQs loaded!", icon="🧠")
            st.rerun()
    with btn_col2:
        if st.button(
            "Retake Quiz",
            key="retake_quiz_btn",
            width="stretch",
            disabled=not st.session_state.get("quiz_generated", False),
        ):
            _reset_quiz_state(keep_generated=True)
            st.toast("Quiz reset. Ready for a new attempt!", icon="🔄")
            st.rerun()

    if not st.session_state.get("quiz_generated", False):
        with st.container(border=True):
            st.markdown("#### Ready to Test Your Knowledge?")
            st.write(
                f"Click **Generate Quiz** above to load **{len(SAMPLE_QUIZ_QUESTIONS)} "
                "sample multiple-choice questions** covering OSI Model, Generative AI, "
                "PyMuPDF, API Security, and Streamlit."
            )
            st.caption(
                "Scoring rules: Submit once per attempt (duplicate scoring is prevented). "
                "Use Retake Quiz to try again."
            )
        return

    quiz_submitted = st.session_state.get("quiz_submitted", False)
    selections: dict[str, str | None] = st.session_state.get("quiz_selections", {})
    total_questions = len(SAMPLE_QUIZ_QUESTIONS)

    # Display score summary at the top after submission.
    if quiz_submitted:
        score = st.session_state.get("quiz_score", 0) or 0
        percentage = round((score / total_questions) * 100)

        if percentage >= 80:
            performance_label = "Excellent"
        elif percentage >= 60:
            performance_label = "Good Job"
        else:
            performance_label = "Needs Revision"

        st.markdown("### Quiz Results")
        res_col1, res_col2, res_col3 = st.columns(3)
        with res_col1:
            with st.container(border=True):
                st.metric("Your Score", f"{score} / {total_questions}")
        with res_col2:
            with st.container(border=True):
                st.metric("Percentage", f"{percentage}%")
        with res_col3:
            with st.container(border=True):
                st.metric("Performance", performance_label)

        st.progress(
            score / total_questions,
            text=f"Quiz Accuracy: {percentage}% ({score} of {total_questions} correct)",
        )
        st.divider()

    # Render each MCQ inside a bordered card.
    st.markdown("### Sample Multiple-Choice Questions")
    for index, question in enumerate(SAMPLE_QUIZ_QUESTIONS, start=1):
        qid = question["id"]
        radio_key = f"quiz_radio_{qid}"

        with st.container(border=True):
            q_col1, q_col2 = st.columns([4, 1], vertical_alignment="center")
            with q_col1:
                st.markdown(f"**Question {index} of {total_questions}**")
            with q_col2:
                st.caption(f"{question['topic']} • {question['difficulty']}")

            st.write(question["question"])

            selected_option = st.radio(
                label=f"Select your answer for Question {index}",
                options=question["options"],
                index=None,
                key=radio_key,
                disabled=quiz_submitted,
                label_visibility="collapsed",
            )
            # Persist latest user choice in session state.
            selections[qid] = selected_option

            if quiz_submitted:
                user_answer = selections.get(qid)
                correct_answer = question["correct_answer"]

                if user_answer == correct_answer:
                    st.success(f"Correct! Your answer: {user_answer}")
                else:
                    st.error(
                        f"Incorrect. Your answer: {user_answer}  |  "
                        f"Correct answer: {correct_answer}"
                    )
                st.caption(f"Explanation: {question['explanation']}")

    st.session_state["quiz_selections"] = selections

    # Submit button area with duplicate-scoring protection.
    submit_col1, submit_col2 = st.columns([2, 5], vertical_alignment="center")
    with submit_col1:
        submit_clicked = st.button(
            "Submit Quiz",
            type="primary",
            key="submit_quiz_btn",
            width="stretch",
            disabled=quiz_submitted,
        )
    with submit_col2:
        if quiz_submitted:
            st.caption(
                "This attempt has already been scored (duplicate scoring prevented). "
                "Click **Retake Quiz** above to start a new attempt."
            )
        else:
            answered_count = sum(1 for q in SAMPLE_QUIZ_QUESTIONS if selections.get(q["id"]))
            st.caption(f"Progress: {answered_count} of {total_questions} question(s) answered.")

    if submit_clicked and not quiz_submitted:
        unanswered = [
            idx
            for idx, q in enumerate(SAMPLE_QUIZ_QUESTIONS, start=1)
            if selections.get(q["id"]) is None
        ]
        if unanswered:
            missing_list = ", ".join(str(num) for num in unanswered)
            st.warning(
                f"Please answer all questions before submitting. Missing question(s): {missing_list}."
            )
            return

        calculated_score = sum(
            1
            for q in SAMPLE_QUIZ_QUESTIONS
            if selections.get(q["id"]) == q["correct_answer"]
        )
        st.session_state["quiz_score"] = calculated_score
        st.session_state["quiz_total"] = total_questions
        st.session_state["quiz_submitted"] = True
        st.session_state["session_quiz_attempts"] = (
            st.session_state.get("session_quiz_attempts", 0) + 1
        )
        st.toast(
            f"Quiz submitted! Score: {calculated_score}/{total_questions}",
            icon="✅",
        )
        st.rerun()
