#!/usr/bin/env python3
"""Write the Claude Code agents in agents/ from the kagent templates, the single source.

Usage: build_agents.py [--check]
"""
import pathlib
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent


def render(path):
    spec = next(d for d in yaml.safe_load_all(path.read_text()) if d["kind"] == "AgentTemplate")["spec"]
    head = yaml.safe_dump({"name": path.stem, "description": spec["description"]}, sort_keys=False, width=1000)
    return "---\n%s---\n\n%s" % (head, spec["systemPrompt"])


def main(check):
    wanted = {p.stem + ".md": render(p) for p in sorted((HERE / "kagent").glob("*.yaml"))}
    out = HERE / "agents"
    if check:
        found = {p.name: p.read_text() for p in out.glob("*.md")}
        if found != wanted:
            sys.exit("agentic/agents is out of date: run python agentic/build_agents.py")
        print("agentic/agents: %d agents in sync with kagent/" % len(wanted))
        return
    out.mkdir(exist_ok=True)
    for name, text in wanted.items():
        (out / name).write_text(text)


if __name__ == "__main__":
    main("--check" in sys.argv[1:])
