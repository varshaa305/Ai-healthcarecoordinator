# AI Healthcare Coordinator

A polished, production-ready healthcare coordination web app built with Python and Streamlit. It includes secure authentication, patient registration, appointment booking, AI-guided support, medicine reminders, emergency contacts, analytics, and profile management.

## Features
- Secure login and signup with hashed passwords
- Patient registration and search
- Appointment booking with duplicate-slot protection
- AI assistant with Gemini support and demo fallback
- Symptom checker with disclaimer
- Medicine reminders and tracking
- Emergency contact directory
- Analytics dashboard with Plotly
- PDF export for patient records
- Responsive medical-themed UI with sidebar navigation

## Project Structure
- app.py: Streamlit entry point
- database/db.py: SQLite database and CRUD logic
- pages/: feature modules
- utils/: shared auth, AI, and helper utilities
- assets/: styling and static assets

## Setup
1. Create and activate a virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   streamlit run app.py
   ```

## Configuration
- Set GEMINI_API_KEY in environment variables or Streamlit secrets for live AI responses.
- The app will create the SQLite database automatically on first launch.
- For Streamlit Community Cloud, add GEMINI_API_KEY under Secrets.

## Testing
```bash
pytest -q
```

## Deployment Notes
- This project is compatible with Streamlit Community Cloud.
- The database file is created automatically under the database folder on first run.
- The app includes sample healthcare records to showcase the dashboard and analytics experience.
"# Ai-healthcarecoordinator" 
"# Ai-healthcarecoordinator" 
