"""This module defines the chat session model with unique ID and message history."""

__copyright__ = "Copyright 2025, Ignat Mamedov"
__author__ = "Ignat Mamedov"
__email__ = "studentignat@gmail.com"


import uuid

from pydantic import BaseModel, Field
from typing import List

from .message import Message


class Session(BaseModel):
    """Represents a chat session containing a unique ID and message history.

    :param id: Unique identifier for the session, automatically generated as a UUID
    :type id: str
    :param history: List of messages exchanged during the session
    :type history: List[Message]
    """

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    history: List[Message] = Field(default_factory=list)
