from typing import Dict

from models import Session
from models import Message, Role


sessions_store: Dict[str, Session] = {}


def create_session() -> str:
    session = Session()
    sessions_store[session.id] = session
    print(sessions_store)
    return str(session.id)


def add_message(session_id: str, role: Role | str, content: str) -> None:
    session = get_session(session_id)
    if isinstance(role, str):
        try:
            role = Role(role)
        except ValueError as exc:
            raise ValueError(f"Invalid role: {role!r}") from exc

    message = Message(role=role, content=content)
    session.history.append(message)


def clear_history(session_id: str) -> None:
    session = get_session(session_id)
    session.history.clear()


def get_session(session_id: str) -> Session:
    if session_id not in sessions_store:
        raise KeyError(f"Session '{session_id}' not found")

    return sessions_store[session_id]


def get_chat_history(session_id: str) -> list[dict]:
    session = get_session(session_id)
    history = session.history

    return [
        {"role": message.role.value.lower(), "content": message.content}
        for message in history
    ]
