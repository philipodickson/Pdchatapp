# =========================================
# DATABASE — db.py
# =========================================

# type: ignore

import sqlite3
import os

DATABASE_PATH = "database/chat_app.db"


def init_db():

    os.makedirs("database", exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            message TEXT NOT NULL,
            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            deleted_for_everyone INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS deleted_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message_id INTEGER NOT NULL,
            deleted_by TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS private_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_user TEXT NOT NULL,
            to_user TEXT NOT NULL,
            message TEXT NOT NULL,
            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            deleted_for_everyone INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS deleted_private_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message_id INTEGER NOT NULL,
            deleted_by TEXT NOT NULL
        )
    """)

    connection.commit()

    connection.close()

    print("✅ Database initialized.")


def get_user(username, password):

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM users
        WHERE username=? AND password=?
    """, (username, password))

    user = cursor.fetchone()

    connection.close()

    return user


def get_user_by_username(username):

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM users WHERE username=?
    """, (username,))

    user = cursor.fetchone()

    connection.close()

    return user


def get_all_usernames():

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("SELECT username FROM users")

    users = [row[0] for row in cursor.fetchall()]

    connection.close()

    return users


def create_user(username, password):

    try:

        connection = sqlite3.connect(DATABASE_PATH)

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO users (username, password)
            VALUES (?, ?)
        """, (username, password))

        connection.commit()

        connection.close()

        return True

    except sqlite3.IntegrityError:

        return False


def save_message(username, message):

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO messages (username, message)
        VALUES (?, ?)
    """, (username, message))

    message_id = cursor.lastrowid

    connection.commit()

    connection.close()

    return message_id


def get_recent_messages(limit=50):

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, username, message, sent_at
        FROM messages
        WHERE deleted_for_everyone = 0
        ORDER BY sent_at DESC
        LIMIT ?
    """, (limit,))

    messages = cursor.fetchall()

    connection.close()

    return list(reversed(messages))


def delete_message_for_everyone(message_id):

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE messages
        SET deleted_for_everyone = 1
        WHERE id = ?
    """, (message_id,))

    connection.commit()

    connection.close()


def delete_message_for_me(message_id, username):

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO deleted_messages
        (message_id, deleted_by)
        VALUES (?, ?)
    """, (message_id, username))

    connection.commit()

    connection.close()


def clear_chat_for_everyone():

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE messages
        SET deleted_for_everyone = 1
    """)

    connection.commit()

    connection.close()


def save_private_message(from_user, to_user, message):

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO private_messages
        (from_user, to_user, message)
        VALUES (?, ?, ?)
    """, (from_user, to_user, message))

    message_id = cursor.lastrowid

    connection.commit()

    connection.close()

    return message_id


def get_private_messages(user1, user2, limit=50):

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, from_user, to_user, message, sent_at
        FROM private_messages
        WHERE deleted_for_everyone = 0
        AND (
            (from_user=? AND to_user=?)
            OR
            (from_user=? AND to_user=?)
        )
        ORDER BY sent_at DESC
        LIMIT ?
    """, (user1, user2, user2, user1, limit))

    messages = cursor.fetchall()

    connection.close()

    return list(reversed(messages))


def delete_private_message_for_everyone(message_id):

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE private_messages
        SET deleted_for_everyone = 1
        WHERE id = ?
    """, (message_id,))

    connection.commit()

    connection.close()


def delete_private_message_for_me(message_id, username):

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO deleted_private_messages
        (message_id, deleted_by)
        VALUES (?, ?)
    """, (message_id, username))

    connection.commit()

    connection.close()