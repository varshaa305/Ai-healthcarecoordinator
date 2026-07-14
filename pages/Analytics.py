import pandas as pd
import plotly.express as px
import streamlit as st

from utils.helper import page_header, show_info_banner


def render_analytics() -> None:
    page_header("Analytics Dashboard", "Visualize and monitor clinic trends, patient demographics, and medication patterns.")
    db_manager = st.session_state["db_manager"]
    
    # Fetch datasets
    patients = pd.DataFrame(db_manager.list_patients())
    appointments = pd.DataFrame(db_manager.list_appointments())
    reminders = pd.DataFrame(db_manager.list_reminders())

    if patients.empty:
        st.markdown(
            """
            <div style="background:#fefce8; border:1px solid #fde68a; border-radius:12px; padding:1rem; margin-bottom:1rem;">
                <strong>No clinical data is available yet.</strong><br>
                Add patients, appointments, and reminders to populate the charts and analytics dashboard.
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    # Theme parameters
    plotly_template = "plotly_white"
    color_discrete_sequence = ["#0f766e", "#2563eb", "#f59e0b", "#10b981", "#8b5cf6"]

    st.subheader("👥 Patient Demographics")
    col1, col2 = st.columns(2)

    with col1:
        # Patients by Gender
        gender_counts = patients["gender"].value_counts().reset_index()
        gender_counts.columns = ["Gender", "Count"]
        gender_chart = px.pie(
            gender_counts, 
            values="Count", 
            names="Gender", 
            title="Patients by Gender Ratio",
            hole=0.4,
            template=plotly_template,
            color_discrete_sequence=color_discrete_sequence
        )
        st.plotly_chart(gender_chart, use_container_width=True)

    with col2:
        # Age Distribution
        age_chart = px.histogram(
            patients, 
            x="age", 
            nbins=10, 
            title="Age Distribution Profile",
            labels={"age": "Age (years)"},
            template=plotly_template,
            color_discrete_sequence=["#0f766e"]
        )
        age_chart.update_layout(yaxis_title="Patient Count")
        st.plotly_chart(age_chart, use_container_width=True)

    st.markdown("---")
    st.subheader("📅 Appointments & Workload")
    col3, col4 = st.columns(2)

    with col3:
        # Appointments per Day
        if not appointments.empty:
            app_counts = appointments["appointment_date"].value_counts().reset_index()
            app_counts.columns = ["Date", "Appointments Count"]
            app_counts = app_counts.sort_values(by="Date")
            
            day_chart = px.line(
                app_counts, 
                x="Date", 
                y="Appointments Count", 
                title="Appointments Scheduled Over Time",
                markers=True,
                template=plotly_template,
                color_discrete_sequence=["#2563eb"]
            )
            st.plotly_chart(day_chart, use_container_width=True)
        else:
            show_info_banner("No appointments scheduled to display timelines.")

    with col4:
        # Department-wise Patients (Appointments by department)
        if not appointments.empty:
            dept_counts = appointments["department"].value_counts().reset_index()
            dept_counts.columns = ["Department", "Appointments"]
            
            dept_chart = px.bar(
                dept_counts, 
                x="Department", 
                y="Appointments", 
                title="Active Appointments by Department",
                template=plotly_template,
                color="Department",
                color_discrete_sequence=color_discrete_sequence
            )
            st.plotly_chart(dept_chart, use_container_width=True)
        else:
            show_info_banner("No appointments scheduled to analyze department allocations.")

    st.markdown("---")
    st.subheader("💊 Medication Usage Overview")

    if not reminders.empty:
        # Reshape reminders to count morning, afternoon, and night frequencies
        total_morning = reminders["morning"].sum()
        total_afternoon = reminders["afternoon"].sum()
        total_night = reminders["night"].sum()
        
        usage_df = pd.DataFrame({
            "Intake Schedule": ["Morning 🌅", "Afternoon ☀️", "Night 🌙"],
            "Doses Configured": [total_morning, total_afternoon, total_night]
        })
        
        reminder_chart = px.bar(
            usage_df, 
            x="Intake Schedule", 
            y="Doses Configured", 
            title="Dosage Time Configurations across Active Reminders",
            template=plotly_template,
            color="Intake Schedule",
            color_discrete_sequence=["#14b8a6", "#f59e0b", "#1e3a8a"]
        )
        st.plotly_chart(reminder_chart, use_container_width=True)
    else:
        show_info_banner("No medication schedules configured to generate usage graphs.")

    # CSV Exports
    st.markdown("---")
    st.subheader("📥 Export Dataset Log Files")
    col5, col6 = st.columns(2)
    
    with col5:
        st.write("Download full Patient Directory Registry:")
        csv_patients = patients.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Patients CSV Registry", 
            data=csv_patients, 
            file_name="patient_directory.csv", 
            mime="text/csv",
            use_container_width=True
        )

    with col6:
        st.write("Download clinical Appointments Registry:")
        if not appointments.empty:
            csv_apps = appointments.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Download Appointments CSV Registry", 
                data=csv_apps, 
                file_name="appointments_schedule.csv", 
                mime="text/csv",
                use_container_width=True
            )
        else:
            st.button("Appointments CSV Registry (No Data Available)", disabled=True, use_container_width=True)
