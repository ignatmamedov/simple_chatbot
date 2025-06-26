import pytest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from errors.response import create_response_error, register_error_handlers, normalize_validation_error


def test_create_response_error():
    """Test that `create_response_error` returns the correct status and JSON body."""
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
    """Test that `normalize_validation_error` correctly maps various error types.

    :param error_input: A dictionary simulating FastAPI validation error details
    :type error_input: dict
    :param expected_output: The expected tuple of (status_code, message)
    :type expected_output: tuple
    """
    assert normalize_validation_error(error_input) == expected_output


def test_register_error_handlers_integration():
    """Integration test for `register_error_handlers` with a real FastAPI app."""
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
