"""Record a digest for every file of this edition. Checking never writes."""
from hashlib import sha256
from pathlib import Path
import argparse
import json

ROOT = Path(__file__).resolve().parents[1]
CANON, READERS = 'auma-canon-v20.1.json', 'readers-v3.1.json'


def encode(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True)+'\n').encode()


def digest(data):
    return sha256(data).hexdigest()


def expected(root=ROOT):
    files = {p.relative_to(root).as_posix(): digest(p.read_bytes()) for p in sorted(root.rglob('*'))
             if p.is_file() and '__pycache__' not in p.parts and p.name not in ('LOCK.json', '.DS_Store')}
    report = json.loads((root/'VALIDATION.json').read_bytes())
    if report['canon'] != files[CANON] or report['status'] != 'locked':
        raise ValueError('The validation report describes another canon')
    shared = dict(version='20.1', status='locked', date='2026-12-25')
    lock = encode(dict(shared, sha256=files, parentCanonSha256=report['parent'], pathsRelativeTo='v20.1/'))
    current = encode(dict(shared, canonVersion='canon-v20.1', canon='v20.1/'+CANON, canonSha256=files[CANON],
                          readers='v20.1/'+READERS, readersSha256=files[READERS], lock='v20.1/LOCK.json', lockSha256=digest(lock)))
    return {root/'LOCK.json': lock, root.parent/'CURRENT.json': current}


def verify(root=ROOT, write=False):
    for path, blob in expected(root).items():
        if write:
            path.write_bytes(blob)
        elif not path.is_file() or path.read_bytes() != blob:
            raise ValueError(f'{path.name} does not match this edition')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='write LOCK.json and CURRENT.json')
    verify(write=parser.parse_args().write)
    print('v20.1 matches its lock')
