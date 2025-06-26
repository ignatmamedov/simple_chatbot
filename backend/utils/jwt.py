"""This module provides utility functions for creating and decoding JWT tokens."""

__copyright__ = "Copyright 2025, Ignat Mamedov"
__author__ = "Ignat Mamedov"
__email__ = "studentignat@gmail.com"


import os

import jwt
from dotenv import load_dotenv

load_dotenv()
JWT_SECRET = os.getenv("JWT_SECRET")


def create_token(session_id: str) -> str:
    """Create a JWT token containing the given session ID.

    :param session_id: Unique identifier of the session to encode in the token
    :type session_id: str
    :return: Encoded JWT token as a string
    :rtype: str
    """
    return jwt.encode({"session_id": session_id}, JWT_SECRET, algorithm="HS256")


def decode_token(token: str) -> dict:
    """Decode a JWT token and extract its payload.

    :param token: Encoded JWT token
    :type token: str
    :return: Decoded payload as a dictionary
    :rtype: dict
    :raises jwt.PyJWTError: If the token is invalid or expired
    """
    return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
