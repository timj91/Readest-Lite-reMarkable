#!/bin/sh
# Puts Readest, at the version in READEST_VERSION, into readest/ and applies patches/.
set -e
cd "$(dirname "$0")/.."
[ ! -e readest ] || { echo "readest/ is already there. Remove it to start over."; exit 1; }
git init -q readest && cd readest
git remote add origin https://github.com/readest/readest
git fetch -q --depth 1 origin "$(cat ../READEST_VERSION)"
git -c advice.detachedHead=false checkout -q FETCH_HEAD
A=apps/readest-app/src-tauri/plugins
git submodule update --init --depth 1 packages/foliate-js packages/js-mdict packages/qcms \
	packages/simplecc-wasm $A/tauri-plugin-turso $A/tauri-plugin-webview-upgrade
for p in ../patches/*.patch; do git apply "$p" && echo "applied ${p##*/}"; done
apps/readest-lite/scripts/vendor.sh
