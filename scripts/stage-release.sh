#!/bin/bash
# Puts the downloads in dist/ on the branch release-files-VERSION, for scripts/publish-release.sh.
#   scripts/stage-release.sh 0.1.0 NOTES.md
# One push for each part, since GitHub takes no file over 100 MB.
set -euo pipefail
V=${1:?which version?} NOTES=$(realpath "${2:?which notes?}")
cd "$(dirname "$0")/.."
URL=${URL:-https://github.com/timj91/Readest-Lite-reMarkable} DIST=$PWD/dist COMMIT=$(git rev-parse HEAD) B=release-files-$V
NAME=$(git config user.name) MAIL=$(git config user.email)
(cd "$DIST" && sha256sum readest-lite-*.tar.gz > SHA256SUMS)
T=$(mktemp -d) && trap 'rm -rf "$T"' EXIT
cd "$T" && git init -q -b "$B" . && git config user.name "$NAME" && git config user.email "$MAIL"
echo "$COMMIT" > COMMIT && echo "Readest Lite for reMarkable $V" > TITLE && cp "$NOTES" NOTES.md && cp "$DIST/SHA256SUMS" .
git add . && git commit -q -m "Files for release $V" && git push -q "$URL" "$B"
for f in "$DIST"/readest-lite-*.tar.gz; do split -b 45M "$f" "$(basename "$f").part-"; done
for p in *.part-*; do git add "$p" && git commit -q -m "$p" && git push -q "$URL" "$B" && echo "$p"; done
