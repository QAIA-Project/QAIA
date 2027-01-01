#!/usr/bin/env python3
"""Assemble the plugin `claude plugin eval` measures: skills, cases, and one agent per kagent template.

Usage: build_eval_plugin.py <empty output folder>
kagent cannot run here. An agent case gets the template's system prompt in the main session, and the
templates become plugin subagents so that `qa-lead` can delegate. This measures the instructions in
Claude Code, not kagent.
"""
import pathlib
import shutil
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent


def main(out):
    out = pathlib.Path(out)
    for name in (".claude-plugin", "skills", "evals"):
        shutil.copytree(HERE / name, out / name, ignore=shutil.ignore_patterns("results"))
    (out / "agents").mkdir()
    for path in sorted((HERE / "kagent").glob("*.yaml")):
        spec = next(d for d in yaml.safe_load_all(path.read_text()) if d["kind"] == "AgentTemplate")["spec"]
        name, prompt = path.stem, spec["systemPrompt"]
        head = yaml.safe_dump({"name": name, "description": spec["description"]}, sort_keys=False)
        (out / "agents" / (name + ".md")).write_text("---\n%s---\n\n%s" % (head, prompt))
        case = out / "evals" / ("agent-" + name) / "prompt.md"
        _, front, body = case.read_text().split("---\n", 2)
        data = yaml.safe_load(front)
        data["append_system_prompt"] = prompt
        case.write_text("---\n%s---\n%s" % (yaml.safe_dump(data, sort_keys=False), body))


if __name__ == "__main__":
    main(sys.argv[1])
