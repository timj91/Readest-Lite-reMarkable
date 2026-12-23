#!/bin/sh
# dist/readest-lite-source.tar.gz: this repository with readest/ as scripts/fetch.sh leaves it,
# without what a build adds.
set -e
cd "$(dirname "$0")/.."
mkdir -p dist
tar -czf dist/readest-lite-source.tar.gz --sort=name --owner=0 --group=0 --numeric-owner \
	--exclude-vcs --exclude=node_modules --exclude=./readest/target --exclude=./readest/apps/readest-lite/target \
	--exclude=./readest/apps/readest-lite/dist --exclude=./readest/apps/readest-app/out --exclude=./readest/apps/readest-app/.next \
	--exclude=./readest/apps/readest-lite/src-tauri/gen --exclude=__pycache__ --exclude=./build --exclude=./dist \
	--transform 's|^\.|readest-lite-source|' .
(cd dist && sha256sum readest-lite-source.tar.gz)
