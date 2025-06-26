from enum import Enum
from pydantic import BaseModel, Field
import time


class Role(str, Enum):
    ASSISTANT = "assistant"
    USER = "user"


class Message(BaseModel):
    role: Role
    content: str
    timestamp: float = Field(default_factory=lambda: time.time())
