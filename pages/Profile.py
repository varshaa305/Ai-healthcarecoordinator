import streamlit as st

from utils.helper import page_header, show_error, show_success


def render_profile() -> None:
    page_header("Account Settings", "Manage your coordinator credentials, profile cards, and password security.")
    
    db_manager = st.session_state["db_manager"]
    auth_manager = st.session_state["auth_manager"]
    username = st.session_state["auth_user"]
    
    # Retrieve user role from users database table
    user_info = db_manager.get_user_by_username(username)
    role = user_info.get("role", "Clinician") if user_info else "Clinician"
    email = user_info.get("email", "") if user_info else ""

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("👤 Personal Coordinator Profile")
        
        # Display badge
        st.markdown(
            f"""
            <div style="background-color: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 1rem; margin-bottom: 1.5rem; display: flex; align-items: center; gap: 1rem;">
                <div style="font-size: 2.5rem; background: #eff6ff; border-radius: 50%; width: 70px; height: 70px; display: flex; align-items: center; justify-content: center; border: 1px solid #dbeafe;">🩺</div>
                <div>
                    <h3 style="margin: 0; color: var(--text-primary);">{username}</h3>
                    <span style="background-color: #0f766e; color: white; font-size: 0.75rem; padding: 0.15rem 0.5rem; border-radius: 99px; font-weight: bold; text-transform: uppercase;">
                        {role.capitalize()}
                    </span>
                    <p style="margin: 0.2rem 0 0 0; color: var(--text-secondary); font-size: 0.85rem;">{email}</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        profile = db_manager.get_user_profile(username) or {}
        with st.form("profile_edit_form"):
            full_name = st.text_input("Full Name", value=profile.get("full_name", ""))
            specialty = st.text_input("Specialty / Department", value=profile.get("specialty", ""))
            phone = st.text_input("Contact Number", value=profile.get("phone", ""))
            bio = st.text_area("Profile Biography", value=profile.get("bio", ""))
            
            submitted = st.form_submit_button("Update Profile Info")

        if submitted:
            try:
                db_manager.update_user_profile(
                    username=username, 
                    full_name=full_name.strip(), 
                    phone=phone.strip(), 
                    specialty=specialty.strip(), 
                    bio=bio.strip()
                )
                show_success("Profile bio info updated successfully.")
                st.rerun()
            except Exception as e:
                show_error(f"Error updating profile: {e}")

    with col2:
        st.subheader("🔒 Update Password")
        with st.form("password_change_form"):
            current_password = st.text_input("Current Password", type="password")
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm New Password", type="password")
            
            submitted_pw = st.form_submit_button("Change Password")

        if submitted_pw:
            if not current_password or not new_password or not confirm_password:
                show_error("All password fields are required.")
            elif new_password != confirm_password:
                show_error("New password and confirmation password do not match.")
            else:
                user = db_manager.get_user_by_username(username)
                if not user or not auth_manager.verify_password(current_password, user["password_hash"]):
                    show_error("The current password you entered is incorrect.")
                else:
                    try:
                        new_hash = auth_manager.hash_password(new_password)
                        db_manager.update_password(username, new_hash)
                        show_success("Your security credentials have been updated successfully.")
                    except Exception as e:
                        show_error(f"Error changing password: {e}")

        # Account Logout actions
        st.markdown("---")
        st.subheader("🚪 System Logout")
        st.write("Safely terminate your clinical coordination workspace session.")
        st.caption("Logging out will return you to the secure sign-in screen for the next session.")
        if st.button("Logout from Application", type="secondary", use_container_width=True):
            auth_manager.logout()
            st.rerun()
