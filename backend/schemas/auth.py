from pydantic import BaseModel


class TokenResponse(BaseModel):
    token: str
    session_id: str
