
import streamlit as st
from html import escape
from frontend.components.api import api_request


def show_courses():

    token = st.session_state.get("token")

    # Font Awesome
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

            .course-heading {
                font-size: 19px;
                font-weight: 600;
                color: #800020;
                margin-bottom: 8px;
            }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div class="section-heading">
            <i class="fa-solid fa-book-open"></i>
            Course Management
        </div>
    """, unsafe_allow_html=True)

    st.write("Add and manage your academic courses.")

    # ---------------------------------
    # SUCCESS MESSAGES
    # ---------------------------------

    if "course_flash" in st.session_state:
        st.success(st.session_state.course_flash)
        del st.session_state.course_flash

    # ---------------------------------
    # ADD NEW COURSE
    # ---------------------------------

    st.markdown("""
        <div class="section-heading">
            <i class="fa-solid fa-circle-plus"></i>
            Add New Course
        </div>
    """, unsafe_allow_html=True)

    with st.form("add_course_form", clear_on_submit=True):

        course_name = st.text_input("Course Name")
        course_code = st.text_input("Course Code (Optional)")

        submitted = st.form_submit_button(
            "Add Course",
            use_container_width=True
        )

        if submitted:

            if not course_name.strip():
                st.error("Please enter a course name.")

            else:

                status, result = api_request(
                    "POST",
                    "/courses/",
                    token=token,
                    data={
                        "course_name": course_name.strip(),
                        "course_code": course_code.strip()
                    }
                )

                if status == 201:
                    st.session_state.course_flash = (
                        "Course added successfully!"
                    )
                    st.rerun()

                else:
                    st.error(
                        result.get(
                            "message",
                            "Unable to add course."
                        )
                    )

    st.divider()

    # ---------------------------------
    # LOAD COURSES
    # ---------------------------------

    st.markdown("""
        <div class="section-heading">
            <i class="fa-solid fa-book"></i>
            My Courses
        </div>
    """, unsafe_allow_html=True)

    status, result = api_request(
        "GET",
        "/courses/",
        token=token
    )

    if status != 200:
        st.error(
            result.get("message", "Unable to load courses.")
        )
        return

    courses = result.get("courses", [])

    if not courses:
        st.info("No courses added yet. Add your first course!")
        return

    # ---------------------------------
    # DISPLAY COURSES
    # ---------------------------------

    for course in courses:

        course_id = course["id"]
        course_name = course.get("course_name", "Unnamed Course")
        course_code = course.get("course_code") or ""

        with st.container(border=True):

            safe_course_name = escape(str(course_name))

            st.markdown(
                f"""
                <div class="course-heading">
                    <i class="fa-solid fa-book-open"></i>
                    {safe_course_name}
                </div>
                """,
                unsafe_allow_html=True
            )

            st.caption(
                f"Course Code: {course_code or 'Not specified'}"
            )

            col1, col2 = st.columns(2)

            # ---------------------------------
            # EDIT COURSE
            # ---------------------------------

            with col1:

                with st.expander("Edit Course"):

                    with st.form(f"edit_course_{course_id}"):

                        edit_name = st.text_input(
                            "Course Name",
                            value=course_name
                        )

                        edit_code = st.text_input(
                            "Course Code",
                            value=course_code
                        )

                        save = st.form_submit_button(
                            "Save Changes",
                            use_container_width=True
                        )

                        if save:

                            if not edit_name.strip():
                                st.error("Course name is required.")

                            else:

                                update_status, update_result = api_request(
                                    "PUT",
                                    f"/courses/{course_id}",
                                    token=token,
                                    data={
                                        "course_name": edit_name.strip(),
                                        "course_code": edit_code.strip()
                                    }
                                )

                                if update_status == 200:

                                    st.session_state.course_flash = (
                                        "Course updated successfully!"
                                    )
                                    st.rerun()

                                else:
                                    st.error(
                                        update_result.get(
                                            "message",
                                            "Unable to update course."
                                        )
                                    )

            # ---------------------------------
            # DELETE COURSE
            # ---------------------------------

            with col2:

                if st.button(
                    "Delete Course",
                    key=f"delete_course_{course_id}",
                    use_container_width=True
                ):

                    st.session_state[
                        "confirm_delete_course_id"
                    ] = course_id

            # ---------------------------------
            # DELETE CONFIRMATION
            # ---------------------------------

            if st.session_state.get(
                "confirm_delete_course_id"
            ) == course_id:

                st.warning(
                    f"Are you sure you want to delete '{course_name}'?"
                )

                confirm_col, cancel_col = st.columns(2)

                with confirm_col:

                    if st.button(
                        "Yes, Delete",
                        key=f"confirm_delete_{course_id}"
                    ):

                        delete_status, delete_result = api_request(
                            "DELETE",
                            f"/courses/{course_id}",
                            token=token
                        )

                        if delete_status == 200:

                            del st.session_state[
                                "confirm_delete_course_id"
                            ]

                            st.session_state.course_flash = (
                                "Course deleted successfully!"
                            )

                            st.rerun()

                        else:
                            st.error(
                                delete_result.get(
                                    "message",
                                    "Unable to delete course."
                                )
                            )

                with cancel_col:

                    if st.button(
                        "Cancel",
                        key=f"cancel_delete_{course_id}"
                    ):

                        del st.session_state[
                            "confirm_delete_course_id"
                        ]

                        st.rerun()
