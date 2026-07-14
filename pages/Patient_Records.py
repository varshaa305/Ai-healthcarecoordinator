from datetime import datetime
import pandas as pd
import streamlit as st
from fpdf import FPDF

from utils.helper import page_header, show_error, show_success, show_info_banner


def generate_patient_pdf(patient: dict, appointments: list, reminders: list) -> bytes:
    """Generate in-memory PDF using fpdf2."""
    pdf = FPDF()
    pdf.add_page()
    
    # Document Title
    pdf.set_font("helvetica", "B", 16)
    pdf.set_text_color(15, 118, 110)  # Teal Color
    pdf.cell(0, 15, "MEDICAL RECORD SUMMARY", ln=True, align="C")
    
    pdf.set_draw_color(226, 232, 240)
    pdf.line(10, 25, 200, 25)
    pdf.ln(8)
    
    # Profile Header
    pdf.set_font("helvetica", "B", 12)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 8, "1. Patient Profile Details", ln=True)
    pdf.ln(2)
    
    details = [
        ("Patient ID", patient["patient_id"]),
        ("Full Name", patient["name"]),
        ("Age", f"{patient['age']} years"),
        ("Gender", patient["gender"]),
        ("Phone Number", patient["phone"]),
        ("Email Address", patient["email"] or "N/A"),
        ("Blood Group", patient["blood_group"] or "N/A"),
        ("Emergency Contact", patient["emergency_contact"] or "N/A"),
        ("Home Address", patient["address"] or "N/A"),
        ("Medical History", patient["medical_history"] or "N/A")
    ]
    
    for label, val in details:
        pdf.set_font("helvetica", "B", 10)
        pdf.cell(45, 6, f"{label}:", border=0)
        pdf.set_font("helvetica", "", 10)
        if label in ["Home Address", "Medical History"]:
            pdf.multi_cell(0, 6, str(val))
        else:
            pdf.cell(0, 6, str(val), ln=True)
            
    pdf.ln(5)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    
    # Appointments History
    pdf.set_font("helvetica", "B", 12)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 8, "2. Clinical Appointments History", ln=True)
    pdf.ln(2)
    pdf.set_font("helvetica", "", 10)
    
    if appointments:
        for idx, app in enumerate(appointments, 1):
            pdf.cell(0, 6, f"{idx}. Date: {app['appointment_date']} at {app['appointment_time']} | Doctor: {app['doctor_name']} ({app['department']}) | Status: {app['status']}", ln=True)
    else:
        pdf.cell(0, 6, "No scheduled appointments recorded.", ln=True)
        
    pdf.ln(5)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    
    # Medication Reminders
    pdf.set_font("helvetica", "B", 12)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 8, "3. Medication Reminder Schedules", ln=True)
    pdf.ln(2)
    pdf.set_font("helvetica", "", 10)
    
    if reminders:
        for idx, r in enumerate(reminders, 1):
            times = []
            if r["morning"]: times.append("Morning")
            if r["afternoon"]: times.append("Afternoon")
            if r["night"]: times.append("Night")
            pdf.cell(0, 6, f"{idx}. Medicine: {r['medicine_name']} | Dose Times: {', '.join(times)} | Duration: {r['start_date']} to {r['end_date']}", ln=True)
    else:
        pdf.cell(0, 6, "No active medication reminder schedules recorded.", ln=True)
        
    # Signature Footer
    pdf.ln(15)
    pdf.set_font("helvetica", "I", 8)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(0, 5, f"Generated automatically on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} via AI Healthcare Coordinator System.", align="C")
    
    return bytes(pdf.output())


def render_patient_records() -> None:
    page_header("Patient Electronic Health Records (EHR)", "Search, review, and export comprehensive medical profiles.")
    db_manager = st.session_state["db_manager"]
    
    search_query = st.text_input("Type Patient Name, ID, or Phone to Search Records")
    patients = db_manager.list_patients(search_query)

    if patients:
        st.subheader("Select Patient Profile")
        patient_options = {f"{p['name']} ({p['patient_id']})": p for p in patients}
        selected_label = st.selectbox("Registered Patients", list(patient_options.keys()))
        patient = patient_options[selected_label]
        
        # Gather appointment and reminder history for this patient
        all_apps = db_manager.list_appointments()
        patient_apps = [a for a in all_apps if a["patient_name"] == patient["name"]]
        
        all_reminders = db_manager.list_reminders()
        patient_reminders = [r for r in all_reminders if r.get("patient_name") == patient["name"]]
        
        st.markdown("---")
        
        # Profile Display
        col1, col2 = st.columns([1, 1])
        with col1:
            st.markdown("#### 👤 Identification & Contact")
            st.markdown(f"**Patient ID:** `{patient['patient_id']}`")
            st.markdown(f"**Full Name:** {patient['name']}")
            st.markdown(f"**Age:** {patient['age']} years")
            st.markdown(f"**Gender:** {patient['gender']}")
            st.markdown(f"**Phone Number:** {patient['phone']}")
            st.markdown(f"**Email Address:** {patient['email'] or 'N/A'}")
            st.markdown(f"**Home Address:** {patient['address'] or 'N/A'}")
        with col2:
            st.markdown("#### 🩺 Clinical Profile Details")
            st.markdown(f"**Blood Group:** `{patient['blood_group'] or 'N/A'}`")
            st.markdown(f"**Emergency Contact:** {patient['emergency_contact'] or 'N/A'}")
            st.markdown(f"**Medical History:**")
            st.info(patient["medical_history"] or "No recorded medical history.")
            
        st.markdown("---")
        
        # Sub tables for history
        left_sub, right_sub = st.columns(2)
        with left_sub:
            st.markdown("#### 📅 Appointments History")
            if patient_apps:
                df_app = pd.DataFrame(patient_apps)[["appointment_date", "appointment_time", "doctor_name", "department", "status"]]
                df_app.columns = ["Date", "Time", "Doctor", "Department", "Status"]
                st.dataframe(df_app, use_container_width=True, hide_index=True)
            else:
                show_info_banner("No appointment history recorded.")
                
        with right_sub:
            st.markdown("#### 💊 Active Reminders")
            if patient_reminders:
                rem_list = []
                for r in patient_reminders:
                    times = []
                    if r["morning"]: times.append("Morning")
                    if r["afternoon"]: times.append("Afternoon")
                    if r["night"]: times.append("Night")
                    rem_list.append({
                        "Medicine": r["medicine_name"],
                        "Intake Times": ", ".join(times),
                        "Start Date": r["start_date"],
                        "End Date": r["end_date"]
                    })
                st.dataframe(pd.DataFrame(rem_list), use_container_width=True, hide_index=True)
            else:
                show_info_banner("No medication reminders scheduled.")

        # Document Export Panel
        st.markdown("---")
        st.subheader("📄 Document Export Actions")
        
        # Build the PDF in background and serve in a single click!
        try:
            pdf_bytes = generate_patient_pdf(patient, patient_apps, patient_reminders)
            st.download_button(
                label=f"📥 Download EHR PDF for {patient['name']}",
                data=pdf_bytes,
                file_name=f"EHR_{patient['patient_id']}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        except Exception as e:
            show_error(f"Error generating medical report PDF: {e}")
            
    else:
        st.markdown(
            """
            <div style="background:#eff6ff; border:1px solid #bfdbfe; border-radius:12px; padding:1rem; margin-bottom:1rem;">
                <strong>No matching patient records were found.</strong><br>
                Try a patient name, ID, or phone number from the registration directory to view their record and export a PDF.
            </div>
            """,
            unsafe_allow_html=True,
        )
