import os
import sys
import threading

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.db import DatabaseManager


def test_database_initialization_and_crud(tmp_path):
    db_path = tmp_path / "test_healthcare.db"
    manager = DatabaseManager(str(db_path))
    manager.init_db()

    user_id = manager.create_user("doctor", "doctor@clinic.com", "SecurePass123")
    assert user_id is not None

    user = manager.get_user_by_username("doctor")
    assert user is not None
    assert user["email"] == "doctor@clinic.com"

    patient_id = manager.add_patient(
        name="Asha Rao",
        age=32,
        gender="Female",
        phone="9876543210",
        email="asha@example.com",
        blood_group="O+",
        address="Mumbai",
        medical_history="Asthma",
        emergency_contact="9999999999",
    )
    assert patient_id is not None

    appointment_id = manager.add_appointment(
        doctor_name="Dr. Mehta",
        patient_name="Asha Rao",
        department="Cardiology",
        appointment_date="2026-07-15",
        appointment_time="10:00",
        reason="Checkup",
        status="Scheduled",
    )
    assert appointment_id is not None

    reminder_id = manager.add_reminder(
        medicine_name="Metformin",
        morning=True,
        afternoon=False,
        night=False,
        start_date="2026-07-14",
        end_date="2026-07-20",
    )
    assert reminder_id is not None


def test_database_can_be_used_from_a_separate_thread(tmp_path):
    db_path = tmp_path / "thread_healthcare.db"
    manager = DatabaseManager(str(db_path))
    manager.init_db()

    result = {}

    def worker() -> None:
        try:
            result["stats"] = manager.get_stats()
        except Exception as exc:  # pragma: no cover - regression test target
            result["error"] = exc

    thread = threading.Thread(target=worker)
    thread.start()
    thread.join()

    assert "error" not in result
    assert result["stats"]["patient_count"] == 0
