"""Offline reference for human and AI teachers of edition 20.0. Exact lookup, no model, no network.

    python3 v20.0/src/coach.py --lesson 3
    python3 v20.0/src/coach.py --english we
    python3 v20.0/src/coach.py --auma 'tu no debe anda'
    python3 v20.0/src/coach.py --number 3500
    python3 v20.0/src/coach.py --rules
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
RAW = (HERE/'auma-canon-v20.0.json').read_bytes()

# The lookup rules are the ones locked in v19.0. Only the edition they read is new.
_spec = importlib.util.spec_from_file_location('coach_v19_0', HERE.parent/'v19.0'/'src'/'coach.py')
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
base.SHA = hashlib.sha256(RAW).hexdigest()
base.C = json.loads(RAW)
base.P = base.C['practice_v19']
base.V = {x['token']: x for x in base.C['vocab']}
base.CASES = {g['id']: g for g in base.C['grammarReference_v19']['cases']}
base.REVERSE = {a['key']: a for a in base.P['senses']['reverseLookup']}

lesson, review = base.lesson, base.review
CHANGED = {x['old']: x for x in base.C['foundation']['changedWords']}


def lookup(direction, query):
    result = base.lookup(direction, query)
    old = CHANGED.get(query.strip().lower())
    if direction == 'auma' and old:
        result.update(status='changed', action=f"Say {old['new']} now. You were understood. {old['why']}", entry=base.info(old['new']))
    if result['status'] == 'unresolved':
        result['action'] = 'This is not in Auma. Say so. Offer words that are. Never make one up.'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--english')
    group.add_argument('--auma')
    group.add_argument('--lesson', type=int, choices=range(1, 85), metavar='DAY')
    group.add_argument('--number', help='3500, 3.14 or tri-mila')
    group.add_argument('--rules', action='store_true', help='The Foundation, as data')
    parser.add_argument('--include-strong-language', action='store_true')
    args = parser.parse_args()
    if args.number:
        from numbers_auma import read, say, say_decimal
        n = args.number.replace(',', '')
        print(say_decimal(n) if '.' in n else say(int(n)) if n.isdigit() else read(n))
    else:
        out = (base.C['foundation'] if args.rules else lesson(args.lesson, args.include_strong_language) if args.lesson else
               lookup('english', args.english) if args.english is not None else lookup('auma', args.auma))
        print(json.dumps(out, indent=2, ensure_ascii=False))
