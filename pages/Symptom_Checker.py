import json
import streamlit as st

from utils.helper import page_header, show_error, show_success


def get_symptom_analysis(symptoms: str, api_key: str) -> dict:
    """Analyze symptoms using Gemini or fallback to a keyword parser."""
    if not api_key:
        return run_heuristic_symptom_checker(symptoms)
        
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        prompt = (
            f"You are a clinical coordinator helper tool. Analyze the following patient symptoms: '{symptoms}'.\n"
            "List the top 3 possible conditions with confidence scores (decimal float between 0.0 and 1.0), "
            "and suggest the medical specialty the patient should consult.\n\n"
            "Respond ONLY with a valid JSON string (no markdown, no ```json, no extra text) matching this schema:\n"
            "{\n"
            '  "conditions": [\n'
            '    {"name": "Condition Name", "confidence": 0.85},\n'
            '    {"name": "Condition 2", "confidence": 0.60},\n'
            '    {"name": "Condition 3", "confidence": 0.45}\n'
            '  ],\n'
            '  "specialty": "Specialty Name",\n'
            '  "warning": "Additional custom health alert warnings"\n'
            "}"
        )
        
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        # Clean up any potential markdown wraps
        if text.startswith("```"):
            lines = text.split("\n")
            # Remove first and last lines if they are code fences
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines[-1].startswith("```"):
                lines = lines[:-1]
            text = "\n".join(lines).strip()
            
        data = json.loads(text)
        return data
    except Exception as e:
        # Fall back to heuristic on failure
        return run_heuristic_symptom_checker(symptoms, note=f"Gemini API error: {e}. Showing local fallback.")


def run_heuristic_symptom_checker(symptoms: str, note: str = "") -> dict:
    """Offline symptom checker based on keywords."""
    symptoms_lower = symptoms.lower()
    
    # Defaults
    conditions = [
        {"name": "General Fatigue / Stress", "confidence": 0.70},
        {"name": "Mild Viral Syndrome", "confidence": 0.55},
        {"name": "Dehydration", "confidence": 0.45}
    ]
    specialty = "General Medicine / Primary Care"
    warning = "Monitor symptoms, drink plenty of fluids, and check in with your doctor if symptoms persist."
    
    # Rule matching
    if any(k in symptoms_lower for k in ["cough", "fever", "throat", "congestion", "cold", "flu"]):
        conditions = [
            {"name": "Influenza (Flu) / Viral infection", "confidence": 0.75},
            {"name": "Common Cold / Acute Pharyngitis", "confidence": 0.65},
            {"name": "Seasonal Allergy / Rhinitis", "confidence": 0.50}
        ]
        specialty = "Primary Care / Family Medicine"
        warning = "Rest, stay hydrated, and take fever reducers if needed. Seek medical attention if fever exceeds 102°F."
        
    elif any(k in symptoms_lower for k in ["chest", "heart", "breath", "angina", "tightness"]):
        conditions = [
            {"name": "Cardiovascular Stress / Angina", "confidence": 0.65},
            {"name": "Acid Reflux / GERD", "confidence": 0.55},
            {"name": "Anxiety / Panic Attack", "confidence": 0.45}
        ]
        specialty = "Cardiology / Emergency Services"
        warning = "IMPORTANT: Chest pain can be a sign of a cardiac emergency. If pain is severe, radiates to the arm, or is accompanied by sweating, seek emergency services immediately."
        
    elif any(k in symptoms_lower for k in ["headache", "migraine", "dizzy", "head pain", "temple"]):
        conditions = [
            {"name": "Tension Headache", "confidence": 0.80},
            {"name": "Migraine Episode", "confidence": 0.70},
            {"name": "Sinus Pressure / Headache", "confidence": 0.50}
        ]
        specialty = "Neurology / Primary Care"
        warning = "Avoid bright lights, rest in a quiet room, and drink fluids. Seek immediate help if accompanied by sudden slurred speech or numbness."
        
    elif any(k in symptoms_lower for k in ["rash", "skin", "itch", "eczema", "hives"]):
        conditions = [
            {"name": "Contact Dermatitis / Allergy", "confidence": 0.75},
            {"name": "Atopic Dermatitis (Eczema)", "confidence": 0.60},
            {"name": "Urticaria (Hives)", "confidence": 0.45}
        ]
        specialty = "Dermatology"
        warning = "Avoid scratching. Apply cool compresses or over-the-counter hydrocortisone if suitable. Consult a dermatologist if rash spreads rapidly."
        
    elif any(k in symptoms_lower for k in ["stomach", "nausea", "vomit", "diarrhea", "abdomen", "cramp"]):
        conditions = [
            {"name": "Gastroenteritis (Stomach Flu)", "confidence": 0.75},
            {"name": "Dyspepsia / Indigestion", "confidence": 0.65},
            {"name": "Irritable Bowel Syndrome flare-up", "confidence": 0.50}
        ]
        specialty = "Gastroenterology"
        warning = "Eat bland foods, avoid dairy, and replace electrolytes. Consult a clinician immediately if you experience severe localized lower right abdominal pain."
        
    if note:
        warning = f"{warning} ({note})"
        
    return {
        "conditions": conditions,
        "specialty": specialty,
        "warning": warning
    }


def render_symptom_checker() -> None:
    page_header("AI Symptom Checker", "Analyze your symptoms to identify potential conditions and guide doctor specialty visits.")
    
    st.markdown(
        """
        <div style="background-color: #fffbeb; border: 1px solid #fef3c7; border-left: 5px solid #d97706; border-radius: 8px; padding: 1rem; margin-bottom: 1.5rem;">
            <h5 style="color: #92400e; margin: 0 0 0.25rem 0;">⚠️ Non-Diagnostic Tool Notice</h5>
            <p style="color: #78350f; margin: 0; font-size: 0.85rem;">
                This system runs on heuristic mappings and AI language analysis. It is <b>NOT</b> a substitute for professional clinical advice, diagnosis, or treatment. 
                Always consult a certified medical practitioner for diagnostic services.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    symptoms = st.text_area("Describe your symptoms in detail (e.g. 'I have had a mild headache and fever for two days, along with a dry cough')", height=120)
    
    if st.button("Analyze Symptoms", type="primary"):
        if not symptoms.strip():
            show_error("Please enter symptom description details first.")
            return
            
        with st.spinner("Analyzing symptom patterns..."):
            api_key = st.session_state.get("custom_api_key", "")
            result = get_symptom_analysis(symptoms.strip(), api_key)
            
        st.markdown("---")
        st.subheader("📊 Analysis Results")
        
        # Display Recommended Specialty
        st.markdown(
            f"""
            <div style="background-color: #eff6ff; border: 1px solid #dbeafe; border-radius: 12px; padding: 1rem; margin-bottom: 1.5rem;">
                <span style="font-size: 0.9rem; color: #1e40af; font-weight: 600; text-transform: uppercase;">Recommended Consultation Specialty</span>
                <h3 style="color: #1e3a8a; margin: 0.2rem 0 0 0; font-weight: 700;">{result.get('specialty', 'General Practitioner')}</h3>
            </div>
            """,
            unsafe_allow_html=True,
        )
        
        # Display Possible Conditions with progress bars
        st.write("**Potential Conditions Identified:**")
        for cond in result.get("conditions", []):
            conf = cond.get("confidence", 0.5)
            # Clip confidence to 0.0 - 1.0
            conf = max(0.0, min(1.0, conf))
            
            st.markdown(f"**{cond.get('name')}** ({conf * 100:.0f}% confidence)")
            st.progress(conf)
            
        # Display warning box
        warning_msg = result.get("warning", "")
        if warning_msg:
            st.markdown(
                f"""
                <div style="background-color: #fafaf9; border: 1px solid #e7e5e4; border-radius: 8px; padding: 1rem; margin-top: 1.5rem;">
                    <span style="font-size: 0.8rem; color: #57534e; font-weight: 700; text-transform: uppercase;">⚠️ Clinical Safety Recommendation</span>
                    <p style="margin: 0.25rem 0 0 0; color: #44403c; font-size: 0.88rem;">{warning_msg}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
