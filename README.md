# Open Agent Hub

An open-source, clean-room **Multi-Agent Registry, Multi-LLM Orchestrator, Shared Memory Engine, and Web Chat Studio** with **190+ specialized AI agent definitions** organized across 12 professional domains.

## Features
- **190+ Ready-to-Use Specialist Agents** (`registry/<category>/<slug>/agent.yaml` + `SKILL.md`) covering Engineering, AI/Data, Product/Design, Marketing/Growth, Content/Video, Sales/RevOps, Finance/Legal, Security/QA, Game/XR Dev, Operations/HR, Research/Strategy, and Personal Productivity.
- **Multi-LLM Support Out of the Box:** Plug in **Google Gemini**, **OpenAI**, **Anthropic Claude**, **OpenRouter**, or **local Ollama** via standard `.env` keys (`LiteLLM`).
- **Multi-Agent Group Chat (`@mentions`):** Mention one or multiple agents in the same conversation (`@principal-architect @security-architect review this design`) and let them collaborate with shared context.
- **Shared Living Memory (SQLite):** Persistent cross-agent workspace memory so agents remember project decisions, preferences, and facts without re-explaining.
- **Portable `SKILL.md` Export:** Every agent ships with a universal Markdown skill file compatible with Claude, Gemini, Cursor, Antigravity, and MCP workflows.

## Quick Start
```bash
git clone https://github.com/<your-username>/open-agent-hub.git
cd open-agent-hub
pip install -r requirements.txt
cp .env.example .env   # Add GEMINI_API_KEY, OPENAI_API_KEY, ANTHROPIC_API_KEY, or Ollama

# Option 1: Launch Web Studio (Search 190+ Agents + Group Chat)
uvicorn server:app --host 0.0.0.0 --port 8000

# Option 2: Use the CLI
python cli.py list
python cli.py search "security"
python cli.py show principal-architect
python cli.py chat principal-architect "Design a scalable multi-tenant SaaS API"
```

## Repository Structure
```text
open-agent-hub/
├── registry/               # 190+ categorized agents (agent.yaml + SKILL.md + index.json)
├── runtime/
│   ├── catalog.py          # Registry loader, search & category filters
│   ├── memory.py           # Persistent SQLite shared living memory
│   ├── router.py           # Multi-LLM provider router (Gemini/OpenAI/Claude/OpenRouter/Ollama)
│   └── orchestrator.py     # Single-agent & @mention multi-agent group chat engine
├── ui/index.html           # Dark-mode Web Studio (search, chat, @mentions, SKILL.md export)
├── server.py               # FastAPI backend + REST/OpenAI-compatible endpoints
├── cli.py                  # Interactive CLI
└── tests/                  # Automated pytest suite
```

## License
MIT License — free to use, fork, customize, and share.
