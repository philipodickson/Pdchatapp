# =========================================
# CHAT DASHBOARD — chat_dashboard.py
# =========================================

# type: ignore

import threading
import os

from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QFrame,
    QScrollArea,
    QMessageBox,
    QMenu,
    QAction,
    QCompleter
)

from PyQt5.QtCore import Qt, QTimer, QStringListModel
from PyQt5.QtGui import QFont

from client.message_bubble import MessageBubble
from client.socket_worker import SocketWorker


class ChatDashboard(QWidget):

    def __init__(self, username):

        super().__init__()

        self.username = username

        self.setWindowTitle("Realtime Chat")

        self.setGeometry(100, 50, 1300, 750)

        self.bubble_map = {}

        self.all_usernames = []

        self.worker = SocketWorker(username)

        self.worker.message_received.connect(
            self.on_message_received
        )

        self.worker.online_users_received.connect(
            self.update_users
        )

        self.worker.all_users_received.connect(
            self.update_all_users
        )

        self.worker.seen_received.connect(
            self.show_seen
        )

        self.worker.typing_received.connect(
            self.on_typing_received
        )

        self.worker.message_deleted.connect(
            self.on_message_deleted
        )

        self.worker.chat_cleared.connect(
            self.on_chat_cleared
        )

        self.worker.error_signal.connect(
            self.on_error
        )

        self.setup_ui()

        thread = threading.Thread(
            target=self.worker.connect_to_server,
            daemon=True
        )

        thread.start()

    def setup_ui(self):

        self.setStyleSheet("""
            QWidget {
                background-color: #0f172a;
                color: white;
                font-family: Segoe UI;
            }
            QListWidget {
                background-color: #0f172a;
                border: none;
                border-radius: 10px;
                padding: 10px;
                font-size: 14px;
            }
            QListWidget::item {
                padding: 8px;
                border-radius: 8px;
                margin-bottom: 4px;
            }
            QListWidget::item:hover {
                background-color: #1e3a5f;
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

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        # =====================================
        # SIDEBAR
        # =====================================

        sidebar = QFrame()
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #112240;
                border-radius: 20px;
            }
        """)

        sidebar_layout = QVBoxLayout()
        sidebar_layout.setContentsMargins(20, 20, 20, 20)
        sidebar_layout.setSpacing(10)

        app_title = QLabel("💬 Realtime Chat")
        app_title.setFont(QFont("Segoe UI", 20, QFont.Bold))

        from client.profile_window import RoundAvatar

        self.mini_avatar = RoundAvatar(size=60)

        avatar_path = os.path.join(
            "database/avatars",
            f"{self.username}.png"
        )

        if os.path.exists(avatar_path):
            self.mini_avatar.set_image(avatar_path)
        else:
            self.mini_avatar.set_letter(self.username[0])

        user_label = QLabel(f"👤 {self.username}")
        user_label.setFont(QFont("Segoe UI", 11))
        user_label.setStyleSheet("color: #38bdf8;")

        profile_btn = QPushButton("✏️ Edit Profile")
        profile_btn.clicked.connect(self.open_profile)
        profile_btn.setStyleSheet("""
            QPushButton {
                background-color: #1e3a5f;
                border: 2px solid #2563eb;
                border-radius: 12px;
                padding: 10px;
                color: white;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
        """)

        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet("background-color: #1e3a5f;")

        online_title = QLabel("🟢 Online Users")
        online_title.setFont(QFont("Segoe UI", 13, QFont.Bold))

        self.users_list = QListWidget()
        self.users_list.setCursor(Qt.PointingHandCursor)
        self.users_list.itemClicked.connect(
            self.open_private_chat
        )

        dm_title = QLabel("📨 Send DM")
        dm_title.setFont(QFont("Segoe UI", 13, QFont.Bold))

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "🔍 Type username..."
        )
        self.search_input.setStyleSheet("""
            QLineEdit {
                background-color: #0f172a;
                border: 2px solid #1e3a5f;
                border-radius: 12px;
                padding: 10px;
                color: white;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 2px solid #38bdf8;
            }
        """)

        self.completer_model = QStringListModel([])

        self.completer = QCompleter(self)

        self.completer.setModel(self.completer_model)

        self.completer.setCaseSensitivity(Qt.CaseInsensitive)

        self.completer.setFilterMode(Qt.MatchContains)

        self.completer.setCompletionMode(
            QCompleter.PopupCompletion
        )

        self.completer.popup().setStyleSheet("""
            QListView {
                background-color: #1e3a5f;
                color: white;
                border: 2px solid #38bdf8;
                border-radius: 10px;
                padding: 5px;
                font-size: 13px;
                font-family: Segoe UI;
            }
            QListView::item {
                padding: 10px;
                border-radius: 6px;
                margin: 2px;
            }
            QListView::item:hover {
                background-color: #2563eb;
            }
            QListView::item:selected {
                background-color: #2563eb;
            }
        """)

        self.search_input.setCompleter(self.completer)

        self.completer.activated.connect(
            self.open_dm_from_completer
        )

        self.search_input.returnPressed.connect(
            self.open_dm_from_search
        )

        dm_btn = QPushButton("Open DM ➤")
        dm_btn.clicked.connect(self.open_dm_from_search)
        dm_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                border: none;
                border-radius: 12px;
                padding: 10px;
                color: white;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)

        clear_btn = QPushButton("🧹 Clear Chat")
        clear_btn.clicked.connect(self.confirm_clear_chat)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #1e3a5f;
                border: 2px solid #38bdf8;
                border-radius: 12px;
                padding: 10px;
                color: white;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #38bdf8;
            }
        """)

        logout_button = QPushButton("🚪 Logout")
        logout_button.clicked.connect(self.logout)
        logout_button.setStyleSheet("""
            QPushButton {
                background-color: #dc2626;
                border: none;
                border-radius: 15px;
                padding: 14px;
                color: white;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #b91c1c;
            }
        """)

        sidebar_layout.addWidget(app_title)
        sidebar_layout.addWidget(
            self.mini_avatar,
            alignment=Qt.AlignCenter
        )
        sidebar_layout.addWidget(user_label)
        sidebar_layout.addWidget(profile_btn)
        sidebar_layout.addWidget(divider)
        sidebar_layout.addSpacing(5)
        sidebar_layout.addWidget(online_title)
        sidebar_layout.addWidget(self.users_list)
        sidebar_layout.addWidget(dm_title)
        sidebar_layout.addWidget(self.search_input)
        sidebar_layout.addWidget(dm_btn)
        sidebar_layout.addWidget(clear_btn)
        sidebar_layout.addStretch()
        sidebar_layout.addWidget(logout_button)
        sidebar.setLayout(sidebar_layout)

        # =====================================
        # CHAT AREA
        # =====================================

        chat_frame = QFrame()
        chat_frame.setStyleSheet("""
            QFrame {
                background-color: #112240;
                border-radius: 20px;
            }
        """)

        chat_layout = QVBoxLayout()
        chat_layout.setContentsMargins(20, 20, 20, 20)
        chat_layout.setSpacing(10)

        chat_header = QLabel("🌐 Global Chat Room")
        chat_header.setFont(QFont("Segoe UI", 20, QFont.Bold))

        header_sub = QLabel(
            "Messages are visible to everyone  •  Right-click a message to delete"
        )
        header_sub.setFont(QFont("Segoe UI", 10))
        header_sub.setStyleSheet("color: #94a3b8;")

        header_divider = QFrame()
        header_divider.setFrameShape(QFrame.HLine)
        header_divider.setStyleSheet(
            "background-color: #1e3a5f;"
        )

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

        self.typing_label = QLabel("")
        self.typing_label.setFont(QFont("Segoe UI", 10))
        self.typing_label.setStyleSheet(
            "color: #38bdf8; padding-left: 10px;"
        )
        self.typing_label.setFixedHeight(20)

        self.typing_timer = QTimer()
        self.typing_timer.setSingleShot(True)
        self.typing_timer.timeout.connect(self.hide_typing)

        input_frame = QFrame()
        input_frame.setStyleSheet("""
            QFrame {
                background-color: #0f172a;
                border-radius: 15px;
            }
        """)

        input_layout = QHBoxLayout()
        input_layout.setContentsMargins(10, 10, 10, 10)

        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText(
            "Type your message..."
        )
        self.message_input.returnPressed.connect(
            self.send_message
        )
        self.message_input.textChanged.connect(
            self.on_text_changed
        )

        send_button = QPushButton("Send ➤")
        send_button.clicked.connect(self.send_message)

        input_layout.addWidget(self.message_input)
        input_layout.addWidget(send_button)
        input_frame.setLayout(input_layout)

        chat_layout.addWidget(chat_header)
        chat_layout.addWidget(header_sub)
        chat_layout.addWidget(header_divider)
        chat_layout.addWidget(self.scroll_area)
        chat_layout.addWidget(self.typing_label)
        chat_layout.addWidget(input_frame)
        chat_frame.setLayout(chat_layout)

        main_layout.addWidget(sidebar, 1)
        main_layout.addWidget(chat_frame, 3)
        self.setLayout(main_layout)

    def update_users(self, users):

        print(f"👥 UPDATE USERS: {users}")

        self.users_list.clear()

        for user in users:

            if user != self.username:

                item = QListWidgetItem(f"🟢 {user}")

                item.setData(Qt.UserRole, user)

                item.setToolTip(
                    f"Click to open DM with {user}"
                )

                self.users_list.addItem(item)

        print(
            f"✅ USERS LIST COUNT: {self.users_list.count()}"
        )

    def update_all_users(self, users):

        self.all_usernames = [
            u for u in users
            if u != self.username
        ]

        self.completer_model.setStringList(
            self.all_usernames
        )

    def on_message_received(self, data):

        username = data.get("username", "")
        message = data.get("message", "")
        message_id = data.get("id", None)
        is_history = data.get("history", False)

        if username == self.username:
            if is_history:
                self.add_message(
                    message,
                    sender=username,
                    sent=True,
                    message_id=message_id
                )
        else:
            self.add_message(
                message,
                sender=username,
                sent=False,
                message_id=message_id
            )
            threading.Thread(
                target=self.worker.send_seen,
                args=(self.username,),
                daemon=True
            ).start()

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

        if sent:
            self.seen_label = QLabel("  ✓ Delivered")
            self.seen_label.setStyleSheet(
                "color: #64748b; font-size: 10px;"
            )
            self.seen_label.setAlignment(Qt.AlignRight)
            self.messages_layout.insertWidget(
                self.messages_layout.count() - 1,
                self.seen_label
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
            target=self.worker.delete_message,
            args=(message_id, self.username, "me"),
            daemon=True
        ).start()

        self.remove_bubble(message_id)

    def on_delete_for_everyone(self, message_id):

        threading.Thread(
            target=self.worker.delete_message,
            args=(message_id, self.username, "everyone"),
            daemon=True
        ).start()

        self.remove_bubble(message_id)

    def remove_bubble(self, message_id):

        if message_id in self.bubble_map:

            bubble = self.bubble_map.pop(message_id)

            bubble.setParent(None)

            bubble.deleteLater()

    def on_message_deleted(self, data):

        message_id = data.get("message_id")

        delete_type = data.get("delete_type")

        if delete_type == "everyone":

            self.remove_bubble(message_id)

    def confirm_clear_chat(self):

        menu = QMenu(self)

        menu.setStyleSheet("""
            QMenu {
                background-color: #112240;
                color: white;
                border: 1px solid #1e3a5f;
                border-radius: 10px;
                padding: 5px;
            }
            QMenu::item {
                padding: 8px 20px;
                border-radius: 6px;
            }
            QMenu::item:selected {
                background-color: #1e3a5f;
            }
        """)

        clear_me = QAction("🧹 Clear for Me", self)

        clear_everyone = QAction(
            "❌ Clear for Everyone", self
        )

        clear_me.triggered.connect(
            lambda: self.clear_chat("me")
        )

        clear_everyone.triggered.connect(
            lambda: self.clear_chat("everyone")
        )

        menu.addAction(clear_me)
        menu.addAction(clear_everyone)

        menu.exec_(
            self.mapToGlobal(self.sender().pos())
        )

    def clear_chat(self, clear_type):

        threading.Thread(
            target=self.worker.clear_chat,
            args=(self.username, clear_type),
            daemon=True
        ).start()

        self.clear_all_bubbles()

    def clear_all_bubbles(self):

        while self.messages_layout.count() > 1:

            item = self.messages_layout.takeAt(0)

            if item.widget():

                item.widget().deleteLater()

        self.bubble_map.clear()

    def on_chat_cleared(self, data):

        clear_type = data.get("clear_type")

        if clear_type == "everyone":

            self.clear_all_bubbles()

    def show_seen(self, data):

        try:
            self.seen_label.setText("  ✓✓ Seen")
            self.seen_label.setStyleSheet(
                "color: #38bdf8; font-size: 10px;"
            )
        except Exception:
            pass

    def on_typing_received(self, data):

        username = data.get("username", "")
        is_typing = data.get("is_typing", False)

        if is_typing:
            self.typing_label.setText(
                f"✏️ {username} is typing..."
            )
            self.typing_timer.start(3000)
        else:
            self.hide_typing()

    def hide_typing(self):

        self.typing_label.setText("")

    def on_text_changed(self, text):

        if text:
            threading.Thread(
                target=self.worker.send_typing,
                args=(self.username, True),
                daemon=True
            ).start()
        else:
            threading.Thread(
                target=self.worker.send_typing,
                args=(self.username, False),
                daemon=True
            ).start()

    def open_private_chat(self, item):

        target = item.data(Qt.UserRole)

        if not target:
            return

        self.launch_private_chat(target)

    def open_dm_from_completer(self, selected_name):

        if not selected_name:
            return

        if selected_name == self.username:
            return

        self.search_input.clear()

        self.launch_private_chat(selected_name)

    def open_dm_from_search(self):

        target = self.search_input.text().strip()

        if not target:
            return

        if target == self.username:
            QMessageBox.warning(
                self,
                "Error",
                "You cannot DM yourself."
            )
            return

        self.search_input.clear()

        self.launch_private_chat(target)

    def launch_private_chat(self, target):

        from client.private_chat import PrivateChat

        self.private = PrivateChat(
            self.username,
            target,
            self.worker
        )

        self.private.show()

    def open_profile(self):

        from client.profile_window import ProfileWindow

        self.profile = ProfileWindow(self.username)

        self.profile.avatar_updated.connect(
            self.update_mini_avatar
        )

        self.profile.show()

    def update_mini_avatar(self, path):

        if path:
            self.mini_avatar.set_image(path)
        else:
            self.mini_avatar.set_letter(
                self.username[0]
            )

    def send_message(self):

        message = self.message_input.text().strip()

        if not message:
            return

        self.add_message(
            message,
            sender=self.username,
            sent=True,
            message_id=None
        )

        threading.Thread(
            target=self.worker.send_message,
            args=(self.username, message),
            daemon=True
        ).start()

        self.message_input.clear()

    def on_error(self, error):

        QMessageBox.warning(
            self,
            "Connection Error",
            f"Cannot connect to server.\n{error}"
        )

    def logout(self):

        threading.Thread(
            target=self.worker.disconnect,
            daemon=True
        ).start()

        from client.login_window import LoginWindow

        self.login = LoginWindow()
        self.login.show()
        self.close()