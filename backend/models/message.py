"""This module defines data models and enums for chat message representation."""

__copyright__ = "Copyright 2025, Ignat Mamedov"
__author__ = "Ignat Mamedov"
__email__ = "studentignat@gmail.com"


import time

from enum import Enum
from pydantic import BaseModel, Field


class Role(str, Enum):
    """Enumeration of possible roles in a chat."""

    ASSISTANT = "assistant"
    USER = "user"


class Message(BaseModel):
    """Represents a single chat message.

    :param role: The role of the message sender (e.g., user or assistant)
    :type role: Role
    :param content: The textual content of the message
    :type content: str
    :param timestamp: Unix timestamp indicating when the message was created.
    :type timestamp: float, optional
    """

    role: Role
    content: str
    timestamp: float = Field(default_factory=lambda: time.time())
