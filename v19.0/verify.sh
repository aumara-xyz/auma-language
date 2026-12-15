#!/bin/sh
# Run from anywhere in an unpacked auma-language checkout.
set -eu
cd "$(dirname "$0")/.."
python3 v19.0/src/build.py --check
python3 v19.0/src/speech.py --check
python3 v19.0/src/lock.py
python3 -m unittest discover -s v19.0/tests
bun tools/aumaCanonLint.ts v19.0/auma-canon-v19.json --verbose
python3 tools/v18CandidateCheck.py
python3 tools/releaseCheck.py
python3 -m unittest discover -s tests
