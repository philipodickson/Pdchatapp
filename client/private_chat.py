# =========================================
# PRIVATE CHAT — private_chat.py
# =========================================

# type: ignore

import threading

from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFrame,
    QScrollArea,
    QMessageBox
)

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont

from client.message_bubble import MessageBubble


class PrivateChat(QWidget):

    def __init__(self, my_username, target_username, worker):

        super().__init__()

        self.my_username = my_username

        self.target_username = target_username

        self.worker = worker

        self.bubble_map = {}

        self.setWindowTitle(
            f"💬 DM — {target_username}"
        )

        self.setGeometry(200, 100, 900, 650)

        self.setup_ui()

        self.connect_signals()

        threading.Thread(
            target=self.worker.request_private_history,
            args=(my_username, target_username),
            daemon=True
        ).start()

    def setup_ui(self):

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
                padding: 14px 24px;
                color: white;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1d4ed8;
            }
        """)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(10)

        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: #112240;
                border-radius: 15px;
            }
        """)

        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(20, 15, 20, 15)

        title = QLabel(
            f"🔒 Private Chat with {self.target_username}"
        )
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))

        subtitle = QLabel("Only you two can see this  •  Right-click to delete")
        subtitle.setFont(QFont("Segoe UI", 10))
        subtitle.setStyleSheet("color: #94a3b8;")

        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(subtitle)
        header.setLayout(header_layout)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                background: #0f172a;
                width: 6px;
                border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: #1e3a5f;
                border-radius: 3px;
            }
        """)

        self.scroll_widget = QWidget()
        self.scroll_widget.setStyleSheet(
            "background: transparent;"
        )

        self.messages_layout = QVBoxLayout()
        self.messages_layout.setSpacing(8)
        self.messages_layout.addStretch()
        self.scroll_widget.setLayout(self.messages_layout)
        self.scroll_area.setWidget(self.scroll_widget)

        input_frame = QFrame()
        input_frame.setStyleSheet("""
            QFrame {
                background-color: #112240;
                border-radius: 15px;
            }
        """)

        input_layout = QHBoxLayout()
        input_layout.setContentsMargins(15, 15, 15, 15)

        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText(
            f"Message {self.target_username}..."
        )
        self.message_input.returnPressed.connect(
            self.send_message
        )

        send_button = QPushButton("Send ➤")
        send_button.clicked.connect(self.send_message)

        input_layout.addWidget(self.message_input)
        input_layout.addWidget(send_button)
        input_frame.setLayout(input_layout)

        main_layout.addWidget(header)
        main_layout.addWidget(self.scroll_area)
        main_layout.addWidget(input_frame)
        self.setLayout(main_layout)

    def connect_signals(self):

        self.worker.private_message_received.connect(
            self.on_private_received
        )

        self.worker.private_history_received.connect(
            self.on_private_history
        )

        self.worker.private_error_received.connect(
            self.on_private_error
        )

        self.worker.private_message_deleted.connect(
            self.on_private_deleted
        )

    def on_private_received(self, data):

        from_user = data.get("from_user", "")
        to_user = data.get("to_user", "")
        message = data.get("message", "")
        message_id = data.get("id", None)

        relevant = (
            from_user == self.target_username and
            to_user == self.my_username
        ) or (
            from_user == self.my_username and
            to_user == self.target_username
        )

        if not relevant:
            return

        sent = (from_user == self.my_username)

        self.add_message(
            message,
            sender=from_user,
            sent=sent,
            message_id=message_id
        )

    def on_private_history(self, data):

        from_user = data.get("from_user", "")
        to_user = data.get("to_user", "")
        message = data.get("message", "")
        message_id = data.get("id", None)

        relevant = (
            from_user == self.target_username or
            to_user == self.target_username
        )

        if not relevant:
            return

        sent = (from_user == self.my_username)

        self.add_message(
            message,
            sender=from_user,
            sent=sent,
            message_id=message_id
        )

    def on_private_error(self, error):

        QMessageBox.warning(
            self,
            "Error",
            error
        )

        self.close()

    def add_message(
        self,
        message,
        sender="",
        sent=False,
        message_id=None
    ):

        bubble = MessageBubble(
            sender,
            message,
            sent=sent,
            message_id=message_id
        )

        bubble.delete_for_me.connect(
            self.on_delete_for_me
        )

        bubble.delete_for_everyone.connect(
            self.on_delete_for_everyone
        )

        if message_id:
            self.bubble_map[message_id] = bubble

        self.messages_layout.insertWidget(
            self.messages_layout.count() - 1,
            bubble
        )

        QTimer.singleShot(
            100,
            lambda:
            self.scroll_area.verticalScrollBar().setValue(
                self.scroll_area.verticalScrollBar().maximum()
            )
        )

    def on_delete_for_me(self, message_id):

        threading.Thread(
            target=self.worker.delete_private_message,
            args=(message_id, self.my_username, "me"),
            daemon=True
        ).start()

        self.remove_bubble(message_id)

    def on_delete_for_everyone(self, message_id):

        threading.Thread(
            target=self.worker.delete_private_message,
            args=(message_id, self.my_username, "everyone"),
            daemon=True
        ).start()

        self.remove_bubble(message_id)

    def remove_bubble(self, message_id):

        if message_id in self.bubble_map:

            bubble = self.bubble_map.pop(message_id)

            bubble.setParent(None)

            bubble.deleteLater()

    def on_private_deleted(self, data):

        message_id = data.get("message_id")

        delete_type = data.get("delete_type")

        if delete_type == "everyone":

            self.remove_bubble(message_id)

    def send_message(self):

        message = self.message_input.text().strip()

        if not message:
            return

        threading.Thread(
            target=self.worker.send_private,
            args=(
                self.my_username,
                self.target_username,
                message
            ),
            daemon=True
        ).start()

        self.message_input.clear()