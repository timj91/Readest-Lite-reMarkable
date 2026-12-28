#!/bin/bash
# Puts the downloads in dist/ on the branch release-files-VERSION, for scripts/publish-release.sh.
#   scripts/stage-release.sh 0.1.0 NOTES.md
# One push for each part, since GitHub takes no file over 100 MB.
set -euo pipefail
V=${1:?which version?} NOTES=$(realpath "${2:?which notes?}")
cd "$(dirname "$0")/.."
URL=${URL:-https://github.com/timj91/Readest-Lite-reMarkable} DIST=$PWD/dist COMMIT=$(git rev-parse HEAD) B=release-files-$V
NAME=$(git config user.name) MAIL=$(git config user.email)
grep -qx "VERSION=$V" scripts/install.sh || { echo "scripts/install.sh installs another version"; exit 1; }
for f in "$DIST"/readest-lite-{paper-pro,rm1-rm2}.tar.gz; do
	about=$(tar -xOzf "$f" readest-lite/readest-lite | grep -ao "Readest Lite for reMarkable [0-9][0-9.]*\(-test[0-9]*\)\?" | sort -u)
	[ "$about" = "Readest Lite for reMarkable $V" ] || { echo "$(basename "$f") says it is: $about"; exit 1; }
done
cp scripts/install.sh "$DIST/"
(cd "$DIST" && sha256sum readest-lite-*.tar.gz install.sh > SHA256SUMS)
T=$(mktemp -d) && trap 'rm -rf "$T"' EXIT
if git ls-remote --exit-code -q "$URL" "refs/heads/$B" >/dev/null; then git clone -q --depth 1 --branch "$B" "$URL" "$T/w"; else git init -q -b "$B" "$T/w"; fi
cd "$T/w" && rm -f ./*.part-* && git config user.name "$NAME" && git config user.email "$MAIL"
echo "$COMMIT" > COMMIT && echo "Readest Lite for reMarkable $V" > TITLE && cp "$NOTES" NOTES.md && cp "$DIST/SHA256SUMS" "$DIST/install.sh" .
git add COMMIT TITLE NOTES.md SHA256SUMS install.sh && git commit -q -m "Files for release $V" && git push -q "$URL" "$B"
for f in "$DIST"/readest-lite-*.tar.gz; do split -b 45M "$f" "$(basename "$f").part-"; done
git add -u . 2>/dev/null; git diff --cached --quiet || { git commit -q -m "Changed parts" && git push -q "$URL" "$B"; }
for p in *.part-*; do git add "$p"; git diff --cached --quiet || { git commit -q -m "$p" && git push -q "$URL" "$B"; }; echo "$p"; done
