from enum import Enum
from pydantic import BaseModel, Field
import time


class Role(str, Enum):
    ASSISTANT = "ASSISTANT"
    USER = "USER"


class Message(BaseModel):
    role: Role
    content: str
    timestamp: float = Field(default_factory=lambda: time.time())
