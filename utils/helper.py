import os
from datetime import datetime
from typing import Any, Dict, List

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT_DIR = os.path.dirname(os.path.dirname(__file__))


def ensure_app_state() -> None:
    from database.db import DatabaseManager
    from utils.ai import AIHealthAssistant
    from utils.auth import AuthManager

    if "db_manager" not in st.session_state:
        db_manager = DatabaseManager(os.path.join(ROOT_DIR, "database", "database.db"))
        db_manager.init_db()
        st.session_state["db_manager"] = db_manager

    if "auth_manager" not in st.session_state:
        st.session_state["auth_manager"] = AuthManager(st.session_state["db_manager"])

    if "assistant" not in st.session_state:
        st.session_state["assistant"] = AIHealthAssistant()

    if "app_initialized" not in st.session_state:
        st.session_state["app_initialized"] = True
        build_sample_data(st.session_state["db_manager"])


def apply_theme() -> None:
    st.set_page_config(page_title="AI Healthcare Coordinator", page_icon="🩺", layout="wide")
    with open(os.path.join(ROOT_DIR, "assets", "styles.css"), "r", encoding="utf-8") as file:
        css = file.read()
    if st.session_state.get("dark_mode", False):
        css += """
        :root {
            --background: #090d16;
            --card: #151f32;
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --border: #1e293b;
            --shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.3), 0 4px 6px -4px rgba(0, 0, 0, 0.3);
        }
        .stApp { 
            background: linear-gradient(135deg, #020617 0%, #0f172a 100%) !important; 
            color: #f8fafc !important; 
        }
        .metric-card { 
            background: #0f172a !important; 
            color: #f8fafc !important; 
            border-color: #1e293b !important; 
            box-shadow: 0 10px 15px -3px rgba(0,0,0,0.5) !important;
        }
        .metric-card p {
            color: #f8fafc !important;
        }
        .metric-icon {
            background: #1e293b !important;
            border-color: #334155 !important;
        }
        .stTextInput > div > div > input, 
        .stSelectbox > div > div > select, 
        .stTextArea > div > textarea,
        .stNumberInput > div > div > input { 
            background-color: #0f172a !important; 
            color: #f8fafc !important; 
            border-color: #1e293b !important; 
        }
        /* Fix text elements in dark mode */
        h1, h2, h3, h4, h5, h6, p, span, label, div[data-testid="stMarkdownContainer"] p {
            color: #f8fafc !important;
        }
        .hero-card p {
            color: #ccfbf1 !important;
        }
        .hero-card h2, .hero-card h3 {
            color: #ffffff !important;
        }
        .stDataFrame div, .stTable div {
            color: #f8fafc !important;
        }
        """
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def page_header(title: str, subtitle: str) -> None:
    ensure_app_state()
    st.markdown(
        f"""
        <div class="hero-card">
            <h2>{title}</h2>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(title: str, value: str, icon: str) -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-icon">{icon}</div>
            <div>
                <h4>{title}</h4>
                <p>{value}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_info_banner(message: str) -> None:
    st.info(message)


def show_success(message: str) -> None:
    st.success(message)


def show_error(message: str) -> None:
    st.error(message)


def render_footer() -> None:
    st.markdown(
        """
        <div class="metric-card" style="margin-top: 1.5rem; text-align: center; justify-content: center; width: 100%;">
            <p style="font-size: 0.9rem; color: var(--text-secondary); font-weight: 500;">
                🩺 AI Healthcare Coordinator • Version 1.0.0 • Portfolio Portfolio-Ready Application
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def build_sample_data(db_manager: Any) -> None:
    if db_manager.get_stats()["patient_count"] > 0:
        return
    
    # Patients Data
    db_manager.add_patient(
        "Asha Rao",
        32,
        "Female",
        "9876543210",
        "asha@example.com",
        "O+",
        "Mumbai",
        "Asthma",
        "9999999999",
    )
    db_manager.add_patient(
        "Rohan Sharma",
        45,
        "Male",
        "9123456780",
        "rohan@example.com",
        "A+",
        "Delhi",
        "Hypertension",
        "9888888888",
    )
    db_manager.add_patient(
        "Drithi Patel",
        28,
        "Female",
        "9988776655",
        "drithi@example.com",
        "B+",
        "Bengaluru",
        "Diabetes",
        "9777777777",
    )
    db_manager.add_patient(
        "Vikram Singh",
        60,
        "Male",
        "9876123450",
        "vikram@example.com",
        "O-",
        "Chennai",
        "Heart Disease",
        "9666666666",
    )
    db_manager.add_patient(
        "Meera Nair",
        19,
        "Female",
        "9555444333",
        "meera@example.com",
        "AB+",
        "Kochi",
        "Allergies",
        "9555555555",
    )

    # Appointments Data
    db_manager.add_appointment("Dr. Mehta", "Asha Rao", "Cardiology", "2026-07-15", "10:00", "Annual Checkup", "Scheduled")
    db_manager.add_appointment("Dr. Kumar", "Rohan Sharma", "Neurology", "2026-07-15", "14:00", "Follow-up", "Scheduled")
    db_manager.add_appointment("Dr. Iyer", "Drithi Patel", "Endocrinology", "2026-07-16", "09:30", "Thyroid review", "Scheduled")
    db_manager.add_appointment("Dr. Mehta", "Vikram Singh", "Cardiology", "2026-07-16", "11:00", "ECG checkup", "Scheduled")
    db_manager.add_appointment("Dr. Roy", "Meera Nair", "Pediatrics", "2026-07-14", "15:00", "Routine checkup", "Completed")

    # Reminders Data
    db_manager.add_reminder("Metformin", True, False, True, "2026-07-14", "2026-07-28", "Drithi Patel")
    db_manager.add_reminder("Amlodipine", True, False, False, "2026-07-14", "2026-07-30", "Rohan Sharma")
    db_manager.add_reminder("Albuterol Inhaler", False, True, False, "2026-07-14", "2026-07-20", "Asha Rao")
    db_manager.add_reminder("Atorvastatin", False, False, True, "2026-07-14", "2026-07-25", "Vikram Singh")
