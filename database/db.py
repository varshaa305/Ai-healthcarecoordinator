import os
import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional


class DatabaseManager:
    def __init__(self, db_path: Optional[str] = None) -> None:
        self.db_path = db_path or os.path.join(os.path.dirname(__file__), "database.db")
        self.connection = None

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self.db_path,
            timeout=30,
            isolation_level=None,
            check_same_thread=False,
        )
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def init_db(self) -> None:
        conn = self._connect()
        cursor = conn.cursor()
        cursor.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name TEXT,
                role TEXT DEFAULT 'patient',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                blood_group TEXT,
                address TEXT,
                medical_history TEXT,
                emergency_contact TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                doctor_name TEXT NOT NULL,
                patient_name TEXT NOT NULL,
                department TEXT NOT NULL,
                appointment_date TEXT NOT NULL,
                appointment_time TEXT NOT NULL,
                reason TEXT,
                status TEXT DEFAULT 'Scheduled',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_name TEXT,
                medicine_name TEXT NOT NULL,
                morning INTEGER DEFAULT 0,
                afternoon INTEGER DEFAULT 0,
                night INTEGER DEFAULT 0,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                full_name TEXT,
                specialty TEXT,
                phone TEXT,
                bio TEXT,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS medication_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reminder_id INTEGER NOT NULL,
                log_date TEXT NOT NULL,
                time_of_day TEXT NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY(reminder_id) REFERENCES reminders(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS emergency_contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                contact_type TEXT NOT NULL,
                description TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        conn.commit()

        # Database Migrations: ensure patient_name column exists in reminders
        try:
            conn.execute("SELECT patient_name FROM reminders LIMIT 1")
        except sqlite3.OperationalError:
            try:
                conn.execute("ALTER TABLE reminders ADD COLUMN patient_name TEXT")
                conn.commit()
            except Exception:
                pass
        conn.close()

    def create_user(self, username: str, email: str, password_hash: str) -> int:
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash),
        )
        conn.commit()
        last_id = int(cursor.lastrowid)
        conn.close()
        return last_id

    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        conn = self._connect()
        row = conn.execute(
            "SELECT id, username, email, password_hash, full_name, role FROM users WHERE username = ?",
            (username,),
        ).fetchone()
        result = dict(row) if row else None
        conn.close()
        return result

    def update_user_profile(self, username: str, full_name: str, phone: str, specialty: str, bio: str) -> None:
        conn = self._connect()
        conn.execute(
            "INSERT INTO profiles (username, full_name, specialty, phone, bio) VALUES (?, ?, ?, ?, ?) ON CONFLICT(username) DO UPDATE SET full_name=excluded.full_name, specialty=excluded.specialty, phone=excluded.phone, bio=excluded.bio, updated_at=CURRENT_TIMESTAMP",
            (username, full_name, specialty, phone, bio),
        )
        conn.commit()
        conn.close()

    def get_user_profile(self, username: str) -> Optional[Dict[str, Any]]:
        conn = self._connect()
        row = conn.execute(
            "SELECT username, full_name, specialty, phone, bio FROM profiles WHERE username = ?",
            (username,),
        ).fetchone()
        result = dict(row) if row else None
        conn.close()
        return result

    def update_password(self, username: str, new_password_hash: str) -> None:
        conn = self._connect()
        conn.execute("UPDATE users SET password_hash = ? WHERE username = ?", (new_password_hash, username))
        conn.commit()
        conn.close()

    def add_patient(self, name: str, age: int, gender: str, phone: str, email: str, blood_group: str, address: str, medical_history: str, emergency_contact: str) -> int:
        conn = self._connect()
        patient_id = f"PAT-{datetime.now().strftime('%Y%m%d%H%M%S')}-{abs(hash(name)) % 10000:04d}"
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO patients (patient_id, name, age, gender, phone, email, blood_group, address, medical_history, emergency_contact) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (patient_id, name, age, gender, phone, email, blood_group, address, medical_history, emergency_contact),
        )
        conn.commit()
        last_id = int(cursor.lastrowid)
        conn.close()
        return last_id

    def list_patients(self, search: str = "") -> List[Dict[str, Any]]:
        conn = self._connect()
        if search:
            query = "SELECT * FROM patients WHERE name LIKE ? OR patient_id LIKE ? OR phone LIKE ?"
            rows = conn.execute(query, (f"%{search}%", f"%{search}%", f"%{search}%")).fetchall()
        else:
            rows = conn.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
        result = [dict(row) for row in rows]
        conn.close()
        return result

    def get_patient(self, patient_id: int) -> Optional[Dict[str, Any]]:
        conn = self._connect()
        row = conn.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
        result = dict(row) if row else None
        conn.close()
        return result

    def update_patient(self, patient_id: int, **kwargs: Any) -> None:
        conn = self._connect()
        fields = []
        values = []
        for key, value in kwargs.items():
            fields.append(f"{key} = ?")
            values.append(value)
        values.append(patient_id)
        conn.execute(f"UPDATE patients SET {', '.join(fields)} WHERE id = ?", values)
        conn.commit()
        conn.close()

    def delete_patient(self, patient_id: int) -> None:
        conn = self._connect()
        conn.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
        conn.commit()
        conn.close()

    def add_appointment(self, doctor_name: str, patient_name: str, department: str, appointment_date: str, appointment_time: str, reason: str, status: str) -> int:
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO appointments (doctor_name, patient_name, department, appointment_date, appointment_time, reason, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (doctor_name, patient_name, department, appointment_date, appointment_time, reason, status),
        )
        conn.commit()
        last_id = int(cursor.lastrowid)
        conn.close()
        return last_id

    def list_appointments(self) -> List[Dict[str, Any]]:
        conn = self._connect()
        rows = conn.execute("SELECT * FROM appointments ORDER BY appointment_date, appointment_time").fetchall()
        result = [dict(row) for row in rows]
        conn.close()
        return result

    def appointment_exists(self, doctor_name: str, appointment_date: str, appointment_time: str) -> bool:
        conn = self._connect()
        row = conn.execute(
            "SELECT 1 FROM appointments WHERE doctor_name = ? AND appointment_date = ? AND appointment_time = ?",
            (doctor_name, appointment_date, appointment_time),
        ).fetchone()
        result = row is not None
        conn.close()
        return result

    def delete_appointment(self, appointment_id: int) -> None:
        conn = self._connect()
        conn.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))
        conn.commit()
        conn.close()

    def update_appointment(self, appointment_id: int, **kwargs: Any) -> None:
        conn = self._connect()
        fields = []
        values = []
        for key, value in kwargs.items():
            fields.append(f"{key} = ?")
            values.append(value)
        values.append(appointment_id)
        conn.execute(f"UPDATE appointments SET {', '.join(fields)} WHERE id = ?", values)
        conn.commit()
        conn.close()

    def add_reminder(self, medicine_name: str, morning: bool, afternoon: bool, night: bool, start_date: str, end_date: str, patient_name: Optional[str] = None) -> int:
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO reminders (patient_name, medicine_name, morning, afternoon, night, start_date, end_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (patient_name, medicine_name, int(morning), int(afternoon), int(night), start_date, end_date),
        )
        conn.commit()
        last_id = int(cursor.lastrowid)
        conn.close()
        return last_id

    def delete_reminder(self, reminder_id: int) -> None:
        conn = self._connect()
        conn.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))
        conn.commit()
        conn.close()

    def update_reminder(self, reminder_id: int, **kwargs: Any) -> None:
        conn = self._connect()
        fields = []
        values = []
        for key, value in kwargs.items():
            fields.append(f"{key} = ?")
            values.append(value)
        values.append(reminder_id)
        conn.execute(f"UPDATE reminders SET {', '.join(fields)} WHERE id = ?", values)
        conn.commit()
        conn.close()

    def list_reminders(self) -> List[Dict[str, Any]]:
        conn = self._connect()
        rows = conn.execute("SELECT * FROM reminders ORDER BY start_date").fetchall()
        result = [dict(row) for row in rows]
        conn.close()
        return result

    def log_medication_intake(self, reminder_id: int, log_date: str, time_of_day: str, status: str) -> None:
        conn = self._connect()
        cursor = conn.cursor()
        row = conn.execute(
            "SELECT id FROM medication_logs WHERE reminder_id = ? AND log_date = ? AND time_of_day = ?",
            (reminder_id, log_date, time_of_day)
        ).fetchone()
        if row:
            conn.execute(
                "UPDATE medication_logs SET status = ? WHERE id = ?",
                (status, row["id"])
            )
        else:
            conn.execute(
                "INSERT INTO medication_logs (reminder_id, log_date, time_of_day, status) VALUES (?, ?, ?, ?)",
                (reminder_id, log_date, time_of_day, status)
            )
        conn.commit()
        conn.close()

    def get_medication_logs_for_day(self, log_date: str) -> List[Dict[str, Any]]:
        conn = self._connect()
        rows = conn.execute(
            "SELECT * FROM medication_logs WHERE log_date = ?",
            (log_date,)
        ).fetchall()
        result = [dict(row) for row in rows]
        conn.close()
        return result

    def add_emergency_contact(self, name: str, phone: str, contact_type: str, description: str = "") -> int:
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO emergency_contacts (name, phone, contact_type, description) VALUES (?, ?, ?, ?)",
            (name, phone, contact_type, description),
        )
        conn.commit()
        last_id = int(cursor.lastrowid)
        conn.close()
        return last_id

    def list_emergency_contacts(self, search: str = "") -> List[Dict[str, Any]]:
        conn = self._connect()
        if search:
            rows = conn.execute(
                "SELECT * FROM emergency_contacts WHERE name LIKE ? OR phone LIKE ? OR contact_type LIKE ? ORDER BY id DESC",
                (f"%{search}%", f"%{search}%", f"%{search}%"),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM emergency_contacts ORDER BY id DESC").fetchall()
        result = [dict(row) for row in rows]
        conn.close()
        return result

    def get_emergency_contact(self, contact_id: int) -> Optional[Dict[str, Any]]:
        conn = self._connect()
        row = conn.execute("SELECT * FROM emergency_contacts WHERE id = ?", (contact_id,)).fetchone()
        result = dict(row) if row else None
        conn.close()
        return result

    def update_emergency_contact(self, contact_id: int, **kwargs: Any) -> None:
        conn = self._connect()
        fields = []
        values = []
        for key, value in kwargs.items():
            fields.append(f"{key} = ?")
            values.append(value)
        values.append(contact_id)
        conn.execute(f"UPDATE emergency_contacts SET {', '.join(fields)} WHERE id = ?", values)
        conn.commit()
        conn.close()

    def delete_emergency_contact(self, contact_id: int) -> None:
        conn = self._connect()
        conn.execute("DELETE FROM emergency_contacts WHERE id = ?", (contact_id,))
        conn.commit()
        conn.close()

    def get_stats(self) -> Dict[str, Any]:
        conn = self._connect()
        patient_count = conn.execute("SELECT COUNT(*) AS count FROM patients").fetchone()["count"]
        appointment_count = conn.execute("SELECT COUNT(*) AS count FROM appointments").fetchone()["count"]
        reminder_count = conn.execute("SELECT COUNT(*) AS count FROM reminders").fetchone()["count"]
        result = {
            "patient_count": patient_count,
            "appointment_count": appointment_count,
            "reminder_count": reminder_count,
        }
        conn.close()
        return result
