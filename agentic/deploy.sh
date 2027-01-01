#!/usr/bin/env bash
# Build and push the skills image, then apply the agents pinned to its digest.
# Usage: ./deploy.sh <registry/repository> [kubectl apply options]
#   PLATFORM=linux/arm64 for arm64 nodes (default linux/amd64).
set -euo pipefail
repo="${1:?registry/repository, for example ghcr.io/you/qaia-skills}"
shift
here="$(cd "$(dirname "$0")" && pwd)"
meta="$(mktemp)"
trap 'rm -f "$meta"' EXIT
docker buildx build --platform "${PLATFORM:-linux/amd64}" --provenance=false \
  --tag "$repo:latest" --push --metadata-file "$meta" "$here"
digest="$(grep -o '"containerimage.digest": *"sha256:[0-9a-f]*"' "$meta" | grep -o 'sha256:[0-9a-f]*' || true)"
[ -n "$digest" ] || { echo "no image digest in the build metadata" >&2; exit 1; }
for manifest in "$here"/kagent/*.yaml; do
  sed "s|__SKILLS_IMAGE__|$repo@$digest|g" "$manifest"
  echo "---"
done | kubectl apply -f - "$@"
