import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from errors.response import create_response_error, register_error_handlers, normalize_validation_error


def test_create_response_error():
    response = create_response_error(400, "Bad Request")
    assert response.status_code == 400
    assert response.body == b'{"code":400,"message":"Bad Request"}'


@pytest.mark.parametrize(
    "error_input, expected_output",
    [
        (
                {"type": "json_invalid", "msg": "Invalid JSON", "ctx": {"error": "Expecting value"}, "loc": ("body",)},
                (400, "Malformed JSON: Expecting value"),
        ),
        (
                {"type": "string_type", "msg": "value is not a string", "loc": ("body", "name")},
                (422, "Field 'name' must be a string"),
        ),
        (
                {"type": "missing", "msg": "field required", "loc": ("body", "email")},
                (422, "Missing required field 'email'"),
        ),
        (
                {"type": "other_type", "msg": "Some other error", "loc": ("query", "id")},
                (422, "Some other error"),
        ),
        (
                {"type": "missing", "msg": "field required", "loc": ()},
                (422, "Missing required field 'body'"),
        ),
    ],
)
def test_normalize_validation_error(error_input, expected_output):
    assert normalize_validation_error(error_input) == expected_output


def test_register_error_handlers_integration():
    app = FastAPI()
    register_error_handlers(app)

    @app.post("/api/chat/query")
    def test_endpoint(payload: dict[str, str]):
        return {"ok": True}

    client = TestClient(app)
    response = client.post("/api/chat/query", json={"value": 123})
    assert response.status_code == 422
    assert "code" in response.json()
    assert "message" in response.json()
