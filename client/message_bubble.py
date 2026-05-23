# =========================================
# MESSAGE BUBBLE — message_bubble.py
# =========================================

# type: ignore

import os

from PyQt5.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QMenu,
    QAction
)

from PyQt5.QtCore import Qt, QSize, pyqtSignal
from PyQt5.QtGui import (
    QFont,
    QColor,
    QPainter,
    QBrush,
    QPainterPath,
    QPixmap
)

AVATARS_PATH = "database/avatars"


# =========================================
# AVATAR WIDGET
# =========================================

class AvatarWidget(QWidget):

    def __init__(self, username, size=42):

        super().__init__()

        self.username = username

        self.size = size

        self.pixmap_data = None

        self.letter = username[0].upper() if username else "?"

        self.setFixedSize(QSize(size, size))

        self.load_avatar()

    def load_avatar(self):

        path = os.path.join(
            AVATARS_PATH,
            f"{self.username}.png"
        )

        if os.path.exists(path):

            self.pixmap_data = QPixmap(path).scaled(
                self.size,
                self.size,
                Qt.KeepAspectRatioByExpanding,
                Qt.SmoothTransformation
            )

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.setRenderHint(QPainter.Antialiasing)

        path = QPainterPath()

        path.addEllipse(0, 0, self.size, self.size)

        painter.setClipPath(path)

        if self.pixmap_data:

            painter.drawPixmap(0, 0, self.pixmap_data)

        else:

            painter.setBrush(QBrush(QColor("#10b981")))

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
# MESSAGE BUBBLE
# =========================================

class MessageBubble(QWidget):

    delete_for_me = pyqtSignal(int)

    delete_for_everyone = pyqtSignal(int)

    def __init__(
        self,
        username,
        message,
        sent=True,
        message_id=None
    ):

        super().__init__()

        self.username = username

        self.message = message

        self.sent = sent

        self.message_id = message_id

        self.setup_ui()

    def setup_ui(self):

        outer = QHBoxLayout()

        outer.setContentsMargins(10, 4, 10, 4)

        outer.setSpacing(10)

        bubble_col = QVBoxLayout()

        bubble_col.setSpacing(4)

        name_label = QLabel(self.username)

        name_label.setFont(
            QFont("Segoe UI", 9, QFont.Bold)
        )

        text_label = QLabel(self.message)

        text_label.setWordWrap(True)

        text_label.setMaximumWidth(480)

        text_label.setFont(QFont("Segoe UI", 11))

        text_label.setMargin(12)

        text_label.setContextMenuPolicy(
            Qt.CustomContextMenu
        )

        text_label.customContextMenuRequested.connect(
            self.show_context_menu
        )

        # =====================================
        # SENT — BLUE — RIGHT
        # =====================================

        if self.sent:

            name_label.setAlignment(Qt.AlignRight)

            name_label.setStyleSheet(
                "color: #94a3b8; padding-right: 6px;"
            )

            text_label.setStyleSheet("""
                QLabel {
                    background-color: #2563eb;
                    color: white;
                    border-top-left-radius: 18px;
                    border-top-right-radius: 18px;
                    border-bottom-left-radius: 18px;
                    border-bottom-right-radius: 5px;
                    padding: 12px;
                }
            """)

            bubble_col.addWidget(name_label)

            bubble_col.addWidget(text_label)

            outer.addStretch()

            outer.addLayout(bubble_col)

        # =====================================
        # RECEIVED — GREEN — LEFT WITH AVATAR
        # =====================================

        else:

            name_label.setAlignment(Qt.AlignLeft)

            name_label.setStyleSheet(
                "color: #94a3b8; padding-left: 6px;"
            )

            text_label.setStyleSheet("""
                QLabel {
                    background-color: #10b981;
                    color: white;
                    border-top-left-radius: 18px;
                    border-top-right-radius: 18px;
                    border-bottom-left-radius: 5px;
                    border-bottom-right-radius: 18px;
                    padding: 12px;
                }
            """)

            # AVATAR — SHOW DP IF EXISTS
            avatar = AvatarWidget(
                self.username,
                size=42
            )

            bubble_col.addWidget(name_label)

            bubble_col.addWidget(text_label)

            avatar_col = QVBoxLayout()

            avatar_col.addStretch()

            avatar_col.addWidget(avatar)

            outer.addLayout(avatar_col)

            outer.addLayout(bubble_col)

            outer.addStretch()

        self.setLayout(outer)

    def show_context_menu(self, pos):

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

        delete_me = QAction("🗑 Delete for Me", self)

        delete_everyone = QAction(
            "❌ Delete for Everyone", self
        )

        delete_me.triggered.connect(
            lambda: self.delete_for_me.emit(
                self.message_id or 0
            )
        )

        delete_everyone.triggered.connect(
            lambda: self.delete_for_everyone.emit(
                self.message_id or 0
            )
        )

        menu.addAction(delete_me)

        menu.addAction(delete_everyone)

        menu.exec_(self.mapToGlobal(pos))