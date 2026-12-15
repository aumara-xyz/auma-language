"""Inventory a complete edition. Verification never updates the release."""
from pathlib import Path
from hashlib import sha256
import argparse
import json

ROOT = Path(__file__).resolve().parents[1]
VERSION = '19.0'
DATE = '2026-12-15'
CANON = 'auma-canon-v19.json'
PARENT = 'd202bb90de0d45a57a370529f6e945a9e080d712bdbea27b8b07c6bd2005fdf2'


def encode(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True)+'\n').encode()


def digest(data):
    return sha256(data).hexdigest()


def expected(root):
    paths = sorted(p for p in root.rglob('*') if p.is_file() and
                   '__pycache__' not in p.parts and p.suffix not in {'.pyc','.pyo'} and
                   p.name != '.DS_Store' and p != root/'LOCK.json')
    checks = {p.relative_to(root).as_posix():digest(p.read_bytes()) for p in paths}
    record = json.loads((root/'VALIDATION.json').read_bytes())
    if record['v18'] != PARENT or record['v19'] != checks[CANON] or record['status'] != 'locked':
        raise ValueError('Unmatched release or source. Check VALIDATION.json.')
    inv = encode(dict(version=VERSION, status='locked', date=DATE, sha256=checks,
                      parentCanonSha256=PARENT, pathsRelativeTo='v19.0/'))
    current = encode(dict(version=VERSION, status='locked', date=DATE,
                          canonVersion='canon-v19', canon='v19.0/'+CANON,
                          canonSha256=checks[CANON], readers='v19.0/readers-v3.json',
                          readersSha256=checks['readers-v3.json'],
                          lock='v19.0/LOCK.json', lockSha256=digest(inv)))
    return {root/'LOCK.json':inv, root.parent/'CURRENT.json':current}


def verify(root=ROOT, write=False):
    outputs = expected(root)
    for path,blob in outputs.items():
        if write:
            path.write_bytes(blob)
        elif not path.is_file() or path.read_bytes() != blob:
            raise ValueError(f'{path.name} does not match this release')
    return json.loads(outputs[root/'LOCK.json'])['sha256']


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true',help='Write manifests for an explicitly approved edition')
    files=verify(write=parser.parse_args().write)
    print(f'{len(files)} files · canon SHA-256 {files[CANON]}')
