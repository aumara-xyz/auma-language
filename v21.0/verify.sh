#!/bin/sh
# Check edition 21.0 and its heart, then show that version 20 and everything before it is still what was released.
set -eu
cd "$(dirname "$0")/.."
python3 -B v21.0/src/lock.py
sh v21.0/run.sh
# run.sh writes the generated pages. If one was out of date, the lock no longer fits.
python3 -B v21.0/src/lock.py
bun tools/aumaCanonLint.ts v21.0/auma-canon-v21.0.json

# Version 20 checks itself against the release record it shipped with, so give it that record in a copy.
copy="$(mktemp -d)"
trap 'rm -rf "$copy"' EXIT
tar --exclude=.git --exclude=node_modules --exclude=__pycache__ -cf - . | tar -xf - -C "$copy"
cp v21.0/previous-current.json "$copy/CURRENT.json"
sh "$copy/v20.0/verify.sh"
