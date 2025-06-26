from fastapi import Request, FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse


def create_response_error(code: int, message: str) -> JSONResponse:
    return JSONResponse(status_code=code, content={"code": code, "message": message})


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def _validation_error_handler(request: Request, exc: RequestValidationError):
        first = exc.errors()[0]
        code, message = _normalize_validation_error(first)
        return create_response_error(code, message)


def _normalize_validation_error(err: dict[str, object]) -> tuple[int, str]:
    err_type: str = err.get("type", "unknown")  # type: ignore[assignment]
    message: str = err.get("msg", "Validation error")  # type: ignore[assignment]
    loc = err.get("loc", [])

    def _field() -> str:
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
