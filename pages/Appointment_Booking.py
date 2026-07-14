from datetime import datetime
import pandas as pd
import streamlit as st

from utils.helper import page_header, show_error, show_success


def render_appointment_booking() -> None:
    page_header("Appointment Booking", "Schedule and manage appointments while preventing doctor schedule conflicts.")
    db_manager = st.session_state["db_manager"]

    tab1, tab2 = st.tabs(["📅 Book New Appointment", "⚙️ Manage Scheduled Appointments"])

    patients = db_manager.list_patients()
    patient_names = [p["name"] for p in patients]

    with tab1:
        if not patient_names:
            st.info("Register a patient first before creating an appointment.")
        else:
            with st.form("book_appointment_form"):
                patient_name = st.selectbox("Select Patient", patient_names)
                doctor_name = st.text_input("Doctor Name *")
                department = st.selectbox("Department *", ["General Medicine", "Cardiology", "Neurology", "Endocrinology", "Pediatrics", "Dermatology", "Orthopedics", "Other"])

                col1, col2 = st.columns(2)
                with col1:
                    appointment_date = st.date_input("Date", min_value=datetime.today().date())
                with col2:
                    time_options = [f"{hour:02d}:{minute:02d}" for hour in range(8, 20) for minute in (0, 30)]
                    appointment_time = st.selectbox("Time Slot", time_options)

                reason = st.text_input("Reason / Symptoms")
                status = st.selectbox("Initial Status", ["Scheduled", "Completed", "Cancelled"])

                submitted = st.form_submit_button("Book Appointment")

            if submitted:
                if not doctor_name.strip():
                    show_error("Doctor name is required.")
                else:
                    date_value = appointment_date.strftime("%Y-%m-%d")
                    if db_manager.appointment_exists(doctor_name.strip(), date_value, appointment_time):
                        show_error(f"Scheduling conflict for Dr. {doctor_name} at {appointment_time} on {date_value}.")
                    else:
                        try:
                            db_manager.add_appointment(
                                doctor_name=doctor_name.strip(),
                                patient_name=patient_name,
                                department=department,
                                appointment_date=date_value,
                                appointment_time=appointment_time,
                                reason=reason.strip(),
                                status=status,
                            )
                            show_success("Appointment booked successfully.")
                            st.rerun()
                        except Exception as exc:
                            show_error(f"Error booking appointment: {exc}")

    with tab2:
        appointments = db_manager.list_appointments()
        if appointments:
            df_display = pd.DataFrame(appointments)[["id", "patient_name", "doctor_name", "department", "appointment_date", "appointment_time", "reason", "status"]]
            st.dataframe(df_display, use_container_width=True, hide_index=True)

            st.markdown("---")
            app_options = {f"{a['appointment_date']} {a['appointment_time']} - {a['patient_name']} with Dr. {a['doctor_name']}": a for a in appointments}
            selected_app_label = st.selectbox("Select Appointment to Modify", list(app_options.keys()))
            selected_app = app_options[selected_app_label]

            action = st.radio("Modification Type", ["Update Details", "Delete Appointment"], horizontal=True, key="app_action")

            if action == "Update Details":
                with st.form("edit_app_form"):
                    edit_doctor = st.text_input("Doctor Name", value=selected_app["doctor_name"])
                    edit_dept = st.selectbox("Department", ["General Medicine", "Cardiology", "Neurology", "Endocrinology", "Pediatrics", "Dermatology", "Orthopedics", "Other"], index=["General Medicine", "Cardiology", "Neurology", "Endocrinology", "Pediatrics", "Dermatology", "Orthopedics", "Other"].index(selected_app["department"]))
                    col1, col2 = st.columns(2)
                    with col1:
                        edit_date = st.date_input("Date", value=datetime.strptime(selected_app["appointment_date"], "%Y-%m-%d").date())
                    with col2:
                        time_opts = [f"{hour:02d}:{minute:02d}" for hour in range(8, 20) for minute in (0, 30)]
                        edit_time = st.selectbox("Time Slot", time_opts, index=time_opts.index(selected_app["appointment_time"]))
                    edit_reason = st.text_input("Reason", value=selected_app["reason"] or "")
                    edit_status = st.selectbox("Status", ["Scheduled", "Completed", "Cancelled"], index=["Scheduled", "Completed", "Cancelled"].index(selected_app["status"]))

                    if st.form_submit_button("Apply Changes"):
                        if not edit_doctor.strip():
                            show_error("Doctor name is required.")
                        else:
                            date_str = edit_date.strftime("%Y-%m-%d")
                            try:
                                db_manager.update_appointment(
                                    selected_app["id"],
                                    doctor_name=edit_doctor.strip(),
                                    department=edit_dept,
                                    appointment_date=date_str,
                                    appointment_time=edit_time,
                                    reason=edit_reason.strip(),
                                    status=edit_status,
                                )
                                show_success("Appointment updated successfully.")
                                st.rerun()
                            except Exception as exc:
                                show_error(f"Error updating appointment: {exc}")

            else:
                if st.button("Delete Appointment"):
                    try:
                        db_manager.delete_appointment(selected_app["id"])
                        show_success("Appointment deleted successfully.")
                        st.rerun()
                    except Exception as exc:
                        show_error(f"Error deleting appointment: {exc}")
        else:
            st.info("No appointments scheduled yet.")
