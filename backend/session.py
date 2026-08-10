import uuid

sessions = {}

def create_session():
    session_id = str(uuid.uuid4())

    sessions[session_id] = {
        "title": "New Chat",
        "messages": []
    }

    return session_id