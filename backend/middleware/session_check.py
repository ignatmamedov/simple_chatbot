import jwt

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from errors.response import create_response_error

from utils import decode_token


class SessionCheck(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        auth_header: str = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return create_response_error(401, "Missing Bearer token")

        token = auth_header.removeprefix("Bearer ").strip()
        try:
            payload = decode_token(token)
        except jwt.PyJWTError:
            return create_response_error(401, "Invalid or expired token")

        request.state.jwt_payload = payload
        return await call_next(request)
