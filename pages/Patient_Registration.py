import streamlit as st

from utils.helper import page_header, show_error, show_success


def render_patient_registration() -> None:
    page_header("Patient Registration", "Enroll new patients and manage your medical directory files.")
    db_manager = st.session_state["db_manager"]

    tab1, tab2 = st.tabs(["👥 Patient Directory & Management", "📝 Enroll New Patient"])

    with tab1:
        st.subheader("Search Directory")
        search_query = st.text_input("Search by Name, Patient ID, or Phone", key="search_reg")
        patients = db_manager.list_patients(search_query)

        if patients:
            patient_options = {f"{p['name']} ({p['patient_id']})": p for p in patients}
            selected_name = st.selectbox("Select Patient to Manage", list(patient_options.keys()))
            selected_patient = patient_options[selected_name]

            st.markdown("---")
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**Patient ID:** `{selected_patient['patient_id']}`")
                st.markdown(f"**Name:** {selected_patient['name']}")
                st.markdown(f"**Age:** {selected_patient['age']} years")
                st.markdown(f"**Gender:** {selected_patient['gender']}")
                st.markdown(f"**Phone:** {selected_patient['phone']}")
            with col2:
                st.markdown(f"**Email:** {selected_patient['email'] or 'N/A'}")
                st.markdown(f"**Blood Group:** `{selected_patient['blood_group'] or 'N/A'}`")
                st.markdown(f"**Emergency Contact:** {selected_patient['emergency_contact'] or 'N/A'}")
                st.markdown(f"**Address:** {selected_patient['address'] or 'N/A'}")
                st.markdown(f"**Medical History:** {selected_patient['medical_history'] or 'N/A'}")

            st.markdown("---")
            action = st.radio("Choose Action", ["View Profile Only", "Edit Profile", "Delete Patient Record"], horizontal=True)

            if action == "Edit Profile":
                with st.form("edit_patient_form"):
                    edit_name = st.text_input("Name", value=selected_patient["name"])
                    edit_age = st.number_input("Age", min_value=0, max_value=120, value=int(selected_patient["age"]))
                    edit_gender = st.selectbox("Gender", ["Male", "Female", "Other"], index=["Male", "Female", "Other"].index(selected_patient["gender"]))
                    edit_phone = st.text_input("Phone", value=selected_patient["phone"])
                    edit_email = st.text_input("Email", value=selected_patient["email"] or "")
                    edit_blood_group = st.text_input("Blood Group", value=selected_patient["blood_group"] or "")
                    edit_address = st.text_area("Address", value=selected_patient["address"] or "")
                    edit_med_history = st.text_area("Medical History", value=selected_patient["medical_history"] or "")
                    edit_emerg_contact = st.text_input("Emergency Contact", value=selected_patient["emergency_contact"] or "")

                    if st.form_submit_button("Save Changes"):
                        if not edit_name.strip() or not edit_phone.strip():
                            show_error("Name and phone are required.")
                        else:
                            try:
                                db_manager.update_patient(
                                    selected_patient["id"],
                                    name=edit_name.strip(),
                                    age=edit_age,
                                    gender=edit_gender,
                                    phone=edit_phone.strip(),
                                    email=edit_email.strip(),
                                    blood_group=edit_blood_group.strip().upper(),
                                    address=edit_address.strip(),
                                    medical_history=edit_med_history.strip(),
                                    emergency_contact=edit_emerg_contact.strip(),
                                )
                                show_success("Patient updated successfully.")
                                st.rerun()
                            except Exception as exc:
                                show_error(f"Error updating patient: {exc}")

            elif action == "Delete Patient Record":
                st.warning(f"Delete the record for {selected_patient['name']}?")
                confirm_delete = st.checkbox("I confirm deletion")
                if st.button("Delete Record"):
                    if confirm_delete:
                        try:
                            db_manager.delete_patient(selected_patient["id"])
                            show_success("Patient deleted successfully.")
                            st.rerun()
                        except Exception as exc:
                            show_error(f"Error deleting patient: {exc}")
                    else:
                        show_error("Please confirm deletion.")
        else:
            st.info("No patients found. Use the enrollment form to add one.")

    with tab2:
        with st.form("enroll_patient_form"):
            new_name = st.text_input("Full Name *")
            col1, col2 = st.columns(2)
            with col1:
                new_age = st.number_input("Age *", min_value=0, max_value=120, step=1, value=30)
                new_gender = st.selectbox("Gender *", ["Male", "Female", "Other"])
                new_phone = st.text_input("Phone Number *")
            with col2:
                new_email = st.text_input("Email Address")
                new_blood_group = st.text_input("Blood Group")
                new_emerg_contact = st.text_input("Emergency Contact")
            new_address = st.text_area("Address")
            new_med_history = st.text_area("Medical History")

            if st.form_submit_button("Enroll Patient"):
                if not new_name.strip() or not new_phone.strip():
                    show_error("Name and phone are required.")
                else:
                    try:
                        db_manager.add_patient(
                            name=new_name.strip(),
                            age=int(new_age),
                            gender=new_gender,
                            phone=new_phone.strip(),
                            email=new_email.strip(),
                            blood_group=new_blood_group.strip().upper(),
                            address=new_address.strip(),
                            medical_history=new_med_history.strip(),
                            emergency_contact=new_emerg_contact.strip(),
                        )
                        show_success("Patient enrolled successfully.")
                        st.rerun()
                    except Exception as exc:
                        show_error(f"Error enrolling patient: {exc}")
