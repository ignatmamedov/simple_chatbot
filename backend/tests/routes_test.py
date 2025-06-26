import sys
import jwt
import pytest
import importlib

from fastapi import FastAPI
from fastapi.testclient import TestClient
from unittest.mock import MagicMock

from routes import auth


chat_module = importlib.import_module("routes.chat")
sys.modules["chat_module"] = chat_module


@pytest.fixture
def token_app():
    """Fixture that provides a test client with the `auth` route registered.

    :return: FastAPI test client for the token issuance route
    :rtype: TestClient
    """
    app = FastAPI()
    app.include_router(auth)
    return TestClient(app)


def test_issue_token(token_app):
    """Test that the token issuance endpoint returns a valid token and session ID."""
    response = token_app.post("/")
    assert response.status_code == 200
    data = response.json()
    assert "token" in data
    assert "session_id" in data
    decoded = jwt.decode(data["token"], options={"verify_signature": False})
    assert decoded["session_id"] == data["session_id"]


@pytest.fixture
def chat_app(monkeypatch):
    """Fixture that sets up a mock chat app with patched dependencies.

    :param monkeypatch: Pytest fixture for monkeypatching
    :type monkeypatch: _pytest.monkeypatch.MonkeyPatch
    :return: FastAPI test client with the chat endpoints loaded
    :rtype: TestClient
    """
    def mock_decode_token(token: str):
        return {"session_id": "mock-session"}

    monkeypatch.setattr("middleware.session_check.decode_token", mock_decode_token)

    mock_openai = MagicMock()
    mock_openai.chat.completions.create.return_value.choices = [
        MagicMock(message=MagicMock(content="Mock answer"))
    ]
    monkeypatch.setattr(chat_module, "client", mock_openai)
    monkeypatch.setattr(chat_module, "add_message", lambda *args, **kwargs: None)
    monkeypatch.setattr(chat_module, "get_chat_history", lambda _: [{"role": "user", "content": "Hello"}])
    monkeypatch.setattr(chat_module, "clear_history", lambda _: None)

    return TestClient(chat_module.chat)


def test_query_valid(chat_app):
    """Test the /query endpoint returns a mock answer with a valid token."""
    headers = {"Authorization": "Bearer valid.token"}
    response = chat_app.post("/query", json={"question": "Hello"}, headers=headers)
    assert response.status_code == 200
    assert response.json() == {"answer": "Mock answer", "session_id": "mock-session"}


def test_query_empty(chat_app):
    """Test the /query endpoint returns fallback response when question is empty."""
    headers = {"Authorization": "Bearer valid.token"}
    response = chat_app.post("/query", json={"question": "   "}, headers=headers)
    assert response.status_code == 200
    assert response.json() == {"answer": "Please ask a question!", "session_id": "mock-session"}


def test_clear_history(chat_app):
    """Test the /clear endpoint returns 204 No Content with valid token."""
    headers = {"Authorization": "Bearer valid.token"}
    response = chat_app.post("/clear", headers=headers)
    assert response.status_code == 204
