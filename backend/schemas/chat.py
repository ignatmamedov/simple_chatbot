"""This module defines the response schema for chatbot query results."""

__copyright__ = "Copyright 2025, Ignat Mamedov"
__author__ = "Ignat Mamedov"
__email__ = "studentignat@gmail.com"


from pydantic import BaseModel


class QueryResponse(BaseModel):
    """Schema for the chatbot's response to a user query."""

    answer: str
    session_id: str
