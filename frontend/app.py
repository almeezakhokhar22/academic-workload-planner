
import streamlit as st
import streamlit.components.v1 as components

from frontend.components.api import login, register, get_current_user
from frontend.pages.dashboard import show_dashboard
from frontend.pages.courses import show_courses
from frontend.pages.tasks import show_tasks
from frontend.pages.schedule import show_schedule


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Academic Workload Planner",
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="collapsed"
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "token" not in st.session_state:
    st.session_state.token = None

if "user" not in st.session_state:
    st.session_state.user = None

if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "Login"


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #FAF2F5, #F4E5EB);
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 900px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border: 1px solid #F0DCE4;
    border-radius: 25px;
    box-shadow: 0 12px 35px rgba(104,27,50,0.12);
}

.st-key-login_panel {
    background: linear-gradient(145deg, #681B32, #451020);
    border-radius: 20px;
    padding: 28px 22px;
    min-height: 590px;
    justify-content: center;
}

.panel-heading {
    color: white;
    font-size: 35px;
    font-weight: 800;
    text-align: center;
}

.panel-description {
    color: #F2DCE4;
    font-size: 12px;
    text-align: center;
    margin-bottom: 25px;
}

.st-key-login_panel label {
    color: white !important;
}

.st-key-login_panel input {
    background: #F8E4EB !important;
    border: 1px solid #E9C4D1 !important;
    border-radius: 30px !important;
    color: #451020 !important;
    min-height: 45px;
}

.st-key-login_panel .stButton > button,
.st-key-login_panel .stFormSubmitButton > button {
    background: transparent !important;
    border: 2px solid white !important;
    border-radius: 30px !important;
    color: white !important;
    min-height: 45px;
    font-weight: 700;
    transition: 0.3s ease;
}

.st-key-login_panel .stButton > button:hover,
.st-key-login_panel .stFormSubmitButton > button:hover {
    background: white !important;
    color: #681B32 !important;
}

.footer {
    text-align: center;
    color: #947581;
    font-size: 11px;
    padding: 18px;
}

@media(max-width:650px) {
    .block-container {
        padding: 1rem 0.7rem;
    }

    .st-key-login_panel {
        min-height: auto;
    }
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LEFT ILLUSTRATION
# --------------------------------------------------

def show_illustration():

    components.html("""
    <!DOCTYPE html>
    <html>
    <head>
    <style>

    * { box-sizing: border-box; }

    body {
        margin: 0;
        font-family: Arial, sans-serif;
        background: transparent;
    }

    .illustration {
        height: 570px;
        padding: 25px 12px;
        border-radius: 20px;
        background: linear-gradient(160deg,#FFF9FB,#F1DCE5);
        text-align: center;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        overflow: hidden;
    }

    .sparkle {
        color: #A64C6B;
        font-size: 25px;
        animation: sparkle 2s infinite;
    }

    .cap {
        font-size: 65px;
        display: inline-block;
        animation: float 3s ease-in-out infinite;
    }

    .brand {
        color: #681B32;
        font-size: 25px;
        font-weight: 800;
        line-height: 1.35;
        margin-top: 10px;
    }

    .subtitle {
        color: #795563;
        font-size: 13px;
        margin-top: 8px;
    }

    .academic-art {
        font-size: 35px;
        margin: 12px;
    }

    .books {
        font-size: 75px;
        animation: bookFloat 4s infinite;
    }

    .quote {
        color: #681B32;
        font-size: 19px;
        font-weight: bold;
        font-style: italic;
    }

    @keyframes float {
        0%,100% { transform: translateY(0) rotate(-5deg); }
        50% { transform: translateY(-12px) rotate(5deg); }
    }

    @keyframes bookFloat {
        0%,100% { transform: translateY(0); }
        50% { transform: translateY(-7px); }
    }

    @keyframes sparkle {
        0%,100% { opacity: .4; transform: scale(.8); }
        50% { opacity: 1; transform: scale(1.2); }
    }

    </style>
    </head>

    <body>
        <div class="illustration">

            <div>
                <div class="sparkle">✦ ✧ ✦</div>
                <div class="cap">🎓</div>

                <div class="brand">
                    Academic<br>
                    Workload Planner
                </div>

                <div class="subtitle">
                    Smart Academic Management System
                </div>
            </div>

            <div>
                <div class="academic-art">📅 ⏰</div>
                <div class="books">📚</div>
                <div class="academic-art">🖊️ 📖 ✨</div>
            </div>

            <div class="quote">
                Your Smart Study Space
                <div class="sparkle">♡ ✦ ♡</div>
            </div>

        </div>
    </body>
    </html>
    """, height=590, scrolling=False)


# --------------------------------------------------
# LOGIN
# --------------------------------------------------

def show_login():

    st.markdown(
        '<div class="panel-heading">Sign In</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="panel-description">'
        'Welcome back! Manage your academic journey.'
        '</div>',
        unsafe_allow_html=True
    )

    with st.form("login_form"):

        email = st.text_input(
            "Email Address",
            placeholder="Enter your email"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password"
        )

        submitted = st.form_submit_button(
            "Sign In →",
            use_container_width=True
        )

        if submitted:

            if not email.strip() or not password:
                st.error("Please enter your email and password.")

            else:

                with st.spinner("Signing you in..."):

                    status, result = login(
                        email.strip(),
                        password
                    )

                if status == 200 and result.get("access_token"):

                    st.session_state.token = result["access_token"]
                    st.session_state.user = result.get("user", {})

                    st.rerun()

                else:
                    st.error(
                        result.get(
                            "message",
                            "Invalid email or password."
                        )
                    )

    st.markdown(
        '<p style="text-align:center;color:white;">'
        "Don't have an account?</p>",
        unsafe_allow_html=True
    )

    if st.button("Create Account", use_container_width=True):

        st.session_state.auth_mode = "Register"
        st.rerun()


# --------------------------------------------------
# REGISTRATION
# --------------------------------------------------

def show_register():

    st.markdown(
        '<div class="panel-heading">Sign Up</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="panel-description">'
        'Create your academic planner account.'
        '</div>',
        unsafe_allow_html=True
    )

    with st.form("register_form"):

        name = st.text_input(
            "Full Name",
            placeholder="Enter your name"
        )

        email = st.text_input(
            "Email Address",
            placeholder="Enter your email"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Create a password"
        )

        confirm = st.text_input(
            "Confirm Password",
            type="password",
            placeholder="Re-enter your password"
        )

        submitted = st.form_submit_button(
            "Create Account →",
            use_container_width=True
        )

        if submitted:

            if not name.strip() or not email.strip() or not password:
                st.error("Please complete all fields.")

            elif len(password) < 8:
                st.error("Password must contain at least 8 characters.")

            elif password != confirm:
                st.error("Passwords do not match.")

            else:

                with st.spinner("Creating your account..."):

                    status, result = register(
                        name.strip(),
                        email.strip(),
                        password
                    )

                if status in (200, 201):

                    st.success("Account created! Please sign in.")
                    st.session_state.auth_mode = "Login"
                    st.rerun()

                else:
                    st.error(
                        result.get(
                            "message",
                            "Registration failed."
                        )
                    )

    if st.button("← Back to Login", key="back_login"):

        st.session_state.auth_mode = "Login"
        st.rerun()


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

if st.session_state.token:

    status, result = get_current_user(st.session_state.token)

    if status == 200:

        st.session_state.user = result.get(
            "user",
            st.session_state.user
        )

        # NAVIGATION

        page = st.radio(
            "Navigation",
            ["Dashboard", "Courses", "Tasks", "Schedule"],
            horizontal=True
        )

        # PAGE ROUTING

        if page == "Dashboard":
            show_dashboard()

        elif page == "Courses":
            show_courses()

        elif page == "Tasks":
            show_tasks()

        elif page == "Schedule":
            show_schedule()

        # LOGOUT

        st.divider()

        if st.button("Logout", key="main_logout"):

            st.session_state.token = None
            st.session_state.user = None
            st.session_state.auth_mode = "Login"

            st.rerun()

    elif status == 401:

        st.session_state.token = None
        st.session_state.user = None
        st.session_state.auth_mode = "Login"

        st.warning("Your session has expired. Please sign in again.")
        st.rerun()

    else:

        st.error(
            result.get(
                "message",
                "Unable to verify your session. Please try again."
            )
        )

else:

    left, right = st.columns([1, 1])

    with left:
        show_illustration()

    with right:

        with st.container(border=True):

            with st.container(key="login_panel"):

                if st.session_state.auth_mode == "Login":
                    show_login()

                else:
                    show_register()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown(
    '<div class="footer">'
    'Academic Workload Planner | Smart Academic Management System'
    '</div>',
    unsafe_allow_html=True
)
