#!/usr/bin/env bash
# Mesure une skill avec `claude plugin eval`, sous un plafond de depense. Appele par
# `.github/workflows/skill-evals.yml`, utilisable aussi a la main (il faut une cle API, et
# `bubblewrap` et `socat` pour la suite `judge`, qui lance le scoreur).
#
# Usage : SUITE=judge|generate MODEL=... RUNS=n BASELINE=true|false MAX_COST_USD=n \
#         bash .github/scripts/run-skill-evals.sh <dossier-de-sortie>
#
# Code de sortie : celui de `claude plugin eval` (0 seuil tenu, 1 sous le seuil ou erreur,
# 2 plafond atteint ou cle refusee).
set -euo pipefail
out="${1:?dossier de sortie}"
mkdir -p "$out"

# Rien d'autre que ce que la skill demande. Pour `judge`, le chemin exact du scoreur livre, sans joker
# devant : `python *structural_score.py*` laisserait passer n'importe quel code Python, dans un
# job qui detient la cle.
case "${SUITE:?}" in
  judge)
    plugin=plugins/qaia-score
    grants=()
    # Les deux chemins que `SKILL.md` donne : par la racine du plugin, et depuis le dossier de la skill.
    for scorer in "$PWD/$plugin/scripts/structural_score.py" \
                  "$PWD/$plugin/skills/judge/../../scripts/structural_score.py"; do
      for py in python python3; do
        grants+=("Bash($py \"$scorer\" *)" "Bash($py $scorer *)")
      done
    done ;;
  generate)
    plugin=plugins/qaia-core
    grants=(Write Edit) ;;
  *) echo "SUITE inconnue : $SUITE" >&2; exit 1 ;;
esac
ablation=with-without
[ "${BASELINE:-true}" = true ] || ablation=none

# Un passage a la fois : le plafond est verifie avant chaque passage, donc le depassement
# possible est celui d'un seul passage.
code=0
claude plugin eval "$plugin" \
  --trust-plugin \
  --scaffold \
  --no-publish \
  --concurrency 1 \
  --runs "${RUNS:?}" \
  --model "${MODEL:?}" \
  --judge-model "${JUDGE_MODEL:-claude-haiku-5-5}" \
  --ablation "$ablation" \
  --threshold "${THRESHOLD:-0.8}" \
  --max-cost-usd "${MAX_COST_USD:?}" \
  --output-dir "$out" \
  --json "$out/results.json" \
  --allow-tools "${grants[@]}" || code=$?

# Les resultats portent les transcriptions et deviennent un artefact public, que GitHub ne masque
# pas (il ne masque que les journaux). Une cle dedans : rien n'est publie.
if [ -n "${ANTHROPIC_API_KEY:-}" ] && grep -rqF -- "$ANTHROPIC_API_KEY" "$out"; then
  rm -rf "$out"
  echo "::error::La cle API figure dans les resultats : rien n'est publie. Revoquer la cle." >&2
  exit 1
fi
exit "$code"
