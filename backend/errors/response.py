"""This module provides error handling utilities for the FastAPI application."""

__copyright__ = "Copyright 2025, Ignat Mamedov"
__author__ = "Ignat Mamedov"
__email__ = "studentignat@gmail.com"


from fastapi import Request, FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse


def create_response_error(code: int, message: str) -> JSONResponse:
    """Create a standardized JSON error response.

    :param code: HTTP status code
    :type code: int
    :param message: Error message to include in the response
    :type message: str
    :return: JSONResponse with the specified status code and message
    :rtype: JSONResponse
    """
    return JSONResponse(status_code=code, content={"code": code, "message": message})


def register_error_handlers(app: FastAPI) -> None:
    """Register global error handlers for the FastAPI application.

    :param app: The FastAPI application instance
    :type app: FastAPI
    """
    @app.exception_handler(RequestValidationError)
    async def _validation_error_handler(request: Request, exc: RequestValidationError):
        """Handle validation errors and return a formatted error response."""
        first = exc.errors()[0]
        code, message = normalize_validation_error(first)
        return create_response_error(code, message)


def normalize_validation_error(err: dict[str, object]) -> tuple[int, str]:
    """Normalize a FastAPI validation error into an HTTP code and user-friendly message.

    :param err: A single error dictionary from FastAPI's validation exception
    :type err: dict[str, object]
    :return: A tuple containing HTTP status code and formatted error message
    :rtype: tuple[int, str]
    """
    err_type: str = err.get("type", "unknown")  # type: ignore[assignment]
    message: str = err.get("msg", "Validation error")  # type: ignore[assignment]
    loc = err.get("loc", [])

    def _field() -> str:
        """Construct a dot-delimited string representing the field path."""
        path = loc[1:] if len(loc) > 1 else loc
        return ".".join(map(str, path)) or "body"

    if err_type == "json_invalid":
        ctx = err.get("ctx", {})
        detail = ctx.get("error", message) if isinstance(ctx, dict) else message
        return 400, f"Malformed JSON: {detail}"
    if err_type == "string_type":
        return 422, f"Field '{_field()}' must be a string"
    if err_type == "missing":
        return 422, f"Missing required field '{_field()}'"

    return 422, message
