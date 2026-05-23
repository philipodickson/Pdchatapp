# =========================================
# PROFILE WINDOW — profile_window.py
# =========================================

# type: ignore

import sqlite3
import os
import shutil

from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QFileDialog,
    QMessageBox,
    QFrame
)

from PyQt5.QtCore import Qt, QSize, pyqtSignal
from PyQt5.QtGui import (
    QFont,
    QPixmap,
    QPainter,
    QBrush,
    QColor,
    QPainterPath
)

DATABASE_PATH = "database/chat_app.db"
AVATARS_PATH = "database/avatars"


# =========================================
# ROUND AVATAR WIDGET
# =========================================

class RoundAvatar(QLabel):

    def __init__(self, size=100):

        super().__init__()

        self.size = size

        self.pixmap_data = None

        self.letter = "?"

        self.setFixedSize(QSize(size, size))

    def set_letter(self, letter):

        self.letter = letter.upper()

        self.pixmap_data = None

        self.update()

    def set_image(self, path):

        if os.path.exists(path):

            self.pixmap_data = QPixmap(path).scaled(
                self.size,
                self.size,
                Qt.KeepAspectRatioByExpanding,
                Qt.SmoothTransformation
            )

            self.update()

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(QPainter.Antialiasing)

        path = QPainterPath()

        path.addEllipse(0, 0, self.size, self.size)

        painter.setClipPath(path)

        if self.pixmap_data:

            painter.drawPixmap(0, 0, self.pixmap_data)

        else:

            painter.setBrush(QBrush(QColor("#2563eb")))

            painter.setPen(Qt.NoPen)

            painter.drawEllipse(0, 0, self.size, self.size)

            painter.setPen(QColor("white"))

            painter.setFont(
                QFont("Segoe UI", self.size // 3, QFont.Bold)
            )

            painter.drawText(
                self.rect(),
                Qt.AlignCenter,
                self.letter
            )

        painter.end()


# =========================================
# PROFILE WINDOW
# =========================================

class ProfileWindow(QWidget):

    # SIGNAL TO UPDATE SIDEBAR AVATAR
    avatar_updated = pyqtSignal(str)

    def __init__(self, username):

        super().__init__()

        self.username = username

        self.avatar_path = self.get_avatar_path()

        self.setWindowTitle("My Profile")

        self.setGeometry(350, 100, 500, 650)

        self.setStyleSheet("""
            QWidget {
                background-color: #0f172a;
                color: white;
                font-family: Segoe UI;
            }
            QLineEdit {
                background-color: #1e3a5f;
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
        """)

        self.setup_ui()

    def get_avatar_path(self):

        path = os.path.join(
            AVATARS_PATH,
            f"{self.username}.png"
        )

        return path if os.path.exists(path) else None

    def setup_ui(self):

        layout = QVBoxLayout()

        layout.setContentsMargins(40, 40, 40, 40)

        layout.setSpacing(20)

        # TITLE
        title = QLabel("My Profile")

        title.setFont(QFont("Segoe UI", 24, QFont.Bold))

        title.setAlignment(Qt.AlignCenter)

        # AVATAR SECTION
        avatar_frame = QFrame()

        avatar_frame.setStyleSheet("""
            QFrame {
                background-color: #112240;
                border-radius: 20px;
            }
        """)

        avatar_layout = QVBoxLayout()

        avatar_layout.setContentsMargins(
            20, 30, 20, 30
        )

        avatar_layout.setSpacing(15)

        avatar_layout.setAlignment(Qt.AlignCenter)

        # AVATAR WIDGET
        self.avatar = RoundAvatar(size=120)

        if self.avatar_path:

            self.avatar.set_image(self.avatar_path)

        else:

            self.avatar.set_letter(self.username[0])

        # USERNAME LABEL
        name_label = QLabel(self.username)

        name_label.setFont(
            QFont("Segoe UI", 18, QFont.Bold)
        )

        name_label.setAlignment(Qt.AlignCenter)

        name_label.setStyleSheet("color: #38bdf8;")

        # UPLOAD BUTTON
        upload_btn = QPushButton("📷 Change Avatar")

        upload_btn.clicked.connect(self.upload_avatar)

        upload_btn.setStyleSheet("""
            QPushButton {
                background-color: #1e3a5f;
                border: 2px solid #2563eb;
                border-radius: 15px;
                padding: 12px;
                color: white;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
        """)

        # REMOVE AVATAR BUTTON
        remove_btn = QPushButton("🗑 Remove Avatar")

        remove_btn.clicked.connect(self.remove_avatar)

        remove_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: 2px solid #dc2626;
                border-radius: 15px;
                padding: 12px;
                color: #dc2626;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #dc2626;
                color: white;
            }
        """)

        avatar_layout.addWidget(
            self.avatar,
            alignment=Qt.AlignCenter
        )

        avatar_layout.addWidget(name_label)

        avatar_layout.addWidget(upload_btn)

        avatar_layout.addWidget(remove_btn)

        avatar_frame.setLayout(avatar_layout)

        # PASSWORD SECTION
        password_frame = QFrame()

        password_frame.setStyleSheet("""
            QFrame {
                background-color: #112240;
                border-radius: 20px;
            }
        """)

        password_layout = QVBoxLayout()

        password_layout.setContentsMargins(
            20, 20, 20, 20
        )

        password_layout.setSpacing(12)

        pwd_title = QLabel("🔒 Change Password")

        pwd_title.setFont(
            QFont("Segoe UI", 14, QFont.Bold)
        )

        self.old_password = QLineEdit()

        self.old_password.setPlaceholderText(
            "Current password"
        )

        self.old_password.setEchoMode(
            QLineEdit.Password
        )

        self.new_password = QLineEdit()

        self.new_password.setPlaceholderText(
            "New password"
        )

        self.new_password.setEchoMode(
            QLineEdit.Password
        )

        self.confirm_password = QLineEdit()

        self.confirm_password.setPlaceholderText(
            "Confirm new password"
        )

        self.confirm_password.setEchoMode(
            QLineEdit.Password
        )

        save_pwd_btn = QPushButton("Save Password")

        save_pwd_btn.clicked.connect(
            self.change_password
        )

        password_layout.addWidget(pwd_title)

        password_layout.addWidget(self.old_password)

        password_layout.addWidget(self.new_password)

        password_layout.addWidget(self.confirm_password)

        password_layout.addWidget(save_pwd_btn)

        password_frame.setLayout(password_layout)

        # CLOSE BUTTON
        close_btn = QPushButton("✓ Done")

        close_btn.clicked.connect(self.close)

        layout.addWidget(title)

        layout.addWidget(avatar_frame)

        layout.addWidget(password_frame)

        layout.addWidget(close_btn)

        self.setLayout(layout)

    # =====================================
    # UPLOAD AVATAR
    # =====================================

    def upload_avatar(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Choose Avatar Image",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp)"
        )

        if not file_path:
            return

        os.makedirs(AVATARS_PATH, exist_ok=True)

        save_path = os.path.join(
            AVATARS_PATH,
            f"{self.username}.png"
        )

        # COPY AND SAVE IMAGE
        pixmap = QPixmap(file_path).scaled(
            200,
            200,
            Qt.KeepAspectRatioByExpanding,
            Qt.SmoothTransformation
        )

        pixmap.save(save_path, "PNG")

        self.avatar_path = save_path

        self.avatar.set_image(save_path)

        # NOTIFY SIDEBAR TO UPDATE
        self.avatar_updated.emit(save_path)

        QMessageBox.information(
            self,
            "Success",
            "Avatar updated successfully!"
        )

    # =====================================
    # REMOVE AVATAR
    # =====================================

    def remove_avatar(self):

        if self.avatar_path and os.path.exists(
            self.avatar_path
        ):

            os.remove(self.avatar_path)

        self.avatar_path = None

        self.avatar.set_letter(self.username[0])

        self.avatar_updated.emit("")

        QMessageBox.information(
            self,
            "Success",
            "Avatar removed."
        )

    # =====================================
    # CHANGE PASSWORD
    # =====================================

    def change_password(self):

        old = self.old_password.text().strip()

        new = self.new_password.text().strip()

        confirm = self.confirm_password.text().strip()

        if not old or not new or not confirm:

            QMessageBox.warning(
                self,
                "Error",
                "All password fields are required."
            )

            return

        if new != confirm:

            QMessageBox.warning(
                self,
                "Error",
                "New passwords do not match."
            )

            return

        try:

            conn = sqlite3.connect(DATABASE_PATH)

            cursor = conn.cursor()

            # VERIFY OLD PASSWORD
            cursor.execute("""
                SELECT * FROM users
                WHERE username=? AND password=?
            """, (self.username, old))

            user = cursor.fetchone()

            if not user:

                QMessageBox.warning(
                    self,
                    "Error",
                    "Current password is incorrect."
                )

                conn.close()

                return

            # UPDATE PASSWORD
            cursor.execute("""
                UPDATE users SET password=?
                WHERE username=?
            """, (new, self.username))

            conn.commit()

            conn.close()

            QMessageBox.information(
                self,
                "Success",
                "Password changed successfully!"
            )

            self.old_password.clear()

            self.new_password.clear()

            self.confirm_password.clear()

        except Exception as e:

            QMessageBox.critical(
                self,
                "Error",
                str(e)
            )