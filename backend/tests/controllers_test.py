import pytest
from controllers.chat_controller import (
    create_session,
    add_message,
    clear_history,
    get_session,
    get_chat_history,
    sessions_store
)
from models import Role


def test_create_session():
    session_id = create_session()
    assert session_id in sessions_store
    assert sessions_store[session_id].id == session_id


def test_add_message():
    session_id = create_session()
    add_message(session_id, Role.USER, "Hello!")
    session = get_session(session_id)
    assert len(session.history) == 1
    assert session.history[0].content == "Hello!"
    assert session.history[0].role == Role.USER


def test_add_message_with_string_role():
    session_id = create_session()
    add_message(session_id, "user", "Hi there")
    session = get_session(session_id)
    assert len(session.history) == 1
    assert session.history[0].content == "Hi there"
    assert session.history[0].role == Role.USER


def test_add_message_invalid_role():
    session_id = create_session()
    with pytest.raises(ValueError) as exc_info:
        add_message(session_id, "invalid_role", "Message")
    assert "Invalid role" in str(exc_info.value)


def test_clear_history():
    session_id = create_session()
    add_message(session_id, Role.USER, "Hello!")
    clear_history(session_id)
    session = get_session(session_id)
    assert session.history == []


def test_get_session_valid():
    session_id = create_session()
    session = get_session(session_id)
    assert session.id == session_id

def test_get_session_invalid():
    with pytest.raises(KeyError) as exc_info:
        get_session("nonexistent-id")
    assert "Session 'nonexistent-id' not found" in str(exc_info.value)


def test_get_chat_history():
    session_id = create_session()
    add_message(session_id, Role.USER, "Hi")
    add_message(session_id, Role.ASSISTANT, "Hello, how can I help?")
    history = get_chat_history(session_id)
    assert history == [
        {"role": "user", "content": "Hi"},
        {"role": "assistant", "content": "Hello, how can I help?"},
    ]
