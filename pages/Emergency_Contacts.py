import pandas as pd
import streamlit as st

from utils.helper import page_header, show_error, show_success


def render_emergency_contacts() -> None:
    page_header("Emergency Contacts", "Instant access to emergency response numbers and medical crisis hotlines.")
    db_manager = st.session_state["db_manager"]

    st.subheader("🚨 Priority Emergency Dispatch Services")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """
            <div style="background-color: #fef2f2; border: 1px solid #fee2e2; border-top: 6px solid #dc2626; border-radius: 12px; padding: 1.2rem; text-align: center; margin-bottom: 1rem;">
                <span style="font-size: 2rem;">🚑</span>
                <h4 style="color: #991b1b; margin: 0.5rem 0 0.2rem 0;">Ambulance / Medevac</h4>
                <p style="color: #7f1d1d; font-size: 1.5rem; font-weight: 700; margin-bottom: 1rem;">108</p>
                <a href="tel:108" style="display: block; text-decoration: none; padding: 0.5rem; background: #dc2626; color: white; border-radius: 8px; font-weight: bold; text-align: center; font-size: 0.9rem;">📞 Dial Emergency</a>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div style="background-color: #eff6ff; border: 1px solid #dbeafe; border-top: 6px solid #2563eb; border-radius: 12px; padding: 1.2rem; text-align: center; margin-bottom: 1rem;">
                <span style="font-size: 2rem;">🚓</span>
                <h4 style="color: #1e40af; margin: 0.5rem 0 0.2rem 0;">Police Services</h4>
                <p style="color: #1e3a8a; font-size: 1.5rem; font-weight: 700; margin-bottom: 1rem;">100</p>
                <a href="tel:100" style="display: block; text-decoration: none; padding: 0.5rem; background: #2563eb; color: white; border-radius: 8px; font-weight: bold; text-align: center; font-size: 0.9rem;">📞 Dial Dispatch</a>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            """
            <div style="background-color: #f0fdf4; border: 1px solid #dcfce7; border-top: 6px solid #16a34a; border-radius: 12px; padding: 1.2rem; text-align: center; margin-bottom: 1rem;">
                <span style="font-size: 2rem;">🏥</span>
                <h4 style="color: #166534; margin: 0.5rem 0 0.2rem 0;">Apex General Hospital</h4>
                <p style="color: #14532d; font-size: 1.3rem; font-weight: 700; margin-bottom: 1rem;">+91 112-999-888</p>
                <a href="tel:+91112999888" style="display: block; text-decoration: none; padding: 0.5rem; background: #16a34a; color: white; border-radius: 8px; font-weight: bold; text-align: center; font-size: 0.9rem;">📞 Call ER Desk</a>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.subheader("📋 Saved Care Contacts")

    with st.form("add_contact_form"):
        c_name = st.text_input("Contact Name *")
        c_phone = st.text_input("Phone Number *")
        c_type = st.selectbox("Category", ["Doctor", "Ambulance", "Blood Bank", "Family Contact", "Specialist", "Other"])
        c_description = st.text_area("Notes")
        submitted = st.form_submit_button("Save Contact")

    if submitted:
        if not c_name.strip() or not c_phone.strip():
            show_error("Name and phone number are required.")
        else:
            try:
                db_manager.add_emergency_contact(c_name.strip(), c_phone.strip(), c_type, c_description.strip())
                show_success("Contact saved to the database.")
                st.rerun()
            except Exception as exc:
                show_error(f"Error saving contact: {exc}")

    contacts = db_manager.list_emergency_contacts()
    if contacts:
        df = pd.DataFrame(contacts)
        st.dataframe(df[["id", "name", "phone", "contact_type", "description"]], use_container_width=True, hide_index=True)

        selected = st.selectbox("Select contact to edit", [f"{c['name']} ({c['phone']})" for c in contacts])
        contact = next(c for c in contacts if f"{c['name']} ({c['phone']})" == selected)
        with st.form("edit_contact_form"):
            edit_name = st.text_input("Name", value=contact["name"])
            edit_phone = st.text_input("Phone", value=contact["phone"])
            edit_type = st.selectbox("Category", ["Doctor", "Ambulance", "Blood Bank", "Family Contact", "Specialist", "Other"], index=["Doctor", "Ambulance", "Blood Bank", "Family Contact", "Specialist", "Other"].index(contact["contact_type"]))
            edit_description = st.text_area("Notes", value=contact["description"] or "")
            if st.form_submit_button("Update Contact"):
                try:
                    db_manager.update_emergency_contact(contact["id"], name=edit_name.strip(), phone=edit_phone.strip(), contact_type=edit_type, description=edit_description.strip())
                    show_success("Contact updated.")
                    st.rerun()
                except Exception as exc:
                    show_error(f"Error updating contact: {exc}")

        if st.button("Delete Selected Contact"):
            try:
                db_manager.delete_emergency_contact(contact["id"])
                show_success("Contact deleted.")
                st.rerun()
            except Exception as exc:
                show_error(f"Error deleting contact: {exc}")
    else:
        st.info("No saved contacts yet. Add one above.")
