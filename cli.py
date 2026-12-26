#!/usr/bin/env python3
import argparse, sys
from runtime.catalog import AgentCatalog
from runtime.orchestrator import MultiAgentOrchestrator

def main():
    p = argparse.ArgumentParser(prog="open-agent-hub", description="Open-source Multi-Agent Registry & Multi-LLM CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List available agents")
    p_list.add_argument("--category", default="all")

    p_search = sub.add_parser("search", help="Search agents by keyword")
    p_search.add_argument("query")

    p_show = sub.add_parser("show", help="Print an agent's SKILL.md")
    p_show.add_argument("slug")

    p_chat = sub.add_parser("chat", help="Send a prompt to one or more @mentioned agents")
    p_chat.add_argument("slug", help="Default agent slug")
    p_chat.add_argument("prompt", help="Message (supports @agent-slug mentions)")
    p_chat.add_argument("--room", default="cli-default")
    p_chat.add_argument("--model", default=None)

    args = p.parse_args()
    cat = AgentCatalog()

    if args.cmd == "list":
        agents = cat.list_agents(category=args.category)
        print(f"Showing {len(agents)} agents (categories: {', '.join(cat.categories)}):\n")
        for a in agents:
            print(f"  @{a['slug']:38s} [{a['category']}] - {a['description'][:72]}")
    elif args.cmd == "search":
        agents = cat.list_agents(query=args.query)
        print(f"Found {len(agents)} matching '{args.query}':\n")
        for a in agents:
            print(f"  @{a['slug']:38s} [{a['category']}] - {a['description']}")
    elif args.cmd == "show":
        a = cat.get_agent(args.slug)
        if not a:
            sys.exit(f"Agent not found: {args.slug}")
        print(a["skill_md"])
    elif args.cmd == "chat":
        orch = MultiAgentOrchestrator(catalog=cat)
        for r in orch.chat(args.room, args.prompt, default_agent=args.slug, model_override=args.model):
            print(f"\n=== @{r['agent']} ({r['name']}) ===\n{r['content']}\n")

if __name__ == "__main__":
    main()
