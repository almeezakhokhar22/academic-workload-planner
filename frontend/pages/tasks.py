
import streamlit as st
from datetime import date
from html import escape

from frontend.components.api import api_request


VALID_STATUSES = ["Pending", "In Progress", "Completed"]


def show_tasks():

    token = st.session_state.get("token")

    # ---------------------------------
    # FONT AWESOME AND STYLING
    # ---------------------------------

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

            .task-heading {
                color: #800020;
                font-size: 19px;
                font-weight: 600;
                margin-bottom: 10px;
            }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div class="section-heading">
            <i class="fa-solid fa-list-check"></i>
            Task Management
        </div>
    """, unsafe_allow_html=True)

    st.write("Create, organize and track your academic tasks.")

    st.divider()

    # ---------------------------------
    # LOAD COURSES
    # ---------------------------------

    course_status, course_result = api_request(
        "GET", "/courses/", token=token
    )

    if course_status != 200:
        st.error("Unable to load courses.")
        return

    courses = course_result.get("courses", [])

    if not courses:
        st.warning("Please add a course before creating tasks.")
        return

    course_options = {
        f"{course['course_name']} ({course.get('course_code') or 'No code'})":
        course["id"]
        for course in courses
    }

    # ---------------------------------
    # ADD NEW TASK
    # ---------------------------------

    st.markdown("""
        <div class="section-heading">
            <i class="fa-solid fa-circle-plus"></i>
            Add New Task
        </div>
    """, unsafe_allow_html=True)

    with st.form("add_task_form", clear_on_submit=True):

        title = st.text_input(
            "Task Title",
            placeholder="e.g. Database Assignment"
        )

        description = st.text_area(
            "Description",
            placeholder="Enter task details..."
        )

        selected_course = st.selectbox(
            "Select Course",
            list(course_options.keys())
        )

        deadline = st.date_input(
            "Deadline",
            value=date.today()
        )

        importance = st.select_slider(
            "Importance",
            options=list(range(1, 9)),
            value=5
        )

        estimated_hours = st.number_input(
            "Estimated Study Hours",
            min_value=0.5,
            max_value=100.0,
            value=2.0,
            step=0.5
        )

        submitted = st.form_submit_button(
            "Add Task",
            use_container_width=True
        )

        if submitted:

            if not title.strip():
                st.error("Please enter a task title.")

            else:

                status, result = api_request(
                    "POST",
                    "/tasks/",
                    token=token,
                    data={
                        "course_id": course_options[selected_course],
                        "title": title.strip(),
                        "description": description.strip(),
                        "deadline": deadline.isoformat(),
                        "importance": importance,
                        "estimated_hours": estimated_hours
                    }
                )

                if status == 201:
                    st.success("Task created successfully!")
                    st.rerun()

                else:
                    st.error(
                        result.get("message", "Unable to create task.")
                    )

    st.divider()

    # ---------------------------------
    # LOAD TASKS
    # ---------------------------------

    task_status, task_result = api_request(
        "GET", "/tasks/", token=token
    )

    if task_status != 200:
        st.error("Unable to load tasks.")
        return

    tasks = task_result.get("tasks", [])

    if not tasks:
        st.info("No tasks available yet. Add your first task above.")
        return

    task_options = {
        f"{task['title']} (ID: {task['id']})": task["id"]
        for task in tasks
    }

    # ---------------------------------
    # TASK DEPENDENCIES
    # ---------------------------------

    st.markdown("""
        <div class="section-heading">
            <i class="fa-solid fa-link"></i>
            Task Dependencies
        </div>
    """, unsafe_allow_html=True)

    st.write(
        "Set prerequisite tasks that must be completed "
        "before another task can be completed."
    )

    with st.form("dependency_form"):

        selected_task = st.selectbox(
            "Select Task",
            list(task_options.keys())
        )

        prerequisite_options = {
            label: task_id
            for label, task_id in task_options.items()
            if task_id != task_options[selected_task]
        }

        if prerequisite_options:

            selected_prerequisite = st.selectbox(
                "Select Prerequisite Task",
                list(prerequisite_options.keys())
            )

            dependency_submitted = st.form_submit_button(
                "Add Dependency",
                use_container_width=True
            )

            if dependency_submitted:

                status, result = api_request(
                    "POST",
                    "/tasks/dependencies",
                    token=token,
                    data={
                        "task_id": task_options[selected_task],
                        "prerequisite_task_id":
                            prerequisite_options[selected_prerequisite]
                    }
                )

                if status == 200:
                    st.success("Dependency added successfully!")
                    st.rerun()

                else:
                    st.error(
                        result.get("message", "Unable to add dependency.")
                    )

        else:
            st.info("You need at least two tasks to create a dependency.")

    # ---------------------------------
    # VIEW AND REMOVE DEPENDENCIES
    # ---------------------------------

    st.markdown("""
        <div class="section-heading">
            <i class="fa-solid fa-diagram-project"></i>
            Existing Dependencies
        </div>
    """, unsafe_allow_html=True)

    for task in tasks:

        task_id = task["id"]

        dependency_status, dependency_result = api_request(
            "GET",
            f"/tasks/{task_id}/dependencies",
            token=token
        )

        if dependency_status == 200:

            dependencies = dependency_result.get("dependencies", [])

            if dependencies:

                with st.expander(
                    f"{task['title']} — Prerequisites"
                ):

                    for dependency in dependencies:

                        col1, col2 = st.columns([3, 1])

                        with col1:
                            st.write(
                                f"**{dependency['title']}**"
                            )
                            st.caption(
                                f"Status: {dependency['status']}"
                            )

                        with col2:

                            if st.button(
                                "Remove",
                                key=f"remove_dependency_{task_id}_{dependency['id']}"
                            ):

                                remove_status, remove_result = api_request(
                                    "DELETE",
                                    f"/tasks/{task_id}/dependencies/{dependency['id']}",
                                    token=token
                                )

                                if remove_status == 200:
                                    st.success("Dependency removed!")
                                    st.rerun()

                                else:
                                    st.error(
                                        remove_result.get(
                                            "message",
                                            "Unable to remove dependency."
                                        )
                                    )

    st.divider()

    # ---------------------------------
    # EXISTING TASKS
    # ---------------------------------

    st.markdown("""
        <div class="section-heading">
            <i class="fa-solid fa-book-open"></i>
            Existing Tasks
        </div>
    """, unsafe_allow_html=True)

    for task in tasks:

        task_id = task["id"]
        current_status = task.get("status", "Pending")

        with st.container(border=True):

            safe_title = escape(str(task.get("title", "Untitled Task")))

            st.markdown(
                f"""
                <div class="task-heading">
                    <i class="fa-solid fa-file-lines"></i>
                    {safe_title}
                </div>
                """,
                unsafe_allow_html=True
            )

            st.write(
                f"**Course:** {task.get('course_name', 'N/A')}"
            )

            st.write(
                f"**Deadline:** {task.get('deadline', 'N/A')}"
            )

            st.write(
                f"**Estimated Study Hours:** "
                f"{task.get('estimated_hours', 0)} hours"
            )

            st.write(
                f"**Importance:** {task.get('importance', 'N/A')}"
            )

            st.write(
                f"**Description:** "
                f"{task.get('description') or 'No description'}"
            )

            st.caption(
                f"Automatic Priority Score: "
                f"{task.get('priority_score', 'N/A')}"
            )

            # ---------------------------------
            # UPDATE STATUS
            # ---------------------------------

            with st.form(f"status_form_{task_id}"):

                new_status = st.selectbox(
                    "Update Status",
                    VALID_STATUSES,
                    index=(
                        VALID_STATUSES.index(current_status)
                        if current_status in VALID_STATUSES else 0
                    )
                )

                status_submitted = st.form_submit_button(
                    "Update Status"
                )

                if status_submitted:

                    if new_status != current_status:

                        response_status, response = api_request(
                            "PATCH",
                            f"/tasks/{task_id}/status",
                            token=token,
                            data={"status": new_status}
                        )

                        if response_status == 200:
                            st.success("Status updated!")
                            st.rerun()

                        else:
                            st.error(
                                response.get(
                                    "message",
                                    "Update failed."
                                )
                            )

                            prerequisites = response.get(
                                "prerequisites", []
                            )

                            for prerequisite in prerequisites:
                                st.warning(
                                    f"Complete '{prerequisite['title']}' "
                                    "before completing this task."
                                )

            # ---------------------------------
            # EDIT TASK
            # ---------------------------------

            with st.expander("Edit Task"):

                with st.form(f"edit_task_form_{task_id}"):

                    edit_title = st.text_input(
                        "Task Title",
                        value=task["title"]
                    )

                    edit_description = st.text_area(
                        "Description",
                        value=task.get("description") or ""
                    )

                    edit_deadline = st.date_input(
                        "Deadline",
                        value=date.fromisoformat(
                            str(task["deadline"])[:10]
                        )
                    )

                    edit_importance = st.select_slider(
                        "Importance",
                        options=list(range(1, 9)),
                        value=int(task["importance"])
                    )

                    edit_hours = st.number_input(
                        "Estimated Hours",
                        min_value=0.5,
                        max_value=100.0,
                        value=float(task["estimated_hours"]),
                        step=0.5
                    )

                    edit_submitted = st.form_submit_button(
                        "Save Changes",
                        use_container_width=True
                    )

                    if edit_submitted:

                        if not edit_title.strip():
                            st.error("Task title is required.")

                        else:

                            response_status, response = api_request(
                                "PUT",
                                f"/tasks/{task_id}",
                                token=token,
                                data={
                                    "title": edit_title.strip(),
                                    "description": edit_description.strip(),
                                    "deadline": edit_deadline.isoformat(),
                                    "importance": edit_importance,
                                    "estimated_hours": edit_hours
                                }
                            )

                            if response_status == 200:
                                st.success("Task updated!")
                                st.rerun()

                            else:
                                st.error(
                                    response.get(
                                        "message",
                                        "Unable to update task."
                                    )
                                )

            # ---------------------------------
            # DELETE TASK WITH CONFIRMATION
            # ---------------------------------

            if st.button(
                "Delete Task",
                key=f"delete_task_{task_id}",
                use_container_width=True
            ):

                st.session_state["confirm_delete_task_id"] = task_id

            if st.session_state.get(
                "confirm_delete_task_id"
            ) == task_id:

                st.warning(
                    f"Are you sure you want to delete '{task['title']}'?"
                )

                confirm_col, cancel_col = st.columns(2)

                with confirm_col:

                    if st.button(
                        "Yes, Delete",
                        key=f"confirm_delete_task_{task_id}"
                    ):

                        response_status, response = api_request(
                            "DELETE",
                            f"/tasks/{task_id}",
                            token=token
                        )

                        if response_status == 200:

                            del st.session_state[
                                "confirm_delete_task_id"
                            ]

                            st.success("Task deleted successfully!")
                            st.rerun()

                        else:
                            st.error(
                                response.get(
                                    "message",
                                    "Unable to delete task."
                                )
                            )

                with cancel_col:

                    if st.button(
                        "Cancel",
                        key=f"cancel_delete_task_{task_id}"
                    ):

                        del st.session_state[
                            "confirm_delete_task_id"
                        ]

                        st.rerun()
