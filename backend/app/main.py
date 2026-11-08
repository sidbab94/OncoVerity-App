from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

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
  placeholder endpoint -> basically where the langgraph-agent will live
  """
  print(f"Received message from {request.user_id}: {request.message}")
  return ChatResponse(
    reply=f"Hello! I received your message: '{request.message}'. The OncoVerity backend is online and ready for the agent brain.",
    status="success",
    sources=["System Status"]
  )

@app.get("/")
async def root():
  return {"status": "online", "project": "OncoVerity"}


