"""Record a digest for every file of this edition. Checking never writes.

    python3 lock.py            does everything match LOCK.json and CURRENT.json?
    python3 lock.py --write    write both
"""
from hashlib import sha256
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
REVISION = 2  # 1 was the release, commit 7f66619. What was mended since is at the end of RELEASE-NOTES.md.
CANON, READERS = 'auma-canon-v21.0.json', 'readers-v21.0.json'


def encode(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True)+'\n').encode()


def digest(data):
    return sha256(data).hexdigest()


def expected(root=ROOT):
    files = {p.relative_to(root).as_posix(): digest(p.read_bytes()) for p in sorted(root.rglob('*'))
             if p.is_file() and '__pycache__' not in p.parts and p.name not in ('LOCK.json', '.DS_Store')}
    parent = json.loads((root/'previous-current.json').read_bytes())
    shared = dict(version='21.0', revision=REVISION, status='locked', date='2026-12-25')
    note = 'The files of 21.0 are locked. The language is not: it is an open edition, and words may change in the next one. A small repair that changes no word gets a new revision number.'
    lock = encode(dict(shared, note=note, sha256=files, parentCanonSha256=parent['canonSha256'], pathsRelativeTo='v21.0/'))
    current = encode(dict(shared, canonVersion='canon-v21.0', canon='v21.0/'+CANON, canonSha256=files[CANON],
                          readers='v21.0/'+READERS, readersSha256=files[READERS], lock='v21.0/LOCK.json', lockSha256=digest(lock)))
    return {root/'LOCK.json': lock, root.parent/'CURRENT.json': current}


def wrong(root=ROOT):
    return [p.name for p, blob in expected(root).items() if not p.is_file() or p.read_bytes() != blob]


if __name__ == '__main__':
    if sys.argv[1:] == ['--write']:
        for path, blob in expected().items():
            path.write_bytes(blob)
    if wrong():
        sys.exit(f'{" and ".join(wrong())} does not match this edition. Changed something on purpose? python3 v21.0/src/lock.py --write')
    print('v21.0 matches its lock')
