
import streamlit as st
from html import escape

from frontend.components.api import api_request


def show_dashboard():

    token = st.session_state.get("token")
    user = st.session_state.get("user") or {}

    # --------------------------------------------------
    # FONT AWESOME + DASHBOARD STYLING
    # --------------------------------------------------

    st.markdown("""
    <style>

    @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css');

    .fa-icon {
        color: #963D5B;
        margin-right: 9px;
    }

    .main-heading {
        color: #681B32;
        font-size: 30px;
        font-weight: 800;
    }

    .sub-heading {
        color: #8B6573;
        font-size: 14px;
    }

    .welcome-text {
        color: #681B32;
        font-size: 24px;
        font-weight: 700;
    }

    .section-heading {
        color: #681B32;
        font-size: 20px;
        font-weight: 700;
        margin-bottom: 12px;
    }

    .recent-task-title {
        color: #681B32;
        font-weight: 700;
        font-size: 16px;
    }

    div[data-testid="stMetric"] {
        background: #F8EDF1;
        border: 1px solid #EAD5DE;
        padding: 18px;
        border-radius: 14px;
    }

    div[data-testid="stMetricLabel"] {
        color: #795563;
    }

    div[data-testid="stMetricValue"] {
        color: #681B32;
    }

    </style>
    """, unsafe_allow_html=True)

    # --------------------------------------------------
    # HEADER
    # --------------------------------------------------

    st.markdown(
        """
        <div class="main-heading">
            <i class="fa-solid fa-graduation-cap fa-icon"></i>
            Academic Workload Planner
        </div>
        <div class="sub-heading">
            Smart Academic Management System
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    student_name = escape(str(user.get("name", "Student")))

    st.markdown(
        f'<div class="welcome-text">Welcome, {student_name}!</div>',
        unsafe_allow_html=True
    )

    st.write("Here is your academic overview.")

    # --------------------------------------------------
    # FETCH COURSES
    # --------------------------------------------------

    course_status, course_result = api_request(
        "GET",
        "/courses/",
        token=token
    )

    if course_status == 200:
        courses = course_result.get("courses", [])
    else:
        courses = []
        st.warning("Unable to load courses. Check your backend or API.")

    # --------------------------------------------------
    # FETCH TASKS
    # --------------------------------------------------

    task_status, task_result = api_request(
        "GET",
        "/tasks/",
        token=token
    )

    if task_status == 200:
        tasks = task_result.get("tasks", [])
    else:
        tasks = []
        st.warning("Unable to load tasks. Check your backend or API.")

    # --------------------------------------------------
    # CALCULATE STATISTICS
    # --------------------------------------------------

    total_courses = len(courses)
    total_tasks = len(tasks)

    completed = sum(
        1 for task in tasks
        if str(task.get("status", "")).lower() == "completed"
    )

    in_progress = sum(
        1 for task in tasks
        if str(task.get("status", "")).lower() == "in progress"
    )

    pending = sum(
        1 for task in tasks
        if str(task.get("status", "")).lower() == "pending"
    )

    progress = completed / total_tasks if total_tasks else 0

    # --------------------------------------------------
    # ACADEMIC OVERVIEW
    # --------------------------------------------------

    st.markdown(
        """
        <div class="section-heading">
            <i class="fa-solid fa-chart-column fa-icon"></i>
            Academic Overview
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Courses", total_courses)

    with col2:
        st.metric("Total Tasks", total_tasks)

    with col3:
        st.metric("Pending Tasks", pending)

    col4, col5 = st.columns(2)

    with col4:
        st.metric("Completed Tasks", completed)

    with col5:
        st.metric("In-Progress Tasks", in_progress)

    # --------------------------------------------------
    # TASK PROGRESS
    # --------------------------------------------------

    st.divider()

    st.markdown(
        """
        <div class="section-heading">
            <i class="fa-solid fa-chart-line fa-icon"></i>
            Task Completion Progress
        </div>
        """,
        unsafe_allow_html=True
    )

    st.progress(progress)

    st.write(f"**{progress * 100:.1f}% completed**")

    st.caption(
        f"{completed} out of {total_tasks} tasks completed."
    )

    # --------------------------------------------------
    # RECENT TASKS
    # --------------------------------------------------

    st.divider()

    st.markdown(
        """
        <div class="section-heading">
            <i class="fa-solid fa-thumbtack fa-icon"></i>
            Recent Tasks
        </div>
        """,
        unsafe_allow_html=True
    )

    if tasks:

        for task in tasks[:5]:

            with st.container(border=True):

                task_title = escape(
                    str(task.get("title", "Untitled Task"))
                )

                st.markdown(
                    f"""
                    <div class="recent-task-title">
                        <i class="fa-solid fa-file-lines fa-icon"></i>
                        {task_title}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                col1, col2 = st.columns(2)

                with col1:
                    st.caption(
                        f"Status: {task.get('status', 'Pending')}"
                    )

                with col2:
                    st.caption(
                        f"Deadline: {task.get('deadline', 'Not specified')}"
                    )

    else:

        st.info("No tasks available yet. Add your first task!")
