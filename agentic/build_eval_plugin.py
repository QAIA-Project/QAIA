#!/usr/bin/env python3
"""Assemble the plugin `claude plugin eval` measures: skills, cases, and the agents.

Usage: build_eval_plugin.py <empty output folder>
An agent case gets the agent's own instructions in the main session, and the agents stay plugin
subagents so that `qa-lead` can delegate. Both arms get these instructions: the gap of an agent case
measures the skills alone. To compare an agent with plain Claude, run its case once from a copy
where the loop below is removed, and use the arm without the plugin.
"""
import pathlib
import shutil
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent


def main(out):
    out = pathlib.Path(out)
    for name in (".claude-plugin", "skills", "agents", "evals", "triggers"):
        shutil.copytree(HERE / name, out / name, ignore=shutil.ignore_patterns("results"))
    for path in sorted((out / "agents").glob("*.md")):
        prompt = path.read_text().split("---\n", 2)[2].lstrip("\n")
        # `claude plugin eval` ends the front matter at the first `---`, even inside a table.
        prompt = prompt.replace("---", "-")
        for case in sorted((out / "evals").glob("agent-" + path.stem + "*/prompt.md")):
            _, front, body = case.read_text().split("---\n", 2)
            data = yaml.safe_load(front)
            data["append_system_prompt"] = prompt
            case.write_text("---\n%s---\n%s" % (yaml.safe_dump(data, sort_keys=False), body))


if __name__ == "__main__":
    main(sys.argv[1])
