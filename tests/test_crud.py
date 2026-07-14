import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.db import DatabaseManager


def test_patient_appointment_reminder_and_contact_crud(tmp_path):
    db = DatabaseManager(str(tmp_path / "app.db"))
    db.init_db()

    patient_id = db.add_patient(
        name="Mina Shah",
        age=41,
        gender="Female",
        phone="9999999999",
        email="mina@example.com",
        blood_group="A+",
        address="Pune",
        medical_history="Allergies",
        emergency_contact="8888888888",
    )
    assert patient_id is not None

    patients = db.list_patients("Mina")
    assert len(patients) == 1

    db.update_patient(patient_id, age=42)
    updated = db.get_patient(patient_id)
    assert updated["age"] == 42

    appointment_id = db.add_appointment(
        doctor_name="Dr. Rao",
        patient_name="Mina Shah",
        department="Cardiology",
        appointment_date="2026-08-01",
        appointment_time="09:00",
        reason="Follow-up",
        status="Scheduled",
    )
    assert appointment_id is not None

    reminder_id = db.add_reminder(
        medicine_name="Aspirin",
        morning=True,
        afternoon=False,
        night=False,
        start_date="2026-08-01",
        end_date="2026-08-10",
        patient_name="Mina Shah",
    )
    assert reminder_id is not None

    contact_id = db.add_emergency_contact(
        name="Emergency Desk",
        phone="112",
        contact_type="Hospital",
        description="Main emergency desk",
    )
    assert contact_id is not None

    contacts = db.list_emergency_contacts()
    assert len(contacts) == 1

    db.delete_patient(patient_id)
    assert db.get_patient(patient_id) is None
