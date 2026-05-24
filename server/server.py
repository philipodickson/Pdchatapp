# =========================================
# SERVER — server.py
# =========================================

# type: ignore

import sys
import os

root = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

if root not in sys.path:
    sys.path.insert(0, root)

from flask import Flask, request
from flask_socketio import SocketIO, emit
from database.db import (
    init_db,
    save_message,
    get_recent_messages,
    delete_message_for_everyone,
    delete_message_for_me,
    clear_chat_for_everyone,
    save_private_message,
    get_private_messages,
    get_user_by_username,
    get_all_usernames,
    delete_private_message_for_everyone,
    delete_private_message_for_me
)

app = Flask(__name__)

app.config["SECRET_KEY"] = "realtimechat_secret_key"

socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    async_mode="threading"
)

# { sid: username }
online_users = {}

@app.route("/")
def index():
    return "✅ PdChatApp Server is Running!", 200

@app.route("/health")
def health():
    return "OK", 200

@socketio.on("connect")
def on_connect():

    print(f"✅ Connected: {request.sid}")


@socketio.on("join")
def on_join(data):

    username = data.get("username")

    online_users[request.sid] = username

    print(f"👤 {username} joined.")

    # SEND CHAT HISTORY
    history = get_recent_messages()

    for row in history:

        msg_id, msg_user, msg_text, msg_time = row

        emit(
            "receive_message",
            {
                "id": msg_id,
                "username": msg_user,
                "message": msg_text,
                "history": True
            }
        )

    # BROADCAST ONLINE USERS TO EVERYONE
    current_online = list(set(online_users.values()))

    socketio.emit(
        "online_users",
        current_online
    )

    # SEND ALL USERS FOR AUTOCOMPLETE
    all_users = get_all_usernames()

    emit("all_users", all_users)


@socketio.on("send_message")
def on_send_message(data):

    username = data.get("username")

    message = data.get("message")

    if not username or not message:
        return

    message_id = save_message(username, message)

    print(f"💬 {username}: {message}")

    socketio.emit(
        "receive_message",
        {
            "id": message_id,
            "username": username,
            "message": message
        }
    )


@socketio.on("disconnect")
def on_disconnect():

    username = online_users.pop(
        request.sid, "Unknown"
    )

    print(f"❌ {username} disconnected.")

    current_online = list(set(online_users.values()))

    socketio.emit("online_users", current_online)


@socketio.on("seen")
def on_seen(data):

    username = data.get("username")

    emit(
        "message_seen",
        {"username": username},
        broadcast=True
    )


@socketio.on("typing")
def on_typing(data):

    username = data.get("username")

    is_typing = data.get("is_typing")

    emit(
        "user_typing",
        {
            "username": username,
            "is_typing": is_typing
        },
        broadcast=True,
        include_self=False
    )


@socketio.on("delete_message")
def on_delete_message(data):

    message_id = data.get("message_id")

    username = data.get("username")

    delete_type = data.get("delete_type")

    if delete_type == "everyone":

        delete_message_for_everyone(message_id)

        socketio.emit(
            "message_deleted",
            {
                "message_id": message_id,
                "delete_type": "everyone"
            }
        )

    else:

        delete_message_for_me(message_id, username)

        emit(
            "message_deleted",
            {
                "message_id": message_id,
                "delete_type": "me"
            }
        )


@socketio.on("clear_chat")
def on_clear_chat(data):

    clear_type = data.get("clear_type")

    username = data.get("username")

    if clear_type == "everyone":

        clear_chat_for_everyone()

        socketio.emit(
            "chat_cleared",
            {"clear_type": "everyone"}
        )

    else:

        emit(
            "chat_cleared",
            {"clear_type": "me"}
        )


@socketio.on("private_message")
def on_private_message(data):

    from_user = data.get("from_user")

    to_user = data.get("to_user")

    message = data.get("message")

    user = get_user_by_username(to_user)

    if not user:

        emit(
            "private_error",
            {
                "error": f"User '{to_user}' does not exist."
            }
        )

        return

    message_id = save_private_message(
        from_user, to_user, message
    )

    print(f"🔒 {from_user} → {to_user}: {message}")

    socketio.emit(
        "private_message",
        {
            "id": message_id,
            "from_user": from_user,
            "to_user": to_user,
            "message": message
        }
    )


@socketio.on("get_private_history")
def on_get_private_history(data):

    user1 = data.get("user1")

    user2 = data.get("user2")

    history = get_private_messages(user1, user2)

    for row in history:

        msg_id, from_u, to_u, msg_text, sent_at = row

        emit(
            "private_history",
            {
                "id": msg_id,
                "from_user": from_u,
                "to_user": to_u,
                "message": msg_text
            }
        )


@socketio.on("delete_private_message")
def on_delete_private(data):

    message_id = data.get("message_id")

    username = data.get("username")

    delete_type = data.get("delete_type")

    if delete_type == "everyone":

        delete_private_message_for_everyone(message_id)

        socketio.emit(
            "private_message_deleted",
            {
                "message_id": message_id,
                "delete_type": "everyone"
            }
        )

    else:

        delete_private_message_for_me(
            message_id, username
        )

        emit(
            "private_message_deleted",
            {
                "message_id": message_id,
                "delete_type": "me"
            }
        )


if __name__ == "__main__":

    init_db()

    import os

    port = int(os.environ.get("PORT", 5000))

    print(f"🚀 Server running on port {port}")

    socketio.run(
        app,
        host="0.0.0.0",
        port=port,
        debug=False,
        use_reloader=False
    )