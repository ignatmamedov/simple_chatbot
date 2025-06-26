import jwt
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.requests import Request

from middleware import SessionCheck


@pytest.fixture
def app(monkeypatch):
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
    client = TestClient(app)
    response = client.get("/protected")
    assert response.status_code == 401
    assert response.json() == {"code": 401, "message": "Missing Bearer token"}


def test_wrong_authorization_format(app):
    client = TestClient(app)
    response = client.get("/protected", headers={"Authorization": "Token abc"})
    assert response.status_code == 401
    assert response.json() == {"code": 401, "message": "Missing Bearer token"}


def test_invalid_token(app):
    client = TestClient(app)
    response = client.get("/protected", headers={"Authorization": "Bearer invalid.token"})
    assert response.status_code == 401
    assert response.json() == {"code": 401, "message": "Invalid or expired token"}


def test_valid_token(app):
    client = TestClient(app)
    response = client.get("/protected", headers={"Authorization": "Bearer valid.token"})
    assert response.status_code == 200
    assert response.json() == {"user": {"user_id": "123"}}
