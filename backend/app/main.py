from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
from typing import Optional

from fastapi.concurrency import run_in_threadpool
from langchain_core.messages import HumanMessage

from app.agent import onco_agent

app = FastAPI(title="OncoVerity API")

# goal: to prove to the browser that the backend trusts the frontend
app.add_middleware(
  CORSMiddleware,
  allow_origins=["*"], # allow anyone
  allow_credentials=True, # allows browser to send cookies or auth headers
  allow_methods=["*"],  # allow GET,POST,PUT,DELETE,OPTIONS
  allow_headers=["*"] # allow for e.g. application/json header
)


class ChatRequest(BaseModel):
  message: str
  user_id: Optional[str] = "guest"

# data contract => formal agreement between BE and FE, no matter what happens inside AI
class ChatResponse(BaseModel):
  reply: str
  status: str
  sources: list[str] = []


# endpoint, the bridge the FE will call

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
  """
  Thin adapter between FastAPI and the LangGraph agent.

  Today this is stateless: each request becomes a new one-message turn.
  Conversation history will come later when sender/user state is added.
  """
  print(f"Received message from {request.user_id}: {request.message}")

  # LangGraph agents have synchronous .invoke(), so run them off FastAPI's
  # event loop to avoid blocking other requests.
  result = await run_in_threadpool(
    onco_agent.invoke,
    {"messages": [HumanMessage(content=request.message)]},
  )

  messages = result.get("messages", [])
  last_message = messages[-1] if messages else None

  reply = getattr(last_message, "content", "")
  if not isinstance(reply, str):
    reply = str(reply)

  return ChatResponse(
    reply=reply or "The agent returned an empty response.",
    status="success",
    sources=["OncoVerity Agent"],
  )

# Serve the cohesive frontend from the same FastAPI process.
# This is the integration used by the combined Docker image.
frontend_dir = Path(__file__).resolve().parents[2] / "frontend"
app.mount(
  "/",
  StaticFiles(directory=str(frontend_dir), html=True),
  name="frontend",
)


