from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from runtime.catalog import AgentCatalog
from runtime.orchestrator import MultiAgentOrchestrator
from runtime.router import SUPPORTED_PROVIDERS

load_dotenv()
app = FastAPI(title="Open Agent Hub", version="1.0.0")
catalog = AgentCatalog()
orchestrator = MultiAgentOrchestrator(catalog=catalog)

class ChatRequest(BaseModel):
    room_id: str = "general"
    message: str
    default_agent: str = "principal-architect"
    model: Optional[str] = None

class NoteRequest(BaseModel):
    room_id: str = "general"
    key: str
    value: str

@app.get("/", response_class=HTMLResponse)
def home():
    return (Path(__file__).parent / "ui" / "index.html").read_text(encoding="utf-8")

@app.get("/api/agents")
def list_agents(category: Optional[str] = None, q: Optional[str] = None):
    return {
        "total": catalog.count,
        "categories": catalog.categories,
        "providers": SUPPORTED_PROVIDERS,
        "agents": catalog.list_agents(category=category, query=q),
    }

@app.get("/api/agents/{slug}")
def get_agent(slug: str):
    agent = catalog.get_agent(slug)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent

@app.post("/api/chat")
def chat(req: ChatRequest):
    replies = orchestrator.chat(req.room_id, req.message, default_agent=req.default_agent, model_override=req.model)
    return {"room_id": req.room_id, "replies": replies}

@app.get("/api/rooms/{room_id}/history")
def room_history(room_id: str):
    return {"room_id": room_id, "messages": orchestrator.memory.get_history(room_id, limit=50)}

@app.post("/api/memory")
def save_memory(req: NoteRequest):
    orchestrator.memory.save_note(req.room_id, req.key, req.value)
    return {"status": "saved"}
