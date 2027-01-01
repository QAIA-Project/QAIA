#!/usr/bin/env bash
# Mesure une skill avec `claude plugin eval`, sous un plafond de depense. Appele par
# `.github/workflows/skill-evals.yml`, utilisable aussi a la main (il faut une cle API, et
# `bubblewrap` et `socat` pour la suite `judge`, qui lance le scoreur).
#
# Usage : SUITE=judge|generate|agentic|triggers|compare MODEL=... RUNS=n BASELINE=true|false MAX_COST_USD=n \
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
  triggers)
    # Quelle skill Claude choisit, sans la nommer. Un seul lancement, un seul plafond, pas de juge.
    plugin="$(mktemp -d)/qaia-agentic"
    python3 agentic/build_eval_plugin.py "$plugin"
    grants=() ;;
  compare)
    # Ancien (plugins/) contre nouveau (agentic/) : memes demandes, memes criteres.
    tmp="$(mktemp -d)"
    python3 agentic/build_eval_plugin.py "$tmp/new"
    grants=() ;;
  *) echo "SUITE inconnue : $SUITE" >&2; exit 1 ;;
esac
# agentic et compare ont des criteres fins : un juge plus fort les lit.
case "$SUITE" in agentic|compare) judge=claude-sonnet-5-6 ;; *) judge=claude-haiku-5-5 ;; esac
if [ -n "${ONLY:-}" ]; then
  case "$SUITE" in
    agentic) dir=agentic/evals ;;
    compare) dir=agentic/compare ;;
    *) echo "ONLY ne vaut que pour agentic et compare" >&2; exit 1 ;;
  esac
  for name in $ONLY; do
    [ -d "$dir/$name" ] || { echo "element inconnu : $name" >&2; exit 1; }
  done
fi
worst() { local rc=$?; [ "$rc" -le "$code" ] || code=$rc; }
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
    --judge-model "${JUDGE_MODEL:-$judge}" \
    --ablation "$ablation" \
    --threshold "${THRESHOLD:-0.8}" \
    --max-cost-usd "${MAX_COST_USD:?}" \
    --output-dir "$dest" \
    --json "$dest/results.json" \
    "$@" \
    ${grants[@]+--allow-tools "${grants[@]}"}
}

# Une copie de plugin qui ne porte que le cas mesure.
only_case() { # plugin-source cas destination
  cp -r "$1" "$3"
  rm -rf "$3/evals"
  mkdir -p "$3/evals"
  cp -r "agentic/compare/$2" "$3/evals/"
}

code=0
if [ "$SUITE" = compare ]; then
  declare -A old=([cmp-test-design]=qaia-core [cmp-api-tests]=qaia-core [cmp-test-review]=qaia-score
    [cmp-ui-automation]=qaia-playwright [cmp-defect-report]=qaia-playwright)
  index=0
  for name in $(printf '%s\n' "${!old[@]}" | LC_ALL=C sort); do
    [ -z "${ONLY:-}" ] || [[ " $ONLY " == *" $name "* ]] || continue
    index=$((index + 1))
    (( index % ${SHARDS:-1} == ${SHARD:-0} )) || continue
    echo "== $name"
    only_case "plugins/${old[$name]}" "$name" "$tmp/old-$name"
    only_case "$tmp/new" "$name" "$tmp/new-$name"
    grants=(Write Edit)
    if [ "${old[$name]}" = qaia-score ]; then
      for scorer in "$tmp/old-$name/scripts/structural_score.py" \
                    "$tmp/old-$name/skills/judge/../../scripts/structural_score.py"; do
        for py in python python3; do
          grants+=("Bash($py \"$scorer\" *)" "Bash($py $scorer *)")
        done
      done
    fi
    plugin="$tmp/old-$name"
    measure "$out/$name-ancien" || worst
    # Le bras sans plugin vient d'etre mesure : inutile de le payer deux fois.
    plugin="$tmp/new-$name" ablation=none
    grants=(Write Edit)
    measure "$out/$name-nouveau" || worst
    ablation=with-without
    [ "${BASELINE:-true}" = true ] || ablation=none
  done
elif [ "$SUITE" = agentic ]; then
  # Un lancement par element, donc un plafond par element.
  mapfile -t cases < <(cd "$plugin/evals" && printf '%s\n' * | LC_ALL=C sort)
  index=0
  for name in "${cases[@]}"; do
    [ -z "${ONLY:-}" ] || [[ " $ONLY " == *" $name "* ]] || continue
    index=$((index + 1))
    (( index % ${SHARDS:-1} == ${SHARD:-0} )) || continue
    echo "== $name"
    measure "$out/$name" --case "$name" || worst
  done
elif [ "$SUITE" = triggers ]; then
  ablation=none
  measure "$out" --eval-dir triggers || worst
else
  measure "$out" || worst
fi

exit "$code"
