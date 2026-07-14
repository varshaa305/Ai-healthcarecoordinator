import streamlit as st

from utils.ai import AIHealthAssistant
from utils.helper import page_header, show_info_banner, show_success, show_error


def render_ai_assistant() -> None:
    page_header("AI Health Assistant", "Consult our coordinate assistant for wellness tips, healthy habits, and diet planning.")
    
    # Render disclaimer
    st.markdown(
        """
        <div style="background-color: #fef2f2; border: 1px solid #fee2e2; border-left: 5px solid #ef4444; border-radius: 8px; padding: 1rem; margin-bottom: 1.5rem;">
            <h5 style="color: #991b1b; margin: 0 0 0.25rem 0;">⚠️ Clinical Disclaimer</h5>
            <p style="color: #7f1d1d; margin: 0; font-size: 0.85rem;">
                This AI coordinator is designed to assist with scheduling, reminders, and general healthy living tips. 
                It does <b>NOT</b> provide medical diagnoses, treatment plans, or clinical assessments. 
                In case of emergency, contact local emergency services immediately.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    assistant = st.session_state["assistant"]

    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    # API key manager in sidebar or expander
    with st.expander("🔑 Gemini API Settings", expanded=False):
        st.markdown(
            "By default, the assistant runs in offline demo mode. "
            "To connect to live Gemini intelligence, enter your API key below."
        )
        custom_key = st.text_input("Gemini API Key", type="password", 
                                   value=st.session_state.get("custom_api_key", ""))
        if custom_key:
            st.session_state["custom_api_key"] = custom_key
            show_success("API key registered for this session.")

    # Preset Quick Prompts
    st.write("**💡 Quick Wellness Questions:**")
    col1, col2, col3 = st.columns(3)
    
    presets = [
        "What are some healthy habits for hypertension?",
        "Provide a simple water intake guide.",
        "How can I set up a healthy sleep routine?"
    ]
    
    with col1:
        if st.button(presets[0], use_container_width=True):
            st.session_state["run_prompt"] = presets[0]
    with col2:
        if st.button(presets[1], use_container_width=True):
            st.session_state["run_prompt"] = presets[1]
    with col3:
        if st.button(presets[2], use_container_width=True):
            st.session_state["run_prompt"] = presets[2]

    st.markdown("---")

    # Render history
    for message in st.session_state["chat_history"]:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    # Handle presets first
    prompt_to_run = None
    if "run_prompt" in st.session_state and st.session_state["run_prompt"]:
        prompt_to_run = st.session_state["run_prompt"]
        st.session_state["run_prompt"] = None  # Reset

    # Text chat input
    user_input = st.chat_input("Ask a wellness or care coordination question...")
    
    if user_input:
        prompt_to_run = user_input

    # Execute if we have a prompt
    if prompt_to_run:
        st.session_state["chat_history"].append({"role": "user", "content": prompt_to_run})
        with st.chat_message("user"):
            st.write(prompt_to_run)

        with st.chat_message("assistant"):
            with st.spinner("Analyzing and preparing response..."):
                active_key = st.session_state.get("custom_api_key", "")
                response = assistant.get_response(
                    prompt_to_run, 
                    st.session_state["chat_history"], 
                    user_api_key=active_key
                )
                st.write(response)
        st.session_state["chat_history"].append({"role": "assistant", "content": response})
        st.rerun()
