#!/usr/bin/env python3
"""Resume `results.json` de `claude plugin eval` en Markdown, cout compris.

Usage : python3 .github/scripts/summarize-skill-evals.py <results.json>
"""
import json
import sys


def num(value, form="%.2f"):
    return "-" if value is None else form % value


def tally(runs, name):
    """« 2/3 » : passages ou le notateur `name` a reussi."""
    marks = [g.get("passed") for r in runs for g in r.get("graders") or [] if g["name"] == name]
    return "%d/%d" % (sum(map(bool, marks)), len(marks)) if marks else "-"


def failure(case, arm, run):
    """Les notateurs rates d'un passage et la fin de sa reponse, ou None si tout est reussi."""
    graders = run.get("graders") or []
    missed = [g["name"] for g in graders if g.get("scored") and not g.get("passed")]
    if not missed:
        return None
    # Seuls les notateurs `llm` gardent la reponse qu'ils ont lue ; celle du passage est la meme.
    reply = next((str(g["evidence"]) for g in graders if g.get("evidence")), "(reponse non conservee)")
    return "`%s`, %s : %s\n\n~~~~text\n%s\n~~~~" % (case, arm, ", ".join(missed), reply[-1500:].replace("~~~~", "~~~"))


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
    # Repete dans le journal du job : l'artefact n'est pas telechargeable depuis tous les postes.
    out += ["", "| Cas | Notateur | Avec le plugin | Sans |", "|---|---|---:|---:|"]
    failures = []
    for case in data["cases"]:
        arms = [(a, case.get("arms", {}).get(a) or []) for a in ("with", "without")]
        names = sorted({g["name"] for _arm, runs in arms for r in runs for g in r.get("graders") or []})
        out += ["| `%s` | `%s` | %s |" % (case["name"], n, " | ".join(tally(runs, n) for _arm, runs in arms))
                for n in names]
        failures += [f for arm, runs in arms for r in runs for f in [failure(case["name"], arm, r)] if f]
    out += ["", "**Cout total : %.2f $**, au tarif public d'apres les tokens consommes, juges compris. "
            "La facture fait foi dans la console Anthropic." % data["costUsd"],
            "", "Claude Code %s, %d s." % (data["claudeVersion"], data["durationSeconds"])]
    if data.get("partial"):
        out += ["", "**Resultat partiel (`%s`) : a ne comparer a rien.**" % data.get("partialReason")]
    if errors:
        out += ["", "Passages en erreur :", ""] + errors
    if failures:
        out += ["", "<details><summary>Passages imparfaits (fin de chaque reponse)</summary>", "",
                "\n\n".join(failures), "", "</details>"]
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
