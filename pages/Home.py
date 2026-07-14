from datetime import datetime
import pandas as pd
import streamlit as st

from utils.helper import metric_card, page_header, show_info_banner


def render_home() -> None:
    # Use current date from datetime
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    page_header(
        "Welcome to your care workspace", 
        f"Your AI healthcare coordinator is ready to help you manage daily clinics, patient follow-ups, reminders, and wellness support. Date: {today_str}"
    )

    st.markdown(
        """
        <div class="metric-card" style="padding: 1rem 1.2rem; margin-bottom: 1rem;">
            <h4 style="margin: 0 0 0.4rem 0;">🧠 Designed for smart care coordination</h4>
            <p style="margin: 0;">This platform combines patient registration, appointment scheduling, medication reminders, emergency contacts, analytics, and AI assistance into one streamlined support experience.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    db_manager = st.session_state["db_manager"]
    
    # Calculate live stats
    stats = db_manager.get_stats()
    all_appointments = db_manager.list_appointments()
    all_reminders = db_manager.list_reminders()
    
    # Count today's appointments
    today_appointments = [a for a in all_appointments if a["appointment_date"] == today_str]
    today_app_count = len(today_appointments)
    
    # Count active reminders for today
    active_reminders = [
        r for r in all_reminders 
        if r["start_date"] <= today_str <= r["end_date"]
    ]
    active_rem_count = len(active_reminders)

    # 4 Metric Cards Row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        metric_card("Total Patients", str(stats["patient_count"]), "👥")
    with col2:
        metric_card("Today's Appointments", str(today_app_count), "📅")
    with col3:
        metric_card("Active Reminders", str(active_rem_count), "💊")
    with col4:
        metric_card("AI Assistant Status", "Online & Ready", "🤖")

    st.markdown("---")

    # Main columns
    left_col, right_col = st.columns([3, 2])

    with left_col:
        st.subheader("📋 Today's Appointments")
        if today_appointments:
            df_today = pd.DataFrame(today_appointments)[
                ["patient_name", "doctor_name", "department", "appointment_time", "reason", "status"]
            ]
            df_today.columns = ["Patient", "Doctor", "Department", "Time", "Reason", "Status"]
            st.dataframe(df_today, use_container_width=True, hide_index=True)
        else:
            st.markdown(
                """
                <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:1rem; margin-bottom:1rem;">
                    <strong>No appointments are scheduled for today.</strong><br>
                    Use the appointment booking page to add the next clinical visit and keep the day organized.
                </div>
                """,
                unsafe_allow_html=True,
            )
            
        st.subheader("💊 Active Medication Schedules")
        if active_reminders:
            rem_data = []
            for r in active_reminders:
                times = []
                if r["morning"]: times.append("Morning")
                if r["afternoon"]: times.append("Afternoon")
                if r["night"]: times.append("Night")
                rem_data.append({
                    "Patient": r.get("patient_name") or "General",
                    "Medicine": r["medicine_name"],
                    "Schedule": ", ".join(times),
                    "Duration": f"{r['start_date']} to {r['end_date']}"
                })
            st.dataframe(pd.DataFrame(rem_data), use_container_width=True, hide_index=True)
        else:
            st.markdown(
                """
                <div style="background:#f0fdfa; border:1px solid #ccfbf1; border-radius:12px; padding:1rem; margin-bottom:1rem;">
                    <strong>No medication reminders are active today.</strong><br>
                    Open the medicine reminder page to add dose schedules for patients and monitor adherence.
                </div>
                """,
                unsafe_allow_html=True,
            )

    with right_col:
        st.subheader("⚡ Quick Actions")

        st.markdown(
            """
            <div style="background-color: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 1rem; margin-bottom: 1rem;">
                <h5 style="margin: 0 0 0.5rem 0; color: var(--primary);">🩺 AI Health Assistant</h5>
                <p style="margin: 0; font-size: 0.85rem; color: var(--text-secondary);">
                    Use the <b>AI Health Assistant</b> section to get wellness tips, scheduling help, and friendly guidance when you need a quick decision-support companion.
                </p>
            </div>
            <div style="background-color: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 1rem; margin-bottom: 1rem;">
                <h5 style="margin: 0 0 0.5rem 0; color: var(--primary);">📝 Patient Registration</h5>
                <p style="margin: 0; font-size: 0.85rem; color: var(--text-secondary);">
                    Enroll new patients, review their demographics, and keep their health history organized in one secure directory.
                </p>
            </div>
            <div style="background-color: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 1rem;">
                <h5 style="margin: 0 0 0.5rem 0; color: var(--primary);">🚨 Emergency Protocol</h5>
                <p style="margin: 0; font-size: 0.85rem; color: var(--text-secondary);">
                    Keep emergency numbers close at hand and ensure urgent contacts are always available when coordination matters most.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
