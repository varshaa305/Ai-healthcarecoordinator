from datetime import datetime
import pandas as pd
import streamlit as st

from utils.helper import page_header, show_error, show_success


def render_medicine_reminder() -> None:
    page_header("Medicine Reminder", "Configure patient medicine schedules and log daily medication intake.")
    db_manager = st.session_state["db_manager"]

    tab1, tab2 = st.tabs(["💊 Daily Intake Tracker", "⚙️ Configure Reminder Schedules"])

    # Fetch registered patients
    patients = db_manager.list_patients()
    patient_names = [p["name"] for p in patients]

    with tab1:
        if not patient_names:
            st.markdown(
                """
                <div style="background:#fef2f2; border:1px solid #fecaca; border-radius:12px; padding:1rem; margin-bottom:1rem;">
                    <strong>Track medication adherence once a patient is registered.</strong><br>
                    Add a patient profile first, then create a reminder schedule and log each dose from this page.
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            col1, col2 = st.columns(2)
            with col1:
                selected_patient = st.selectbox("Select Patient to Track", patient_names, key="track_patient_sel")
            with col2:
                track_date = st.date_input("Track Date", value=datetime.today().date())
                
            today_str = track_date.strftime("%Y-%m-%d")
            
            # Fetch all reminders for this patient
            all_reminders = db_manager.list_reminders()
            patient_reminders = [
                r for r in all_reminders 
                if (r.get("patient_name") == selected_patient) and (r["start_date"] <= today_str <= r["end_date"])
            ]
            
            # Fetch today's logs
            day_logs = db_manager.get_medication_logs_for_day(today_str)
            
            st.subheader(f"Medications for {selected_patient} on {today_str}")
            
            if not patient_reminders:
                st.markdown(
                    """
                    <div style="background:#f0fdfa; border:1px solid #ccfbf1; border-radius:12px; padding:1rem; margin-bottom:1rem;">
                        <strong>No active reminders are available for this patient on the selected day.</strong><br>
                        Create a new reminder schedule from the configuration tab to begin tracking doses.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                total_slots = 0
                taken_slots = 0
                
                # Render list of medicines with checkboxes
                for r in patient_reminders:
                    st.markdown(f"### 🧪 {r['medicine_name']}")
                    st.write(f"Duration: {r['start_date']} to {r['end_date']}")
                    
                    slots_cols = st.columns(3)
                    slots_to_check = []
                    if r["morning"]: slots_to_check.append(("morning", "Morning 🌅"))
                    if r["afternoon"]: slots_to_check.append(("afternoon", "Afternoon ☀️"))
                    if r["night"]: slots_to_check.append(("night", "Night 🌙"))
                    
                    for idx, (slot_key, label) in enumerate(slots_to_check):
                        total_slots += 1
                        
                        # Find existing log status
                        log = next((l for l in day_logs if l["reminder_id"] == r["id"] and l["time_of_day"] == slot_key), None)
                        is_taken = log is not None and log["status"] == "taken"
                        
                        if is_taken:
                            taken_slots += 1
                            
                        # Render checkbox
                        with slots_cols[idx]:
                            checked = st.checkbox(
                                label, 
                                value=is_taken, 
                                key=f"chk_log_{r['id']}_{slot_key}_{today_str}"
                            )
                            if checked != is_taken:
                                status_val = "taken" if checked else "missed"
                                try:
                                    db_manager.log_medication_intake(r["id"], today_str, slot_key, status_val)
                                    st.rerun()
                                except Exception as e:
                                    show_error(f"Error logging medication: {e}")
                    st.divider()
                
                # Display Progress
                if total_slots > 0:
                    prog_percentage = taken_slots / total_slots
                    st.subheader("Daily Intake Progress")
                    st.progress(prog_percentage)
                    st.write(f"Logged **{taken_slots} of {total_slots}** doses as taken.")
                    
                    if taken_slots == total_slots:
                        show_success("Excellent! All medications taken for today.")

    with tab2:
        st.subheader("Configure New Medicine Schedule")
        if not patient_names:
            st.warning("Please register a patient first before creating a medication schedule.")
        else:
            with st.form("create_reminder_form"):
                reminder_patient = st.selectbox("Patient Name *", patient_names)
                medicine_name = st.text_input("Medicine Name *")
                
                st.write("**Intake Schedule (Times of Day):**")
                col_m, col_a, col_n = st.columns(3)
                with col_m:
                    morning = st.checkbox("Morning (🌅)")
                with col_a:
                    afternoon = st.checkbox("Afternoon (☀️)")
                with col_n:
                    night = st.checkbox("Night (🌙)")
                    
                col_s, col_e = st.columns(2)
                with col_s:
                    start_date = st.date_input("Start Date", value=datetime.today().date())
                with col_e:
                    end_date = st.date_input("End Date", value=datetime.today().date())
                    
                submitted = st.form_submit_button("Save Medication Reminder")

            if submitted:
                if not medicine_name.strip():
                    show_error("Medicine name is required.")
                elif not (morning or afternoon or night):
                    show_error("At least one dosage time of day (Morning/Afternoon/Night) must be selected.")
                elif start_date > end_date:
                    show_error("Start date must be before or equal to end date.")
                else:
                    try:
                        db_manager.add_reminder(
                            medicine_name=medicine_name.strip(),
                            morning=morning,
                            afternoon=afternoon,
                            night=night,
                            start_date=start_date.strftime("%Y-%m-%d"),
                            end_date=end_date.strftime("%Y-%m-%d"),
                            patient_name=reminder_patient
                        )
                        show_success(f"Medication reminder for '{medicine_name}' saved successfully!")
                        st.rerun()
                    except Exception as e:
                        show_error(f"Error saving reminder: {e}")

            st.markdown("---")
            st.subheader("Medication Schedule Directory")
            reminders = db_manager.list_reminders()
            
            if reminders:
                df_rem = pd.DataFrame(reminders)
                df_rem_display = df_rem[["id", "patient_name", "medicine_name", "morning", "afternoon", "night", "start_date", "end_date"]]
                # Convert 0/1 indicators to checkbox marks
                df_rem_display["morning"] = df_rem_display["morning"].map({1: "✅", 0: "❌"})
                df_rem_display["afternoon"] = df_rem_display["afternoon"].map({1: "✅", 0: "❌"})
                df_rem_display["night"] = df_rem_display["night"].map({1: "✅", 0: "❌"})
                
                st.dataframe(df_rem_display, use_container_width=True, hide_index=True)
                
                st.write("**Remove Medication Schedule:**")
                rem_options = {
                    f"{r['patient_name']} - {r['medicine_name']} ({r['start_date']} to {r['end_date']})": r 
                    for r in reminders
                }
                selected_rem_label = st.selectbox("Select Schedule to Delete", list(rem_options.keys()))
                selected_rem = rem_options[selected_rem_label]
                
                if st.button("Delete Medication Schedule", type="secondary"):
                    try:
                        db_manager.delete_reminder(selected_rem["id"])
                        show_success("Medication schedule deleted successfully.")
                        st.rerun()
                    except Exception as e:
                        show_error(f"Error deleting medication schedule: {e}")
            else:
                st.markdown(
                    """
                    <div style="background:#eff6ff; border:1px solid #bfdbfe; border-radius:12px; padding:1rem; margin-bottom:1rem;">
                        <strong>No medication schedules have been configured yet.</strong><br>
                        Use the form above to add a reminder for morning, afternoon, or night dosing.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
