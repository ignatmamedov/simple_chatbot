"""This module contains functions to manage chat sessions and message history."""

__copyright__ = "Copyright 2025, Ignat Mamedov"
__author__ = "Ignat Mamedov"
__email__ = "studentignat@gmail.com"


from typing import Dict

from models import Session
from models import Message, Role


sessions_store: Dict[str, Session] = {}


def create_session() -> str:
    """Create a new chat session and store it in the session store.

    :return: The ID of the newly created session
    :rtype: str
    """
    session = Session()
    sessions_store[session.id] = session
    print(sessions_store)
    return str(session.id)


def add_message(session_id: str, role: Role | str, content: str) -> None:
    """Add a message to a chat session's history.

    :param session_id: The ID of the session to which the message should be added
    :type session_id: str
    :param role: The role of the sender (e.g., "user" or "assistant")
    :type role: Role or str
    :param content: The message content
    :type content: str
    :raises ValueError: If the provided role string is invalid
    """
    session = get_session(session_id)
    if isinstance(role, str):
        try:
            role = Role(role)
        except ValueError as exc:
            raise ValueError(f"Invalid role: {role!r}") from exc

    message = Message(role=role, content=content)
    session.history.append(message)


def clear_history(session_id: str) -> None:
    """Clear the message history of a session.

    :param session_id: The ID of the session whose history should be cleared
    :type session_id: str
    """
    session = get_session(session_id)
    session.history.clear()


def get_session(session_id: str) -> Session:
    """Retrieve a chat session by its ID.

    :param session_id: The ID of the session to retrieve
    :type session_id: str
    :raises KeyError: If the session with the given ID is not found
    :return: The session object
    :rtype: Session
    """
    if session_id not in sessions_store:
        raise KeyError(f"Session '{session_id}' not found")

    return sessions_store[session_id]


def get_chat_history(session_id: str) -> list[dict]:
    """Get the chat history for a given session.

    :param session_id: The ID of the session
    :type session_id: str
    :return: A list of message dictionaries with role and content
    :rtype: list[dict]
    """
    session = get_session(session_id)
    history = session.history

    return [
        {"role": message.role.value.lower(), "content": message.content}
        for message in history
    ]
