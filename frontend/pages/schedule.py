
import streamlit as st
from datetime import date, timedelta
from html import escape

from frontend.components.api import api_request


DAYS = [
    "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday"
]


def show_schedule():

    token = st.session_state.get("token")

    # -----------------------------------------
    # FONT AWESOME AND STYLING
    # -----------------------------------------

    st.markdown("""
        <link rel="stylesheet"
        href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css">

        <style>
            .section-heading {
                display: flex;
                align-items: center;
                gap: 10px;
                font-size: 21px;
                font-weight: 600;
                margin: 12px 0;
            }

            .section-heading i {
                color: #800020;
            }

            .schedule-task-title {
                color: #800020;
                font-weight: 600;
                font-size: 17px;
            }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div class="section-heading">
            <i class="fa-solid fa-calendar-days"></i>
            Schedule Management
        </div>
        <p style="color:#947581;">
            Organize your academic activities and manage your study time.
        </p>
    """, unsafe_allow_html=True)

    # -----------------------------------------
    # LOAD TASKS
    # -----------------------------------------

    task_status, task_result = api_request(
        "GET", "/tasks/", token=token
    )

    if task_status != 200:
        st.error(
            task_result.get("message", "Unable to load tasks.")
        )
        return

    tasks = task_result.get("tasks", [])

    # -----------------------------------------
    # FOUR SCHEDULE MODULES
    # -----------------------------------------

    daily_tab, weekly_tab, hours_tab, workload_tab = st.tabs([
        "Daily Schedule",
        "Weekly Schedule",
        "Study Hours",
        "Workload Analysis"
    ])

    # =========================================
    # 1. DAILY SCHEDULE
    # =========================================

    with daily_tab:

        st.subheader("Daily Schedule")

        selected_date = st.date_input(
            "Select Date",
            value=date.today(),
            key="daily_schedule_date"
        )

        selected_tasks = [
            task for task in tasks
            if task.get("deadline") == selected_date.isoformat()
        ]

        if not selected_tasks:
            st.info("No tasks found for this date.")

        else:

            total_hours = sum(
                float(task.get("estimated_hours", 0))
                for task in selected_tasks
            )

            completed = sum(
                1 for task in selected_tasks
                if task.get("status") == "Completed"
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Tasks", len(selected_tasks))
            col2.metric("Study Hours", f"{total_hours:.1f}")
            col3.metric("Completed", completed)

            st.divider()

            for task in selected_tasks:

                with st.container(border=True):

                    safe_title = escape(
                        str(task.get("title", "Untitled Task"))
                    )

                    st.markdown(
                        f"""
                        <div class="schedule-task-title">
                            <i class="fa-solid fa-file-lines"></i>
                            {safe_title}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    st.write(
                        f"Course: {task.get('course_name', 'N/A')}"
                    )

                    st.write(
                        f"Estimated Hours: "
                        f"{task.get('estimated_hours', 0)}"
                    )

                    st.write(
                        f"Priority Score: "
                        f"{task.get('priority_score', 'N/A')}"
                    )

                    status = task.get("status", "Pending")

                    if status == "Completed":
                        st.success("Completed")
                    elif status == "In Progress":
                        st.warning("In Progress")
                    else:
                        st.info("Pending")

    # =========================================
    # 2. WEEKLY SCHEDULE
    # =========================================

    with weekly_tab:

        st.subheader("Weekly Academic Overview")

        selected_week = st.date_input(
            "Choose a date in the week",
            value=date.today(),
            key="weekly_schedule_date"
        )

        monday = selected_week - timedelta(
            days=selected_week.weekday()
        )

        sunday = monday + timedelta(days=6)

        st.caption(
            f"Week: {monday.strftime('%d %b %Y')} "
            f"to {sunday.strftime('%d %b %Y')}"
        )

        weekly_tasks = []

        for task in tasks:

            try:
                task_date = date.fromisoformat(
                    task.get("deadline", "")
                )

                if monday <= task_date <= sunday:
                    weekly_tasks.append(task)

            except (ValueError, TypeError):
                continue

        total_weekly_hours = sum(
            float(task.get("estimated_hours", 0))
            for task in weekly_tasks
        )

        col1, col2 = st.columns(2)

        col1.metric("Weekly Tasks", len(weekly_tasks))
        col2.metric(
            "Total Estimated Hours",
            f"{total_weekly_hours:.1f}"
        )

        st.divider()

        for day_number, day_name in enumerate(DAYS):

            current_day = monday + timedelta(days=day_number)

            day_tasks = [
                task for task in weekly_tasks
                if task.get("deadline") == current_day.isoformat()
            ]

            with st.expander(
                f"{day_name} — {current_day.strftime('%d %b')}"
                f" ({len(day_tasks)} tasks)",
                expanded=True
            ):

                if not day_tasks:
                    st.caption("No tasks scheduled for this day.")

                else:

                    for task in day_tasks:

                        st.write(
                            f"**{task.get('title')}** — "
                            f"{task.get('estimated_hours')} hours"
                        )

                        st.caption(
                            f"Status: {task.get('status', 'Pending')}"
                        )

    # =========================================
    # 3. STUDY HOURS
    # =========================================

    with hours_tab:

        st.subheader("Manage Available Study Hours")

        availability_status, availability_result = api_request(
            "GET", "/availability/", token=token
        )

        if availability_status != 200:

            st.error(
                availability_result.get(
                    "message", "Unable to load availability."
                )
            )

        else:

            availability = availability_result.get(
                "availability", []
            )

            availability_map = {
                item["day_of_week"]: item["available_hours"]
                for item in availability
            }

            st.write("Set how many hours you can study each day.")

            selected_day = st.selectbox(
                "Select Day",
                range(7),
                format_func=lambda x: DAYS[x]
            )

            current_hours = float(
                availability_map.get(selected_day, 0)
            )

            with st.form("study_hours_form"):

                available_hours = st.number_input(
                    "Available Study Hours",
                    min_value=0.0,
                    max_value=24.0,
                    value=current_hours,
                    step=0.5
                )

                save_hours = st.form_submit_button(
                    "Save Study Hours",
                    use_container_width=True
                )

                if save_hours:

                    save_status, save_result = api_request(
                        "PUT",
                        "/availability/",
                        token=token,
                        data={
                            "day_of_week": selected_day,
                            "available_hours": available_hours
                        }
                    )

                    if save_status == 200:
                        st.success(
                            "Study hours saved successfully!"
                        )
                        st.rerun()

                    else:
                        st.error(
                            save_result.get(
                                "message", "Unable to save study hours."
                            )
                        )

            st.divider()

            st.markdown("**Your Weekly Availability**")

            for item in availability:

                st.write(
                    f"**{item['day']}**: "
                    f"{item['available_hours']} hours"
                )

    # =========================================
    # 4. WORKLOAD ANALYSIS
    # =========================================

    with workload_tab:

        st.subheader("Academic Workload Analysis")

        analysis_type = st.radio(
            "Analysis Period",
            ["Daily", "Weekly"],
            horizontal=True
        )

        if analysis_type == "Daily":

            analysis_date = st.date_input(
                "Select Analysis Date",
                value=date.today(),
                key="workload_daily_date"
            )

            endpoint = (
                f"/workload/daily?date={analysis_date.isoformat()}"
            )

        else:

            analysis_date = st.date_input(
                "Select Week",
                value=date.today(),
                key="workload_weekly_date"
            )

            monday = analysis_date - timedelta(
                days=analysis_date.weekday()
            )

            endpoint = (
                f"/workload/weekly?week_start={monday.isoformat()}"
            )

        analysis_status, analysis_result = api_request(
            "GET", endpoint, token=token
        )

        if analysis_status == 200:

            available = analysis_result.get(
                "available_hours", 0
            )

            required = analysis_result.get(
                "required_hours", 0
            )

            remaining = analysis_result.get(
                "remaining_hours", 0
            )

            percentage = analysis_result.get(
                "workload_percentage", 0
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("Available Hours", f"{available:.1f}")
            col2.metric("Required Hours", f"{required:.1f}")
            col3.metric("Remaining Hours", f"{remaining:.1f}")

            st.write("**Workload Percentage**")

            st.progress(
                min(max(float(percentage) / 100, 0.0), 1.0)
            )

            st.write(f"{percentage:.2f}%")

            if analysis_result.get("status") == "Overloaded":
                st.error(
                    "Your workload exceeds your available study hours."
                )

            elif analysis_result.get("status") == "No availability set":
                st.warning(
                    "Please configure your available study hours first."
                )

            else:
                st.success(
                    "Your workload is within your available study hours."
                )

        else:

            st.error(
                analysis_result.get(
                    "message", "Unable to analyze workload."
                )
            )
 