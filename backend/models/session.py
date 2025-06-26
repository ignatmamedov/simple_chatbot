from pydantic import BaseModel, Field
from typing import List
import uuid

from .message import Message


class Session(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    history: List[Message] = Field(default_factory=list)
