import jwt
import pytest

from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.requests import Request

from middleware import SessionCheck


@pytest.fixture
def app(monkeypatch):
    """Create a test FastAPI app with the `SessionCheck` middleware applied.

    :param monkeypatch: Pytest fixture for dynamic patching
    :type monkeypatch: _pytest.monkeypatch.MonkeyPatch
    :return: A FastAPI application instance with a protected route
    :rtype: FastAPI
    """
    def mock_decode_token(token: str):
        if token == "valid.token":
            return {"user_id": "123"}
        else:
            raise jwt.PyJWTError("Invalid token")

    monkeypatch.setattr("middleware.session_check.decode_token", mock_decode_token)

    app = FastAPI()
    app.add_middleware(SessionCheck)

    @app.get("/protected")
    async def protected(request: Request):
        return {"user": request.state.jwt_payload}

    return app


def test_missing_authorization_header(app):
    """Test request with no Authorization header returns 401."""
    client = TestClient(app)
    response = client.get("/protected")
    assert response.status_code == 401
    assert response.json() == {"code": 401, "message": "Missing Bearer token"}


def test_wrong_authorization_format(app):
    """Test request with wrong token format returns 401."""
    client = TestClient(app)
    response = client.get("/protected", headers={"Authorization": "Token abc"})
    assert response.status_code == 401
    assert response.json() == {"code": 401, "message": "Missing Bearer token"}


def test_invalid_token(app):
    """Test request with an invalid token returns 401."""
    client = TestClient(app)
    response = client.get("/protected", headers={"Authorization": "Bearer invalid.token"})
    assert response.status_code == 401
    assert response.json() == {"code": 401, "message": "Invalid or expired token"}


def test_valid_token(app):
    """Test request with a valid token returns 200 and includes payload."""
    client = TestClient(app)
    response = client.get("/protected", headers={"Authorization": "Bearer valid.token"})
    assert response.status_code == 200
    assert response.json() == {"user": {"user_id": "123"}}
