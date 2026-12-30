#!/usr/bin/env python3
"""Lit sur stdin la reponse de `GET /actions/runs?head_sha=...` et rend une ligne :

    unreadable | none | pending <n> | success <n> | failure <nom : conclusion (url)> ; ...

Tous les runs du commit comptent. Le hook lisait le premier seulement, donc un push qui lancait la
CI et la publication du site restait silencieux quand le second des deux echouait (#179).
"""
import json
import sys

# Un run remplace par un push plus recent est « cancelled » : ce n'est pas un vert.
GREEN = ("success", "skipped", "neutral")


def verdict(payload):
    if not isinstance(payload.get("workflow_runs"), list):
        return "unreadable"         # jeton refuse, quota : pas la meme chose que « aucun run »
    latest = {}
    for run in payload["workflow_runs"]:
        # Un meme workflow peut tourner deux fois sur le commit (push et pull_request).
        key = (run.get("workflow_id"), run.get("event"))
        if key not in latest or run["id"] > latest[key]["id"]:
            latest[key] = run
    runs = list(latest.values())
    if not runs:
        return "none"
    red = [r for r in runs if r.get("status") == "completed" and r.get("conclusion") not in GREEN]
    if red:
        return "failure " + " ; ".join(
            "%s : %s (%s)" % (r.get("name"), r.get("conclusion"), r.get("html_url")) for r in red)
    waiting = [r for r in runs if r.get("status") != "completed"]
    return "pending %d" % len(waiting) if waiting else "success %d" % len(runs)


if __name__ == "__main__":
    try:
        print(verdict(json.load(sys.stdin)))
    except (ValueError, AttributeError, KeyError, TypeError):
        print("unreadable")
