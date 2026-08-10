import json
import os
import uuid
from datetime import datetime


# =========================================================
# Storage File
# =========================================================

STORAGE_FILE = "chat_storage.json"


# =========================================================
# Load Existing Chats
# =========================================================

def load_chats():

    if not os.path.exists(STORAGE_FILE):
        return {}

    try:

        with open(
            STORAGE_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except (json.JSONDecodeError, OSError):

        return {}


# =========================================================
# Save Chats
# =========================================================

def save_chats(chats):

    with open(
        STORAGE_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            chats,
            file,
            indent=4,
            ensure_ascii=False
        )


# =========================================================
# In-Memory Chat Data
# =========================================================

chats = load_chats()


# =========================================================
# Create Session
# =========================================================

def create_session():

    session_id = str(uuid.uuid4())

    now = datetime.now().isoformat()

    chats[session_id] = {
        "id": session_id,
        "title": "New Chat",
        "messages": [],
        "created_at": now,
        "updated_at": now
    }

    save_chats(chats)

    return session_id


# =========================================================
# Get Session
# =========================================================

def get_session(session_id):

    return chats.get(session_id)


# =========================================================
# Save Session
# =========================================================

def save_session(session_id):

    if session_id in chats:

        chats[session_id]["updated_at"] = (
            datetime.now().isoformat()
        )

        save_chats(chats)


# =========================================================
# Delete Session
# =========================================================

def delete_session(session_id):

    if session_id in chats:

        del chats[session_id]

        save_chats(chats)


# =========================================================
# Get All Sessions
# =========================================================

def get_all_sessions():

    return chats