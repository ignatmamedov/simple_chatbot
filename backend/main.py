"""This is the main entry point for the chatbot FastAPI application."""

__copyright__ = "Copyright 2025, Ignat Mamedov"
__author__ = "Ignat Mamedov"
__email__ = "studentignat@gmail.com"


import uvicorn
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from routes import auth, chat

app = FastAPI(title="Public API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

api = FastAPI()
api.mount("/auth", auth)
api.mount("/chat", chat)

app.mount("/api", api)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
