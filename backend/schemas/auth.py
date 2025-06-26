"""This module defines the response schema for issuing authentication tokens."""

__copyright__ = "Copyright 2025, Ignat Mamedov"
__author__ = "Ignat Mamedov"
__email__ = "studentignat@gmail.com"


from pydantic import BaseModel


class TokenResponse(BaseModel):
    """Schema for the authentication token response."""

    token: str
    session_id: str
