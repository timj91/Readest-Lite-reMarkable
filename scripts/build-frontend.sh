#!/bin/sh
# Readest's interface, as Readest Lite loads it: apps/readest-lite/dist.
# The word lists for Chinese and Japanese typing (110 MB) are left out.
set -e
cd "$(dirname "$0")/../readest"
pnpm install --frozen-lockfile
pnpm --filter @readest/readest-app setup-vendors
pnpm --filter @readest/readest-app build
cd apps/readest-lite
mkdir -p dist
rsync -a --delete --exclude '*.map' --exclude keyboard ../readest-app/out/ dist/
cargo run --release -p blitz-qjs-script --bin qjs-precompile -- dist
