import os
from typing import List

import streamlit as st


class AIHealthAssistant:
    def __init__(self) -> None:
        self.api_key = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""

    def get_response(self, prompt: str, history: List[dict], user_api_key: str = "") -> str:
        api_key = user_api_key or self.api_key
        if not api_key:
            return self._demo_response(prompt)
        try:
            import google.generativeai as genai

            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-1.5-flash")
            
            # Translate role names and format history for the Gemini API
            sdk_history = []
            # We exclude the last message in history which is the current prompt, to prevent duplicate input
            chat_history_to_send = history[:-1] if len(history) > 0 and history[-1]["content"] == prompt else history
            for item in chat_history_to_send:
                role = "user" if item["role"] == "user" else "model"
                sdk_history.append({
                    "role": role,
                    "parts": [item["content"]]
                })
                
            convo = model.start_chat(history=sdk_history)
            response = convo.send_message(prompt)
            return response.text
        except Exception as exc:
            return f"{self._demo_response(prompt)}\n\n*(Gemini API connection error: {exc}. Displaying fallback offline recommendation.)*"

    @staticmethod
    def _demo_response(prompt: str) -> str:
        prompt_lower = prompt.lower()
        if "symptom" in prompt_lower or "pain" in prompt_lower or "fever" in prompt_lower or "cough" in prompt_lower:
            return ("It sounds like you are inquiring about medical symptoms. For general guidance:\n"
                    "- Ensure you get plenty of rest and stay hydrated.\n"
                    "- Monitor your temperature and keep track of when symptoms started.\n"
                    "**Important Warning:** This is a mock response. Please consult a qualified health professional or specialist doctor for a proper diagnosis.")
        if "medicine" in prompt_lower or "drug" in prompt_lower or "dose" in prompt_lower:
            return ("When taking medications, please remember:\n"
                    "- Always follow the dosage instructions on your prescription label.\n"
                    "- Do not mix medications without consulting your doctor or pharmacist.\n"
                    "- Check for potential allergic reactions or side effects.\n"
                    "Consult your physician for personalized prescription instructions.")
        if "diet" in prompt_lower or "food" in prompt_lower or "weight" in prompt_lower:
            return ("For healthy nutrition:\n"
                    "- Eat a variety of fruits, vegetables, whole grains, and lean proteins.\n"
                    "- Limit processed sugars and sodium.\n"
                    "- Drink at least 8-10 glasses of water daily.")
        return ("I'm your AI care assistant. I can help with general wellness tips and coordinating your care tasks. "
                "For any clinical issues, please consult a certified doctor.")
