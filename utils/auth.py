import os
import sqlite3
from typing import Optional

import bcrypt
import streamlit as st

from database.db import DatabaseManager


class AuthManager:
    def __init__(self, db_manager: DatabaseManager) -> None:
        self.db_manager = db_manager

    @staticmethod
    def hash_password(password: str) -> str:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))

    def signup(self, *args) -> Optional[str]:
        if len(args) == 3:
            username, email, password = args
            full_name = username
            confirm_password = password
        elif len(args) == 5:
            full_name, username, email, password, confirm_password = args
        else:
            raise TypeError("signup() expects either (username, email, password) or (full_name, username, email, password, confirm_password)")

        if not full_name or not username or not email or not password or not confirm_password:
            return "All fields are required."
        if password != confirm_password:
            return "Passwords do not match."
        if self.db_manager.get_user_by_username(username):
            return "Username already exists."

        try:
            self.db_manager.create_user(username, email, self.hash_password(password))
            self.db_manager.update_user_profile(username, full_name, "", "", "")
        except sqlite3.IntegrityError:
            return "An account with this email already exists."

        st.session_state["auth_user"] = username
        return None

    def login(self, username: str, password: str) -> Optional[str]:
        user = self.db_manager.get_user_by_username(username)
        if not user:
            return "Invalid username or password."
        if not self.verify_password(password, user["password_hash"]):
            return "Invalid username or password."
        st.session_state["auth_user"] = user["username"]
        return None

    def logout(self) -> None:
        st.session_state.pop("auth_user", None)
