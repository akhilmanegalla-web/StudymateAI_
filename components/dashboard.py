"""
Learning Progress Dashboard Component for AI StudyMate (Session 3 Frontend).

Displays sample student learning metrics, progress bars, Streamlit-native
charts, weak topics, and revision recommendations using clearly labelled
demonstration data. Prepared for future SQLite persistence.
"""

import pandas as pd
import streamlit as st


# Sample demonstration dataset for Session 3 UI presentation.
DEMO_METRICS = {
    "topics_covered": 8,
    "quiz_attempts": 3,
    "latest_score": 75,
    "average_score": 68,
    "learning_progress": 65,
    "weak_topic": "OSI Model",
}

DEMO_TOPIC_MASTERY = pd.DataFrame(
    [
        {"Topic": "Python Basics", "Mastery (%)": 90, "Status": "Strong"},
        {"Topic": "Virtual Envs", "Mastery (%)": 85, "Status": "Strong"},
        {"Topic": "API Security", "Mastery (%)": 80, "Status": "Strong"},
        {"Topic": "Streamlit UI", "Mastery (%)": 72, "Status": "Good"},
        {"Topic": "PyMuPDF", "Mastery (%)": 68, "Status": "Good"},
        {"Topic": "Prompt Engineering", "Mastery (%)": 58, "Status": "Revise"},
        {"Topic": "Subnetting Basics", "Mastery (%)": 52, "Status": "Revise"},
        {"Topic": "OSI Model", "Mastery (%)": 45, "Status": "Weak"},
    ]
)

DEMO_QUIZ_HISTORY = pd.DataFrame(
    [
        {"Attempt": "Attempt 1", "Score (%)": 55},
        {"Attempt": "Attempt 2", "Score (%)": 74},
        {"Attempt": "Attempt 3", "Score (%)": 75},
    ]
)

REVISION_RECOMMENDATIONS = [
    {
        "topic": "OSI Model",
        "priority": "High Priority",
        "mastery": "45%",
        "action": "Review the 7 layers and contrast Network (L3) vs Transport (L4) responsibilities.",
    },
    {
        "topic": "Subnetting Basics",
        "priority": "Medium Priority",
        "mastery": "52%",
        "action": "Practice CIDR prefix notation and calculating usable host ranges.",
    },
    {
        "topic": "Prompt Engineering",
        "priority": "Medium Priority",
        "mastery": "58%",
        "action": "Review clear system instructions, constraints, and grounded output formatting.",
    },
]


def render_dashboard_tab() -> None:
    """Render the Learning Progress Dashboard tab inside the Streamlit app."""
    st.subheader("Learning Progress Dashboard")
    st.caption(
        "Track mastery, quiz trends, and topics needing revision. "
        "Mode: Demonstration Data (SQLite analytics storage planned for future milestone)."
    )

    st.info(
        "**Demonstration Data Notice:** The metrics, charts, and recommendations below "
        "use sample placeholder data to demonstrate the dashboard layout. Real persistent "
        "analytics will be powered by SQLite in an upcoming milestone."
    )

    # Row 1: Five key SaaS-style metric cards.
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        with st.container(border=True):
            st.metric("Topics Covered", DEMO_METRICS["topics_covered"], "+2 this week")
    with col2:
        with st.container(border=True):
            st.metric("Quiz Attempts", DEMO_METRICS["quiz_attempts"], "Demo baseline")
    with col3:
        with st.container(border=True):
            st.metric("Latest Quiz Score", f"{DEMO_METRICS['latest_score']}%", "+1% vs prev.")
    with col4:
        with st.container(border=True):
            st.metric("Average Score", f"{DEMO_METRICS['average_score']}%", "3 attempts")
    with col5:
        with st.container(border=True):
            st.metric("Learning Progress", f"{DEMO_METRICS['learning_progress']}%", "On track")

    # Overall syllabus progress bar.
    with st.container(border=True):
        st.markdown("**Overall Learning Progress**")
        st.progress(
            DEMO_METRICS["learning_progress"] / 100,
            text=f"{DEMO_METRICS['learning_progress']}% of planned internship topics completed (Sample Data)",
        )

    # Optional live session note if user already submitted the interactive quiz tab.
    if st.session_state.get("quiz_submitted") and st.session_state.get("quiz_score") is not None:
        live_score = st.session_state["quiz_score"]
        live_total = st.session_state.get("quiz_total", 5)
        live_pct = round((live_score / live_total) * 100)
        st.success(
            f"**Current Session Activity (Temporary, Not Saved to DB):** "
            f"You completed the sample quiz with **{live_score}/{live_total} ({live_pct}%)**. "
            "In a future milestone, this result will be saved automatically to SQLite."
        )

    # Row 2: Weak Topic spotlight & Revision Priority list.
    focus_col1, focus_col2 = st.columns([1.2, 1.8])
    with focus_col1:
        with st.container(border=True):
            st.markdown("#### Weak Topic Spotlight")
            st.metric("Priority Topic", DEMO_METRICS["weak_topic"], "-23% vs average")
            st.progress(0.45, text="Current Mastery: 45%")
            st.caption(
                "Recommended next step: Re-read the Network Layer section and retake "
                "the practice quiz focusing on OSI layer functions."
            )

    with focus_col2:
        with st.container(border=True):
            st.markdown("#### Topics Requiring Revision")
            for item in REVISION_RECOMMENDATIONS:
                row_left, row_right = st.columns([3, 1], vertical_alignment="center")
                with row_left:
                    st.markdown(f"**{item['topic']}** — {item['priority']}")
                    st.caption(item["action"])
                with row_right:
                    st.metric("Mastery", item["mastery"], label_visibility="collapsed")

    # Row 3: Streamlit-native charts.
    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        with st.container(border=True):
            st.markdown("#### Topic Mastery (%)")
            st.caption("Sample breakdown across 8 covered study topics")
            mastery_chart_data = DEMO_TOPIC_MASTERY.set_index("Topic")[["Mastery (%)"]]
            st.bar_chart(mastery_chart_data, color="#1B365D", height=290)

    with chart_col2:
        with st.container(border=True):
            st.markdown("#### Quiz Score Trend (%)")
            st.caption("Sample score progression across 3 quiz attempts")
            trend_chart_data = DEMO_QUIZ_HISTORY.set_index("Attempt")[["Score (%)"]]
            st.line_chart(trend_chart_data, color="#2563EB", height=290)

    # Row 4: Structured topic progress table with native ProgressColumn.
    with st.container(border=True):
        st.markdown("#### Detailed Topic Progress Table")
        st.caption("Demonstration Data — Prepared for future SQLite database integration.")
        st.dataframe(
            DEMO_TOPIC_MASTERY,
            hide_index=True,
            width="stretch",
            column_config={
                "Topic": st.column_config.TextColumn("Topic", width="medium"),
                "Mastery (%)": st.column_config.ProgressColumn(
                    "Mastery (%)",
                    format="%d%%",
                    min_value=0,
                    max_value=100,
                ),
                "Status": st.column_config.TextColumn("Status", width="small"),
            },
        )
