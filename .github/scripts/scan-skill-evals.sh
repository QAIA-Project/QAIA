#!/usr/bin/env bash
# Les resultats portent les transcriptions et deviennent un artefact public, que GitHub ne masque
# pas (il ne masque que les journaux). Une cle dedans : rien n'est publie.
set -euo pipefail
out="${1:?dossier de resultats}"
[ -d "$out" ] || exit 0
if [ -n "${ANTHROPIC_API_KEY:-}" ] && grep -rqF -- "$ANTHROPIC_API_KEY" "$out"; then
  rm -rf "$out"
  echo "::error::La cle API figure dans les resultats : rien n'est publie. Revoquer la cle." >&2
  exit 1
fi
