from fastapi import APIRouter

from controllers.chat_controller import create_session
from utils import create_token
from schemas import TokenResponse

auth = APIRouter()


@auth.post("/", response_model=TokenResponse)
async def issue_token():
    session_id = create_session()
    token = create_token(session_id)
    return {"token": token, "session_id": session_id}
