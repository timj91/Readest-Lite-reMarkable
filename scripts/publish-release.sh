#!/bin/bash
# Creates a GitHub release from files that wait on the branch release-files-VERSION.
#   scripts/publish-release.sh 0.1.0
# The branch holds the downloads (split into parts under 50 MB), install.sh, SHA256SUMS, TITLE and
# NOTES.md.
# scripts/stage-release.sh makes it, and this script deletes it at the end. Runs on a Mac or Linux, and needs git and a signed-in gh.
set -euo pipefail
V=${1:?which version?} REPO=${REPO:-timj91/Readest-Lite-reMarkable}
B=release-files-$V TAG=v$V URL=${URL:-https://github.com/$REPO.git}
sum() { if command -v sha256sum >/dev/null; then sha256sum -c "$1"; else shasum -a 256 -c "$1"; fi; }
T=$(mktemp -d) && trap 'rm -rf "$T"' EXIT

if gh release view "$TAG" -R "$REPO" >/dev/null 2>&1; then echo "$TAG is already released. Nothing was changed."; exit 1; fi
git clone -q --depth 1 --branch "$B" "$URL" "$T/in"
mkdir "$T/out" && cd "$T/out"
for p in ../in/*.part-aa; do n=$(basename "$p" .part-aa); cat ../in/"$n".part-* > "$n"; done
cp ../in/SHA256SUMS ../in/install.sh . && sum SHA256SUMS
FILES=$(awk '{print $2}' SHA256SUMS)
# a draft first, so that nobody sees a release with files missing
gh release create "$TAG" $FILES SHA256SUMS -R "$REPO" --draft --target "$(cat ../in/COMMIT)" --title "$(cat ../in/TITLE)" --notes-file ../in/NOTES.md
gh release edit "$TAG" -R "$REPO" --draft=false --latest
mkdir "$T/back" && cd "$T/back" && gh release download "$TAG" -R "$REPO" && sum SHA256SUMS
echo "Released: https://github.com/$REPO/releases/tag/$TAG"
# the release has the files now, and GitHub offers a pull request for any branch it finds
gh api -X DELETE "repos/$REPO/git/refs/heads/$B" && echo "Deleted the branch $B"
