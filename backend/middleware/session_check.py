"""This module defines a FastAPI middleware for validating JWT Bearer tokens."""

__copyright__ = "Copyright 2025, Ignat Mamedov"
__author__ = "Ignat Mamedov"
__email__ = "studentignat@gmail.com"


import jwt

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from errors.response import create_response_error

from utils import decode_token


class SessionCheck(BaseHTTPMiddleware):
    """Middleware for checking the presence and validity of a JWT Bearer token."""

    async def dispatch(self, request: Request, call_next):
        """Intercept the request to validate the JWT token.

        :param request: The incoming HTTP request
        :type request: Request
        :param call_next: The next request handler in the middleware chain
        :type call_next: Callable
        :return: JSON error response if token is invalid, or the next handler's response
        :rtype: Response
        """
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
