import re
from typing import List, Dict, Optional
from runtime.catalog import AgentCatalog
from runtime.memory import LivingMemory
from runtime.router import complete

class MultiAgentOrchestrator:
    def __init__(self, catalog: Optional[AgentCatalog] = None, memory: Optional[LivingMemory] = None):
        self.catalog = catalog or AgentCatalog()
        self.memory = memory or LivingMemory()

    def extract_mentions(self, text: str) -> List[str]:
        slugs = re.findall(r"@([a-z0-9-]+)", text.lower())
        return [s for s in dict.fromkeys(slugs) if self.catalog.get_agent(s)]

    def chat(self, room_id: str, user_message: str, default_agent: str = "principal-architect",
             model_override: Optional[str] = None) -> List[Dict]:
        self.memory.add_message(room_id, "user", "user", user_message)
        targets = self.extract_mentions(user_message) or [default_agent]
        notes = self.memory.get_notes(room_id)
        notes_block = "\n".join(f"- {n['key']}: {n['value']}" for n in notes) if notes else "None yet."
        history = self.memory.get_history(room_id, limit=12)

        replies = []
        for slug in targets:
            agent = self.catalog.get_agent(slug)
            if not agent:
                continue
            sys_prompt = (
                f"{agent['skill_md']}\n\n"
                f"## Shared Workspace Memory\n{notes_block}\n"
                f"Collaborate concisely with the user and any other @mentioned agents."
            )
            msgs = [{"role": "system", "content": sys_prompt}]
            for h in history:
                role = "user" if h["role"] == "user" else "assistant"
                prefix = "" if role == "user" else f"[{h['sender']}]: "
                msgs.append({"role": role, "content": prefix + h["content"]})

            answer = complete(msgs, model=model_override or agent.get("default_model"),
                              temperature=agent.get("temperature", 0.4))
            self.memory.add_message(room_id, slug, "assistant", answer)
            replies.append({"agent": slug, "name": agent["name"], "content": answer})
            history.append({"sender": slug, "role": "assistant", "content": answer})
        return replies
