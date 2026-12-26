import json
from pathlib import Path
from typing import Dict, List, Optional
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
REGISTRY_DIR = REPO_ROOT / "registry"

class AgentCatalog:
    def __init__(self, registry_dir: Path = REGISTRY_DIR):
        self.registry_dir = Path(registry_dir)
        self._index = json.loads((self.registry_dir / "index.json").read_text(encoding="utf-8"))
        self._by_slug: Dict[str, dict] = {a["slug"]: a for a in self._index["agents"]}

    @property
    def count(self) -> int:
        return len(self._by_slug)

    @property
    def categories(self) -> List[str]:
        return self._index["categories"]

    def list_agents(self, category: Optional[str] = None, query: Optional[str] = None) -> List[dict]:
        items = self._index["agents"]
        if category and category != "all":
            items = [a for a in items if a["category"] == category]
        if query:
            q = query.lower().strip()
            items = [
                a for a in items
                if q in a["name"].lower() or q in a["slug"].lower() or q in a["description"].lower() or q in a["category"].lower()
            ]
        return items

    def get_agent(self, slug: str) -> Optional[dict]:
        meta = self._by_slug.get(slug)
        if not meta:
            return None
        adir = REPO_ROOT / meta["path"]
        cfg = yaml.safe_load((adir / "agent.yaml").read_text(encoding="utf-8"))
        skill_md = (adir / "SKILL.md").read_text(encoding="utf-8")
        return {**cfg, "skill_md": skill_md}
