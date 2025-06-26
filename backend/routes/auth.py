"""This module defines the authentication route for issuing JWT tokens."""

__copyright__ = "Copyright 2025, Ignat Mamedov"
__author__ = "Ignat Mamedov"
__email__ = "studentignat@gmail.com"


from fastapi import APIRouter

from controllers.chat_controller import create_session
from utils import create_token
from schemas import TokenResponse

auth = APIRouter()


@auth.post("/", response_model=TokenResponse)
async def issue_token():
    """Generate a new session and return an authentication token.

    This endpoint creates a new chat session and issues a corresponding
    JWT token to authorize future requests.

    :return: A dictionary containing the token and session ID
    :rtype: dict
    """
    session_id = create_session()
    token = create_token(session_id)
    return {"token": token, "session_id": session_id}
