import os
import sys

import streamlit as st

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.db import DatabaseManager
from utils.auth import AuthManager


def test_signup_logs_user_in(tmp_path):
    for key in list(st.session_state.keys()):
        st.session_state.pop(key, None)

    db_path = tmp_path / "auth_test.db"
    db_manager = DatabaseManager(str(db_path))
    db_manager.init_db()
    auth_manager = AuthManager(db_manager)

    error = auth_manager.signup("newcoordinator", "new@example.com", "SecurePass123")

    assert error is None
    assert st.session_state.get("auth_user") == "newcoordinator"
