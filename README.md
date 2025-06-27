# Sherpa Chatbot

A full‑stack demo chatbot (React + FastAPI) powered by OpenAI.\
Try it instantly → [**https://sherpachatbot-frontend.onrender.com**](https://sherpachatbot-frontend.onrender.com/) (Please wait little bit)

![pic1.png](doc/pic1.png)

## Quick Start

| Path                | What you do                                                                   | Need to install         |
| ------------------- | ----------------------------------------------------------------------------- | ----------------------- |
| **1. Online demo**  | Open the URL above—nothing else to set up.                                    | Browser                 |
| **2. Local Docker** | 1. Create `.env` and fill the vars below.<br>2. Run `docker-compose up --build`. | Docker & Docker Compose |

### Required env vars (`.env` or host ENV)

```bash
VITE_API_BASE   # e.g. http://localhost:8000/api
JWT_SECRET      # any strong secret for signing tokens
OPENAI_API_KEY  # your personal OpenAI key (used instead of Azure for now)
```

## API Reference

| Endpoint          | Method | Auth   | Body / Notes                                               |
| ----------------- | ------ | ------ | ---------------------------------------------------------- |
| `/api/auth/`      | POST   | –      | Returns JWT token.                                         |
| `/api/chat/query` | POST   | Bearer | `{ "question": "..." }` – returns LLM answer with context. |
| `/api/chat/clear` | POST   | Bearer | Clears the current chat session.                           |

This trio replaces the single `/query` route so the server can track individual users and forward the right context to the LLM.

## Architecture

- **Frontend** Vite + React, deployed on Render.
- **Backend** Python 3.11 + FastAPI, stateless JWT auth.
- **LLM** Uses standard OpenAI completions because the Azure endpoint version was unspecified.

## Request Flow

![pic3.png](doc/pic3.png)

### Authentication (`POST /auth`)

- The client calls **AuthRoute**.
- `create_session()` instantiates a new **Session**; `JWTUtils.create_token()` wraps its ID in a JWT.
- The route returns a **TokenResponse** containing both the token and the session ID.

### Querying the assistant (`POST /query`)

1. The request first passes through **SessionCheck** middleware, which extracts and verifies the JWT with `JWTUtils.decode_token()`.
2. If valid, **Chat** forwards control to **ChatController**:
   - The user question is appended to the **Session** as a new **Message** (`role = user`).
   - Full chat history is sent to the OpenAI API; the assistant’s reply is returned.
   - That reply is stored as another **Message** (`role = assistant`).
3. **Chat** returns a **QueryResponse** containing the assistant’s answer and the session ID.

### Clearing chat (`POST /clear`)

- After JWT validation, **ChatController** simply removes all **Message** objects from the current Session’s history.

> This flow secures every request with JWT, preserves conversation context in memory, and keeps the endpoints minimal—only `/auth`, `/query`, and `/clear`.

## CI / CD

GitLab pipeline:

```yaml
stages:
  - lint_and_test
  - publish
```
![pic2.png](doc/pic2.png)


## Roadmap / Potential Improvements

1. Add a database and full user accounts (backend already structured for any ORM).
2. Switch from personal OpenAI key to Azure OpenAI once the `api-version` is known.

