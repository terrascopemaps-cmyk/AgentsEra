import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from runtime.catalog import AgentCatalog
from runtime.memory import LivingMemory
from runtime.orchestrator import MultiAgentOrchestrator
import server

def test_catalog_has_all_agents():
    cat = AgentCatalog()
    assert cat.count >= 200
    assert len(cat.categories) == 12
    assert len(cat.list_agents(query="security")) >= 5
    a = cat.get_agent("principal-architect")
    assert a is not None and "# Principal Architect" in a["skill_md"]

def test_multi_mention_extraction_and_memory(tmp_path):
    mem = LivingMemory(db_path=str(tmp_path / "test.db"))
    orch = MultiAgentOrchestrator(memory=mem)
    mentions = orch.extract_mentions("Hey @principal-architect and @security-architect review @nonexistent")
    assert mentions == ["principal-architect", "security-architect"]
    mem.save_note("r1", "stack", "FastAPI + Gemini")
    assert mem.get_notes("r1")[0]["value"] == "FastAPI + Gemini"

def test_fastapi_endpoints():
    client = TestClient(server.app)
    r = client.get("/")
    assert r.status_code == 200 and "Open Agent Hub" in r.text
    r = client.get("/api/agents?q=video")
    assert r.status_code == 200 and len(r.json()["agents"]) >= 3
    r = client.get("/api/agents/principal-architect")
    assert r.status_code == 200 and r.json()["slug"] == "principal-architect"
