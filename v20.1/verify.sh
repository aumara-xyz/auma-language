#!/bin/sh
# Check edition 20.1, then prove that v20.0 and v19.0 are still exactly what was released.
set -eu
cd "$(dirname "$0")/.."
python3 v20.1/src/build.py --check
python3 v20.1/src/lock.py
python3 -m unittest discover -s v20.1/tests
bun tools/aumaCanonLint.ts v20.1/auma-canon-v20.1.json

# v20.0 checks itself against the release record it shipped with, so give it that record in a copy. It checks v19.0 in turn.
copy="$(mktemp -d)"
trap 'rm -rf "$copy"' EXIT
tar --exclude=.git --exclude=node_modules --exclude=__pycache__ -cf - . | tar -xf - -C "$copy"
cp v20.1/previous-current.json "$copy/CURRENT.json"
sh "$copy/v20.0/verify.sh"
