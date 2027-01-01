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
  agentic)
    # Reponses en texte seul : aucun droit au-dela de la lecture.
    plugin="$(mktemp -d)/qaia-agentic"
    python3 agentic/build_eval_plugin.py "$plugin"
    grants=() ;;
  *) echo "SUITE inconnue : $SUITE" >&2; exit 1 ;;
esac
ablation=with-without
[ "${BASELINE:-true}" = true ] || ablation=none

# Un passage a la fois : le plafond est verifie avant chaque passage, donc le depassement
# possible est celui d'un seul passage.
measure() { # dossier-de-sortie [options]
  local dest="$1"
  shift
  mkdir -p "$dest"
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
    --output-dir "$dest" \
    --json "$dest/results.json" \
    "$@" \
    ${grants[@]+--allow-tools "${grants[@]}"}
}

code=0
if [ "$SUITE" = agentic ]; then
  # Un lancement par element, donc un plafond par element.
  mapfile -t cases < <(cd "$plugin/evals" && printf '%s\n' * | LC_ALL=C sort)
  index=0
  for name in "${cases[@]}"; do
    index=$((index + 1))
    if [ -n "${ONLY:-}" ]; then
      [[ " $ONLY " == *" $name "* ]] || continue
    else
      (( index % ${SHARDS:-1} == ${SHARD:-0} )) || continue
    fi
    echo "== $name"
    measure "$out/$name" --case "$name" || code=$?
  done
else
  measure "$out" || code=$?
fi

# Les resultats portent les transcriptions et deviennent un artefact public, que GitHub ne masque
# pas (il ne masque que les journaux). Une cle dedans : rien n'est publie.
if [ -n "${ANTHROPIC_API_KEY:-}" ] && grep -rqF -- "$ANTHROPIC_API_KEY" "$out"; then
  rm -rf "$out"
  echo "::error::La cle API figure dans les resultats : rien n'est publie. Revoquer la cle." >&2
  exit 1
fi
exit "$code"
