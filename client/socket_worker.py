# =========================================
# SOCKET WORKER — socket_worker.py
# =========================================

# type: ignore

import socketio

from PyQt5.QtCore import QObject, pyqtSignal


class SocketWorker(QObject):

    message_received = pyqtSignal(dict)
    online_users_received = pyqtSignal(list)
    all_users_received = pyqtSignal(list)
    private_message_received = pyqtSignal(dict)
    private_history_received = pyqtSignal(dict)
    private_error_received = pyqtSignal(str)
    seen_received = pyqtSignal(dict)
    typing_received = pyqtSignal(dict)
    message_deleted = pyqtSignal(dict)
    chat_cleared = pyqtSignal(dict)
    private_message_deleted = pyqtSignal(dict)
    connected_signal = pyqtSignal()
    error_signal = pyqtSignal(str)

    def __init__(self, username):

        super().__init__()

        self.username = username

        self.sio = socketio.Client(
            reconnection=True,
            reconnection_attempts=5,
            reconnection_delay=1
        )

        self.register_events()

    def register_events(self):

        sio = self.sio

        @sio.on("connect")
        def on_connect():
            print("✅ Socket connected.")
            self.connected_signal.emit()

        @sio.on("receive_message")
        def on_receive(data):
            print(f"📨 Message: {data}")
            self.message_received.emit(data)

        @sio.on("online_users")
        def on_online_users(users):
            print(f"👥 Online users: {users}")
            self.online_users_received.emit(users)

        @sio.on("all_users")
        def on_all_users(users):
            print(f"📋 All users: {users}")
            self.all_users_received.emit(users)

        @sio.on("private_message")
        def on_private(data):
            print(f"🔒 Private: {data}")
            self.private_message_received.emit(data)

        @sio.on("private_history")
        def on_private_history(data):
            self.private_history_received.emit(data)

        @sio.on("private_error")
        def on_private_error(data):
            self.private_error_received.emit(
                data.get("error", "Unknown error")
            )

        @sio.on("message_seen")
        def on_seen(data):
            self.seen_received.emit(data)

        @sio.on("user_typing")
        def on_typing(data):
            self.typing_received.emit(data)

        @sio.on("message_deleted")
        def on_deleted(data):
            self.message_deleted.emit(data)

        @sio.on("chat_cleared")
        def on_cleared(data):
            self.chat_cleared.emit(data)

        @sio.on("private_message_deleted")
        def on_private_deleted(data):
            self.private_message_deleted.emit(data)

        @sio.on("disconnect")
        def on_disconnect():
            print("❌ Socket disconnected.")

    def connect_to_server(self):

        try:

            from client.config import SERVER_URL

            print(f"🔌 Waking up server...")

            # WAKE SERVER UP KWANZA
            import requests
            import time

            # JARIBU KUAMSHA SERVER
            for i in range(5):
                try:
                    response = requests.get(
                        SERVER_URL,
                        timeout=15
                    )
                    if response.status_code == 200:
                        print("✅ Server is awake!")
                        break
                except Exception:
                    print(f"⏳ Waiting for server... ({i+1}/5)")
                    time.sleep(5)

            # SASA UNGANIKA
            print(f"🔌 Connecting socket...")

            self.sio.connect(
                SERVER_URL,
                wait_timeout=60,
                transports=["polling", "websocket"]
            )

            time.sleep(2)

            if self.sio.connected:

                print("✅ Connected!")

                self.sio.emit(
                    "join",
                    {"username": self.username}
                )

            else:

                self.error_signal.emit(
                    "Server ilianza lakini socket haikusubiri.\nJaribu tena."
                )

        except Exception as e:

            print(f"❌ Error: {e}")

            self.error_signal.emit(
                f"Imeshindwa kuunganika.\nHakikisha internet ipo na ujaribu tena.\n\n{str(e)}"
            )

    def send_message(self, username, message):

        try:

            self.sio.emit(
                "send_message",
                {
                    "username": username,
                    "message": message
                }
            )

        except Exception as e:

            print(f"Send error: {e}")

    def send_private(self, from_user, to_user, message):

        try:

            self.sio.emit(
                "private_message",
                {
                    "from_user": from_user,
                    "to_user": to_user,
                    "message": message
                }
            )

        except Exception as e:

            print(f"Private send error: {e}")

    def request_private_history(self, user1, user2):

        try:

            self.sio.emit(
                "get_private_history",
                {
                    "user1": user1,
                    "user2": user2
                }
            )

        except Exception as e:

            print(f"History error: {e}")

    def send_seen(self, username):

        try:

            self.sio.emit(
                "seen",
                {"username": username}
            )

        except Exception as e:

            print(f"Seen error: {e}")

    def send_typing(self, username, is_typing):

        try:

            self.sio.emit(
                "typing",
                {
                    "username": username,
                    "is_typing": is_typing
                }
            )

        except Exception as e:

            print(f"Typing error: {e}")

    def delete_message(
        self, message_id, username, delete_type
    ):

        try:

            self.sio.emit(
                "delete_message",
                {
                    "message_id": message_id,
                    "username": username,
                    "delete_type": delete_type
                }
            )

        except Exception as e:

            print(f"Delete error: {e}")

    def clear_chat(self, username, clear_type):

        try:

            self.sio.emit(
                "clear_chat",
                {
                    "username": username,
                    "clear_type": clear_type
                }
            )

        except Exception as e:

            print(f"Clear error: {e}")

    def delete_private_message(
        self, message_id, username, delete_type
    ):

        try:

            self.sio.emit(
                "delete_private_message",
                {
                    "message_id": message_id,
                    "username": username,
                    "delete_type": delete_type
                }
            )

        except Exception as e:

            print(f"Delete private error: {e}")

    def disconnect(self):

        try:

            if self.sio.connected:

                self.sio.disconnect()

        except Exception:

            pass