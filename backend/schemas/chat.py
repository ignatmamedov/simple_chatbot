from pydantic import BaseModel


class QueryResponse(BaseModel):
    answer: str
    session_id: str
