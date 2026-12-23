#!/bin/bash
# Checks the tests: plants one fault at a time, builds the app with it, and runs the test that must
# notice. Works on a copy of readest/, so the source stays as it is. As root, after a full build and
# a full run of the suite:
#   APPLOAD_SRC=DIR tests/faults/run.sh OUT 'Paper Pro Move' [NAME...]
# OUT is that run's --out folder. Results go to tests/results/faults.txt.
set -u
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../.." && pwd); OUT=$(realpath "$1"); MODEL=$2; shift 2
COPY=$ROOT/build/faults; mkdir -p "$COPY"; R=$ROOT/tests/results/faults.txt; [ $# -gt 0 ] || : > "$R"
[ -e "$COPY/repo" ] || { mkdir "$COPY/repo"; cp -a "$ROOT"/{readest,scripts,package,LICENSE,THIRD_PARTY_LICENSES.txt} "$COPY/repo/"; mkdir "$COPY/repo/build"; cp -a "$ROOT/build/arm64" "$COPY/repo/build/"; }
python3 "$HERE/plant.py" --list | while read -r name test kind; do
	[ $# -eq 0 ] || [[ " $* " == *" $name "* ]] || continue
	for d in apps/readest-lite/crates apps/readest-app/src apps/readest-lite/dist; do rsync -a --delete "$ROOT/readest/$d/" "$COPY/repo/readest/$d/"; done
	python3 "$HERE/plant.py" "$name" "$COPY/repo/readest" || continue
	{ [ "$kind" = rust ] || "$COPY/repo/scripts/build-frontend.sh"; "$COPY/repo/scripts/build-app.sh" arm64 && "$COPY/repo/scripts/package.sh" arm64; } > "$COPY/$name.log" 2>&1 < /dev/null ||
		{ echo "$name: DID NOT BUILD, see $COPY/$name.log" | tee -a "$R"; continue; }
	mkdir -p "$COPY/out-$name"; [ -e "$COPY/out-$name/fixtures" ] || cp -a "$OUT/fixtures" "$COPY/out-$name/"
	got=$(python3 -W ignore "$HERE/../run.py" --model "$MODEL" --app "$COPY/repo/dist/paper-pro/readest-lite" --out "$COPY/out-$name" --jobs 1 -k "$test" < /dev/null | grep -E '^(pass|FAIL)' | awk '{print $1, $3}')
	case $got in *FAIL*) echo "$name: noticed by ${got##* }" ;; *) echo "$name: MISSED ($got)" ;; esac | tee -a "$R"
done
