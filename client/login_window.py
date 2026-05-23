# =========================================
# LOGIN WINDOW — login_window.py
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


class LoginWindow(QWidget):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Realtime Chat — Login")

        self.setGeometry(300, 100, 500, 600)

        self.setStyleSheet(STYLE)

        self.setup_ui()

    def setup_ui(self):

        layout = QVBoxLayout()

        layout.setContentsMargins(50, 50, 50, 50)

        layout.setSpacing(20)

        # TITLE
        title = QLabel("Realtime Chat")

        title.setAlignment(Qt.AlignCenter)

        title.setFont(QFont("Segoe UI", 30, QFont.Bold))

        # SUBTITLE
        subtitle = QLabel("Welcome back 👋")

        subtitle.setAlignment(Qt.AlignCenter)

        subtitle.setFont(QFont("Segoe UI", 12))

        subtitle.setStyleSheet("color: #94a3b8;")

        # INPUTS
        self.username_input = QLineEdit()

        self.username_input.setPlaceholderText(
            "Username"
        )

        self.password_input = QLineEdit()

        self.password_input.setPlaceholderText(
            "Password"
        )

        self.password_input.setEchoMode(
            QLineEdit.Password
        )

        # BUTTONS
        login_button = QPushButton("Login")

        login_button.clicked.connect(self.login)

        register_button = QPushButton(
            "Create Account"
        )

        register_button.setStyleSheet("""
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

        register_button.clicked.connect(
            self.open_register
        )

        layout.addStretch()
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(10)
        layout.addWidget(self.username_input)
        layout.addWidget(self.password_input)
        layout.addWidget(login_button)
        layout.addWidget(register_button)
        layout.addStretch()

        self.setLayout(layout)

    def login(self):

        username = self.username_input.text().strip()

        password = self.password_input.text().strip()

        if not username or not password:

            QMessageBox.warning(
                self,
                "Error",
                "Please fill in all fields."
            )

            return

        try:

            connection = sqlite3.connect(DATABASE_PATH)

            cursor = connection.cursor()

            cursor.execute("""
                SELECT * FROM users
                WHERE username=? AND password=?
            """, (username, password))

            user = cursor.fetchone()

            connection.close()

            if user:

                from client.chat_dashboard import ChatDashboard

                self.chat = ChatDashboard(username)

                self.chat.show()

                self.close()

            else:

                QMessageBox.warning(
                    self,
                    "Error",
                    "Invalid username or password."
                )

        except Exception as e:

            QMessageBox.critical(
                self,
                "Database Error",
                str(e)
            )

    def open_register(self):

        from client.register_window import RegisterWindow

        self.register = RegisterWindow()

        self.register.show()

        self.close()