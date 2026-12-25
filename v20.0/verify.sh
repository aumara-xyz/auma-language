#!/bin/sh
# Check edition 20.0, then prove that v19.0 is still exactly what was released.
set -eu
cd "$(dirname "$0")/.."
python3 v20.0/src/build.py --check
python3 v20.0/src/lock.py
python3 -m unittest discover -s v20.0/tests
bun tools/aumaCanonLint.ts v20.0/auma-canon-v20.0.json

# v19.0 checks itself against the release record it shipped with, so give it that record in a copy.
copy="$(mktemp -d)"
trap 'rm -rf "$copy"' EXIT
tar --exclude=.git --exclude=node_modules --exclude=__pycache__ -cf - . | tar -xf - -C "$copy"
cp v20.0/previous-current.json "$copy/CURRENT.json"
sh "$copy/v19.0/verify.sh"
