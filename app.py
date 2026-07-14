import importlib
import os
import sys

import bcrypt
import streamlit as st

sys.path.append(os.path.dirname(__file__))

from database.db import DatabaseManager
from utils.ai import AIHealthAssistant
from utils.auth import AuthManager
from utils.helper import apply_theme, build_sample_data, ensure_app_state, render_footer, show_error, show_success


DB_PATH = os.path.join(os.path.dirname(__file__), "database", "database.db")


def get_page_module_name(page_name: str):
    """Map sidebar page names to their Python modules."""
    page_map = {
        "Home": "pages.Home",
        "Patient Registration": "pages.Patient_Registration",
        "Appointment Booking": "pages.Appointment_Booking",
        "AI Health Assistant": "pages.AI_Health_Assistant",
        "Symptom Checker": "pages.Symptom_Checker",
        "Medicine Reminder": "pages.Medicine_Reminder",
        "Patient Records": "pages.Patient_Records",
        "Analytics": "pages.Analytics",
        "Emergency Contacts": "pages.Emergency_Contacts",
        "Health Tips": "pages.Health_Tips",
        "Profile": "pages.Profile",
    }
    return page_map.get(page_name)


def init_app() -> None:
    ensure_app_state()


def login_page() -> None:
    st.markdown(
        """
        <div class="hero-card" style="text-align: center; padding: 2.5rem 2rem; border-radius: 20px;">
            <h1 style="color: white; margin: 0 0 0.5rem 0; font-size: 2.5rem;">🩺 AI Healthcare Coordinator</h1>
            <p style="color: #ccfbf1; margin: 0; font-size: 1.1rem; font-weight: 500;">
                A smart care coordination portal for patients, clinicians, and caregivers to manage records, appointments, reminders, and AI-guided wellness support.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([1.05, 0.95])
    with col1:
        st.image("https://images.unsplash.com/photo-1576091160550-2173dba999ef?auto=format&fit=crop&w=900&q=80", use_container_width=True)
        st.markdown(
            """
            <div class="metric-card" style="padding: 1rem 1.2rem; margin-top: 1rem;">
                <h4 style="margin: 0 0 0.4rem 0;">🌟 Why this platform stands out</h4>
                <p style="margin: 0;">Live scheduling, secure patient directory, reminder automation, emergency contact access, and AI wellness assistance — all in a single coordinated workspace.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        tab_login, tab_signup = st.tabs(["🔒 Account Login", "📝 Create Coordinator Account"])

        with tab_login:
            st.write("Enter your credentials to access the healthcare workspace.")
            username = st.text_input("Username", key="login_username")
            password = st.text_input("Password", type="password", key="login_password")

            if st.button("Log In", use_container_width=True):
                error = st.session_state["auth_manager"].login(username.strip(), password)
                if error:
                    show_error(error)
                else:
                    show_success(f"Welcome back, {username}!")
                    st.session_state["auth_user"] = username.strip()
                    st.rerun()

        with tab_signup:
            st.write("Register a new coordinator account.")
            full_name = st.text_input("Full Name", key="signup_name")
            new_username = st.text_input("Username", key="signup_username")
            new_email = st.text_input("Email", key="signup_email")
            new_password = st.text_input("Password", type="password", key="signup_password")
            confirm_password = st.text_input("Confirm Password", type="password", key="signup_confirm")

            if st.button("Register Account", use_container_width=True):
                error = st.session_state["auth_manager"].signup(
                    full_name.strip(),
                    new_username.strip(),
                    new_email.strip(),
                    new_password,
                    confirm_password,
                )
                if error:
                    show_error(error)
                else:
                    show_success("Account created successfully. Opening your workspace...")
                    st.session_state["auth_user"] = new_username.strip()
                    st.rerun()


def main() -> None:
    init_app()
    
    # Initialize dark mode in state if not present
    if "dark_mode" not in st.session_state:
        st.session_state["dark_mode"] = False
        
    # Apply initial theme configuration
    apply_theme()
    
    if "auth_user" not in st.session_state:
        login_page()
        render_footer()
        return

    # Sidebar Dashboard Controls
    st.sidebar.title("🩺 Healthcare Dashboard")
    st.sidebar.caption(f"Logged in as: **{st.session_state['auth_user']}**")
    
    # Dark Mode checkbox
    dark = st.sidebar.checkbox("🌙 Enable Dark Mode Theme", value=st.session_state["dark_mode"])
    if dark != st.session_state["dark_mode"]:
        st.session_state["dark_mode"] = dark
        st.rerun()
        
    page = st.sidebar.radio(
        "Navigation Directory", 
        [
            "🏠 Home", 
            "👤 Patient Registration", 
            "📅 Appointment Booking", 
            "🤖 AI Health Assistant", 
            "🩺 Symptom Checker", 
            "💊 Medicine Reminder", 
            "📂 Patient Records", 
            "📊 Analytics", 
            "🚨 Emergency Contacts", 
            "💡 Health Tips", 
            "⚙️ Profile"
        ], 
        index=0
    )
    
    st.sidebar.divider()
    if st.sidebar.button("🚪 Logout Session", use_container_width=True):
        st.session_state["auth_manager"].logout()
        st.rerun()

    cleaned_page = page.split(" ", 1)[1] if " " in page else page
    module_name = get_page_module_name(cleaned_page)

    if module_name:
        module = importlib.import_module(module_name)
        render_fn_name = {
            "pages.Home": "render_home",
            "pages.Patient_Registration": "render_patient_registration",
            "pages.Appointment_Booking": "render_appointment_booking",
            "pages.AI_Health_Assistant": "render_ai_assistant",
            "pages.Symptom_Checker": "render_symptom_checker",
            "pages.Medicine_Reminder": "render_medicine_reminder",
            "pages.Patient_Records": "render_patient_records",
            "pages.Analytics": "render_analytics",
            "pages.Emergency_Contacts": "render_emergency_contacts",
            "pages.Health_Tips": "render_health_tips",
            "pages.Profile": "render_profile",
        }.get(module_name)
        if render_fn_name:
            render_fn = getattr(module, render_fn_name)
            render_fn()
        else:
            show_error("The requested page is not available.")
    else:
        show_error("The requested page is not available.")

    render_footer()


if __name__ == "__main__":
    main()
