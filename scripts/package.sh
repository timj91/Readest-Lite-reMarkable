#!/bin/sh
# Puts a built program and package/ together:
#   scripts/package.sh arm64     dist/readest-lite-paper-pro.tar.gz
#   scripts/package.sh arm32     dist/readest-lite-rm1-rm2.tar.gz
set -e
cd "$(dirname "$0")/.."
case $1 in
arm64) T=aarch64-unknown-linux-musl NAME=paper-pro ;;
arm32) T=armv7-unknown-linux-musleabihf NAME=rm1-rm2 ;;
*) echo "arm64 or arm32?"; exit 1 ;;
esac
D=dist/$NAME/readest-lite
rm -rf "dist/$NAME" && mkdir -p "$D"
cp -R package/. LICENSE THIRD_PARTY_LICENSES.txt "$D/"
llvm-strip -o "$D/readest-lite" "build/$1/target/$T/release/readest-lite"
chmod 755 "$D/readest-lite" "$D/run.sh" "$D/wifi-check.sh"
(cd "$D" && find . -type f ! -name SHA256SUMS | sed 's|^\./||' | LC_ALL=C sort | xargs sha256sum > SHA256SUMS)
tar -czf "dist/readest-lite-$NAME.tar.gz" --sort=name --owner=0 --group=0 --numeric-owner -C "dist/$NAME" readest-lite
(cd dist && sha256sum "readest-lite-$NAME.tar.gz")
