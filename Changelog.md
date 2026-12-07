# Changelog

All notable changes to OncoVerity will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] - 2026-12-07

### Added

- FastAPI backend scaffold in `backend/app/main.py`, including CORS and a `/chat` endpoint.
- LangGraph agent in `backend/app/agent.py`:
  - `AgentState` with message history via `add_messages`.
  - A compiled `START -> assistant -> END` graph.
  - `SYSTEM_PROMPT` defining the OncoVerity oncology-only identity.
  - Singleton LLM configuration using `ChatOllama` with `gemma4:31b-cloud`.
- Agent tests:
  - `backend/tests/test_agent.py` covering response, state persistence, and persona behavior.
  - `backend/tests/test_agent_graph.py` covering graph wiring and fake-LLM prompt assertions.
- Basic no-build frontend:
  - `frontend/index.html`
  - `frontend/styles.css`
  - `frontend/app.js`
- Frontend-to-backend request flow using `fetch("http://127.0.0.1:8000/chat")`.
- `docs/big-picture.md` with a simplified UML-like Mermaid component diagram.
- Combined Docker deployment with `Dockerfile` and `.dockerignore`.
- Safe Markdown rendering for assistant responses using `marked` and DOMPurify.
- `/bigpicture` workflow documentation for updating `docs/big-picture.md`.
- Simple GitHub Actions workflow for testing and Docker builds on tag pushes.

### Changed

- `/chat` now calls the LangGraph agent through FastAPI instead of returning a placeholder response.
- Agent responses now pass through `run_in_threadpool` to avoid blocking the FastAPI event loop.
- `pyproject.toml` dependencies now include LangGraph, LangChain, and LangChain Ollama support.
- Persona boundary behavior is defined in `SYSTEM_PROMPT` and asserted by tests.
- Frontend now targets the same-origin `/chat` path.
- FastAPI now serves the frontend through `StaticFiles`.
- Agent LLM initialization now supports `OLLAMA_BASE_URL`.
- Assistant responses are rendered as sanitized Markdown on the client.

### Notes

- The current `/chat` flow is stateless per request; conversation persistence is planned for a later version.
- The graph and frontend are intentionally minimal to support iterative TDD and design updates.