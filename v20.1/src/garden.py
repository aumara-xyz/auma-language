"""Check a proposal draft against edition 20.1. The rules are the ones locked in v19.0. Only the edition they read is new.

    python3 v20.1/src/garden.py
    python3 v20.1/src/garden.py path/to/your-draft.json
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
LOCKED = ROOT.parent/'v19.0'/'src'
sys.path.append(str(LOCKED))  # The locked checker imports its own speech module.
_spec = importlib.util.spec_from_file_location('garden_v19_0', LOCKED/'garden.py')
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

raw = (ROOT/'auma-canon-v20.1.json').read_bytes()
base.ROOT = ROOT
base.CANON = json.loads(raw)
base.PIN = hashlib.sha256(raw).hexdigest()
base.VOCAB = base.speech.VOCAB = {x['token']: x for x in base.CANON['vocab']}
base.DEAD, base.OLD = {'sega'}, {}
for row in base.CANON['deprecatedForms']:
    forms, _, senses = row['deprecated'].partition(' = ')
    for t in re.split(', | / ', forms):
        if t in base.VOCAB:
            base.OLD[t] = senses.split(' / ')
        else:
            base.DEAD.add(t)
check, read = base.check, base.read


if __name__ == '__main__':
    try:
        paths = list(map(Path, sys.argv[1:])) or sorted((ROOT/'garden/examples').glob('*.json'))
        print(json.dumps({'review': 'Human review required. Usage unverified. No canon changes.',
                          'drafts': check([read(p) for p in paths])}, ensure_ascii=False, indent=2))
    except (ValueError, OSError) as exc:
        sys.exit('Draft check failed: '+str(exc))
