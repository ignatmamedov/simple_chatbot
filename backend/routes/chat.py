"""This module defines the main FastAPI app for handling chatbot interactions."""

__copyright__ = "Copyright 2025, Ignat Mamedov"
__author__ = "Ignat Mamedov"
__email__ = "studentignat@gmail.com"


import os

from openai import AzureOpenAI
from dotenv import load_dotenv
from fastapi import FastAPI, Body, Request, status


from models import Role
from schemas import QueryResponse
from middleware import SessionCheck
from controllers.chat_controller import add_message, get_chat_history, clear_history
from errors.response import create_response_error, register_error_handlers

load_dotenv()

chat = FastAPI()
chat.add_middleware(SessionCheck)
register_error_handlers(chat)
client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    base_url=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2024-10-21",
)


@chat.post("/query", response_model=QueryResponse)
async def query(request: Request, question: str = Body(..., embed=True)):
    """Receive a user's question, get a response from OpenAI, and return the answer.

    :param request: The HTTP request containing session context and JWT payload
    :type request: Request
    :param question: The user's question input
    :type question: str
    :return: A dictionary containing the assistant's answer and the session ID
    :rtype: dict
    """
    session_id = request.state.jwt_payload.get("session_id")
    question = question.strip()
    if not question:
        return {"answer": "Please ask a question!", "session_id": session_id}

    try:
        add_message(session_id, Role.USER, question)
        history = get_chat_history(session_id)
    except KeyError as e:
        return create_response_error(404, str(e))

    try:
        response = client.chat.completions.create(
            model="gpt-3",
            messages=history,
            temperature=0.7,
        )
        answer: str = response.choices[0].message.content.strip()
        add_message(session_id, Role.ASSISTANT, answer)

        return {"answer": answer, "session_id": session_id}

    except Exception as e:
        return {"error": str(e)}


@chat.post("/clear", status_code=status.HTTP_204_NO_CONTENT)
async def clear(request: Request):
    """Clear the chat history for the current session.

    :param request: The HTTP request containing session context
    :type request: Request
    :return: Empty response with HTTP 204 status
    :rtype: None
    """
    session_id = request.state.jwt_payload.get("session_id")

    try:
        clear_history(session_id)
    except KeyError:
        return create_response_error(404, "Session not found")
    return
