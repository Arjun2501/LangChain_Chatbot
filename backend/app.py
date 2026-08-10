from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from chatbot import ask_ai

from storage import (
    chats,
    create_session,
    get_session,
    save_session,
    delete_session,
    get_all_sessions
)


# =========================================================
# FastAPI
# =========================================================

app = FastAPI(
    title="AI Chatbot",
    description="LangChain + Groq + Math/Weather/Time Tools",
    version="1.0.0"
)


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


# =========================================================
# Request Models
# =========================================================

class ChatRequest(BaseModel):

    session: str

    message: str


class EditRequest(BaseModel):

    session: str

    index: int

    text: str


class RenameRequest(BaseModel):

    session: str

    title: str


# =========================================================
# ROOT
# =========================================================

@app.get("/")
def root():

    return {
        "status": "success",
        "message": "AI Chatbot Backend is Running"
    }


# =========================================================
# CREATE NEW CHAT
# =========================================================

@app.post("/new")
def new_chat():

    session_id = create_session()

    return {
        "session": session_id
    }


# =========================================================
# GET ALL CHATS
# =========================================================

@app.get("/sessions")
def get_sessions():

    sessions = get_all_sessions()

    result = {}

    for session_id, session in sessions.items():

        result[session_id] = {
            "id": session_id,
            "title": session.get(
                "title",
                "New Chat"
            ),
            "messages": session.get(
                "messages",
                []
            ),
            "created_at": session.get(
                "created_at"
            ),
            "updated_at": session.get(
                "updated_at"
            )
        }

    return result


# =========================================================
# GET CHAT MESSAGES
# =========================================================

@app.get("/messages/{session_id}")
def get_messages(session_id: str):

    session = get_session(session_id)

    if not session:

        return {
            "error": "Session not found"
        }

    return {
        "session": session_id,
        "title": session.get(
            "title",
            "New Chat"
        ),
        "messages": session.get(
            "messages",
            []
        )
    }


# =========================================================
# CHAT
# =========================================================

@app.post("/chat")
def chat(request: ChatRequest):

    # -----------------------------------------------------
    # Check session
    # -----------------------------------------------------

    session = get_session(
        request.session
    )

    if not session:

        return {
            "error": "Invalid session"
        }


    # -----------------------------------------------------
    # Get previous messages
    # -----------------------------------------------------

    history = session.get(
        "messages",
        []
    )


    # -----------------------------------------------------
    # Ask AI
    # -----------------------------------------------------

    answer = ask_ai(
        question=request.message,
        history=history
    )


    # -----------------------------------------------------
    # Store User Message
    # -----------------------------------------------------

    user_message = {
        "role": "human",
        "content": request.message,
        "timestamp": __import__(
            "datetime"
        ).datetime.now().isoformat()
    }


    # -----------------------------------------------------
    # Store AI Response
    # -----------------------------------------------------

    ai_message = {
        "role": "ai",
        "content": answer,
        "timestamp": __import__(
            "datetime"
        ).datetime.now().isoformat()
    }


    # -----------------------------------------------------
    # Add to Session
    # -----------------------------------------------------

    session["messages"].append(
        user_message
    )

    session["messages"].append(
        ai_message
    )


    # -----------------------------------------------------
    # Chat Title
    # -----------------------------------------------------

    # Use first user question as title

    if session["title"] == "New Chat":

        title = request.message.strip()

        if len(title) > 40:

            title = title[:40] + "..."

        session["title"] = title


    # -----------------------------------------------------
    # Save
    # -----------------------------------------------------

    save_session(
        request.session
    )


    # -----------------------------------------------------
    # Return
    # -----------------------------------------------------

    return {
        "session": request.session,

        "answer": answer,

        "title": session["title"],

        "messages": session["messages"]
    }


# =========================================================
# EDIT MESSAGE
# =========================================================

@app.post("/edit")
def edit_message(request: EditRequest):

    session = get_session(
        request.session
    )

    if not session:

        return {
            "error": "Invalid session"
        }


    messages = session.get(
        "messages",
        []
    )


    # -----------------------------------------------------
    # Validate index
    # -----------------------------------------------------

    if (
        request.index < 0
        or request.index >= len(messages)
    ):

        return {
            "error": "Invalid message index"
        }


    # -----------------------------------------------------
    # Check user message
    # -----------------------------------------------------

    if messages[request.index]["role"] != "human":

        return {
            "error": "Only user messages can be edited"
        }


    # -----------------------------------------------------
    # History before edited message
    # -----------------------------------------------------

    previous_messages = messages[
        :request.index
    ]


    # -----------------------------------------------------
    # Generate new answer
    # -----------------------------------------------------

    answer = ask_ai(
        question=request.text,
        history=[
            [
                message["role"],
                message["content"]
            ]
            for message in previous_messages
        ]
    )


    # -----------------------------------------------------
    # Replace conversation from edited point
    # -----------------------------------------------------

    session["messages"] = previous_messages + [

        {
            "role": "human",
            "content": request.text,
            "timestamp": __import__(
                "datetime"
            ).datetime.now().isoformat()
        },

        {
            "role": "ai",
            "content": answer,
            "timestamp": __import__(
                "datetime"
            ).datetime.now().isoformat()
        }

    ]


    # -----------------------------------------------------
    # Update title
    # -----------------------------------------------------

    title = request.text.strip()

    if len(title) > 40:

        title = title[:40] + "..."

    session["title"] = title


    # -----------------------------------------------------
    # Save
    # -----------------------------------------------------

    save_session(
        request.session
    )


    return {
        "session": request.session,

        "answer": answer,

        "title": session["title"],

        "messages": session["messages"]
    }


# =========================================================
# RENAME CHAT
# =========================================================

@app.put("/rename")
def rename_chat(request: RenameRequest):

    session = get_session(
        request.session
    )

    if not session:

        return {
            "error": "Session not found"
        }


    session["title"] = request.title


    save_session(
        request.session
    )


    return {
        "message": "Chat renamed successfully",

        "title": request.title
    }


# =========================================================
# DELETE CHAT
# =========================================================

@app.delete("/session/{session_id}")
def delete_chat(session_id: str):

    session = get_session(
        session_id
    )

    if not session:

        return {
            "error": "Session not found"
        }


    delete_session(
        session_id
    )


    return {
        "message": "Chat deleted successfully"
    }