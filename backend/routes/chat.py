import os

from dotenv import load_dotenv
from fastapi import FastAPI, Body, Request, status
from openai import OpenAI

from controllers.chat_controller import add_message, get_chat_history, clear_history
from errors.response import create_response_error, register_error_handlers
from middleware import SessionCheck
from models import Role
from schemas import QueryResponse

load_dotenv()

chat = FastAPI()
chat.add_middleware(SessionCheck)
register_error_handlers(chat)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


@chat.post("/query", response_model=QueryResponse)
async def query(request: Request, question: str = Body(..., embed=True)):
    session_id = request.state.jwt_payload.get("session_id")
    question = question.strip()
    if not question:
        return {"answer": "Please ask a question!", "session_id": session_id}

    add_message(session_id, Role.USER, question)
    history = get_chat_history(session_id)

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=history,
            temperature=0.7,
        )
        answer: str = response.choices[0].message.content.strip()
        add_message(session_id, Role.ASSISTANT, answer)

        return {"answer": answer, "session_id": session_id}

    except Exception as e:
        return {"error": str(e)}


@chat.post("/clear", status_code=status.HTTP_204_NO_CONTENT)
async def clear(request: Request) -> None:
    session_id = request.state.jwt_payload.get("session_id")

    try:
        clear_history(session_id)
    except KeyError:
        create_response_error(404, "Session not found")
    return

