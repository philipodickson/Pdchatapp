# =========================================
# REGISTER WINDOW — register_window.py
# =========================================

# type: ignore

import sqlite3

from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox
)

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

DATABASE_PATH = "database/chat_app.db"

STYLE = """
    QWidget {
        background-color: #0f172a;
        color: white;
        font-family: Segoe UI;
    }
    QLineEdit {
        background-color: #112240;
        border: 2px solid #1e3a5f;
        border-radius: 15px;
        padding: 14px;
        color: white;
        font-size: 14px;
    }
    QLineEdit:focus {
        border: 2px solid #38bdf8;
    }
    QPushButton {
        background-color: #2563eb;
        border: none;
        border-radius: 15px;
        padding: 14px;
        color: white;
        font-size: 14px;
        font-weight: bold;
    }
    QPushButton:hover {
        background-color: #1d4ed8;
    }
"""


class RegisterWindow(QWidget):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Realtime Chat — Register")

        self.setGeometry(300, 100, 500, 600)

        self.setStyleSheet(STYLE)

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout()

        layout.setContentsMargins(50, 50, 50, 50)

        layout.setSpacing(20)

        # TITLE
        title = QLabel("Create Account")

        title.setAlignment(Qt.AlignCenter)

        title.setFont(QFont("Segoe UI", 26, QFont.Bold))

        # SUBTITLE
        subtitle = QLabel("Join the chat today 🚀")

        subtitle.setAlignment(Qt.AlignCenter)

        subtitle.setFont(QFont("Segoe UI", 12))

        subtitle.setStyleSheet("color: #94a3b8;")

        # INPUTS
        self.username_input = QLineEdit()

        self.username_input.setPlaceholderText(
            "Choose a username"
        )

        self.password_input = QLineEdit()

        self.password_input.setPlaceholderText(
            "Choose a password"
        )

        self.password_input.setEchoMode(
            QLineEdit.Password
        )

        self.confirm_input = QLineEdit()

        self.confirm_input.setPlaceholderText(
            "Confirm password"
        )

        self.confirm_input.setEchoMode(
            QLineEdit.Password
        )

        # BUTTONS
        register_button = QPushButton("Register")

        register_button.clicked.connect(
            self.register_user
        )

        back_button = QPushButton("Back To Login")

        back_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: 2px solid #2563eb;
                border-radius: 15px;
                padding: 14px;
                color: white;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1e3a5f;
            }
        """)

        back_button.clicked.connect(
            self.back_to_login
        )

        layout.addStretch()
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(10)
        layout.addWidget(self.username_input)
        layout.addWidget(self.password_input)
        layout.addWidget(self.confirm_input)
        layout.addWidget(register_button)
        layout.addWidget(back_button)
        layout.addStretch()

        self.setLayout(layout)

    def register_user(self):

        username = self.username_input.text().strip()

        password = self.password_input.text().strip()

        confirm = self.confirm_input.text().strip()

        if not username or not password or not confirm:

            QMessageBox.warning(
                self,
                "Error",
                "All fields are required."
            )

            return

        if password != confirm:

            QMessageBox.warning(
                self,
                "Error",
                "Passwords do not match."
            )

            return

        try:

            connection = sqlite3.connect(DATABASE_PATH)

            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO users (username, password)
                VALUES (?, ?)
            """, (username, password))

            connection.commit()

            connection.close()

            QMessageBox.information(
                self,
                "Success",
                "Account created! Please login."
            )

            self.back_to_login()

        except sqlite3.IntegrityError:

            QMessageBox.warning(
                self,
                "Error",
                "Username already exists."
            )

    def back_to_login(self):

        from client.login_window import LoginWindow

        self.login = LoginWindow()

        self.login.show()

        self.close()