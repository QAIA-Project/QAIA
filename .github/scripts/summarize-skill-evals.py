#!/usr/bin/env python3
"""Resume `results.json` de `claude plugin eval` en Markdown, cout compris.

Usage : python3 .github/scripts/summarize-skill-evals.py <results.json>
"""
import json
import sys


def num(value, form="%.2f"):
    return "-" if value is None else form % value


def main(path):
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    out = ["| Cas | Avec le plugin | Sans | Ecart | Passages | Cout avec | Cout sans |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    errors = []
    for case in data["cases"]:
        agg, arms = case.get("aggregates", {}), case.get("arms", {})
        costs = {}
        for arm in ("with", "without"):
            runs = arms.get(arm) or []
            costs[arm] = sum(r.get("costUsd") or 0 for r in runs) if runs else None
            errors += ["- `%s` (%s) : %s" % (case["name"], arm, r["error"]) for r in runs if r.get("error")]
        out.append("| `%s` | %s | %s | %s | %d | %s | %s |" % (
            case["name"], num(agg.get("score")), num(agg.get("scoreWithout")),
            num(agg.get("delta"), "%+.2f"), sum(len(arms.get(a) or []) for a in ("with", "without")),
            num(costs["with"], "%.2f $"), num(costs["without"], "%.2f $")))
    out += ["", "**Cout total : %.2f $**, au tarif public d'apres les tokens consommes, juges compris. "
            "La facture fait foi dans la console Anthropic." % data["costUsd"],
            "", "Claude Code %s, %d s." % (data["claudeVersion"], data["durationSeconds"])]
    if data.get("partial"):
        out += ["", "**Resultat partiel (`%s`) : a ne comparer a rien.**" % data.get("partialReason")]
    if errors:
        out += ["", "Passages en erreur :", ""] + errors
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
