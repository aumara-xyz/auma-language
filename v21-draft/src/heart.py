"""The heart check. It goes red if an edition drops, weakens or changes anything in heart.json.

    python3 heart.py            check the draft, the machine and the lock
    python3 heart.py --lock     lock again. It refuses without a new approval in Peter's words

heart.json holds a full frozen copy of each part, and words the machine must still build. Adding is allowed in one place
only: more feelings. Everything else has to match exactly, in the draft and in the machine.

This stops accidents. It does not stop somebody who sets out to change it, because anyone who can edit this file can edit
the lock. What stops that is a person: nobody but Peter approves a change to these files.
"""
from pathlib import Path
import hashlib
import json
import re
import sys
import machine as M
import passing as P
import spec as S

ROOT = Path(__file__).resolve().parents[1]
SOFT = re.compile(r'^(?:[bdfghjklmnprstvwyz]?[aeiou](?:ng|[mn])?)+$')
MAY_GROW = {'feelings'}


def soft(word):
    return all(SOFT.match(p) for p in word.strip('-').split('-') if p)


def number(n, words):
    """Say 0 to 999. One rule: small before big multiplies, small after big adds."""
    digit, ten, hundred = words[:10], words[10], words[11]
    if n < 10:
        return [digit[n]]
    out = []
    for size, name in ((100, hundred), (10, ten)):
        many, n = divmod(n, size)
        out += ([digit[many]] if many > 1 else []) + ([name] if many else [])
    return out+([digit[n]] if n else [])


def value(said, words):
    total = held = 0
    for w in said:
        i = words.index(w)
        if i < 10:
            total, held = total+held, i
        else:
            total, held = total+(held or 1)*(10 if i == 10 else 100), 0
    return total+held


def plain(base, front, strength, builder):
    """The joining rule once more, written on its own, to hold the machine against. None where the machine must refuse."""
    if builder == 'ina' and not strength and base[-1] == 'i':
        return None
    word = base+strength
    word = word[:-1]+builder if builder in ('ari', 'ina') and word[-1] in 'aeiou' else word+builder
    return front+('-' if front and front[-1] == word[0] else '')+word


def machine_fault(build):
    """Try every word in the draft with every mix of pieces. Return the first that comes out wrong."""
    for base in [*json.loads((ROOT/'words.json').read_bytes())['words'], 'nuvira', 'dokulo']:
        for f in ('', 'ma', 're', 'no', 'ori'):
            for s in ('', 'la', 'ra', 'na'):
                for b in ('', 'ari', 'ina', 'tano'):
                    try:
                        made = build(base, f, s, b)
                    except ValueError:
                        made = None
                    if made != plain(base, f, s, b):
                        return base, f, s, b
    return None


def faults(spec, heart, hard, build=None, pass_on=None):
    """Return the ids of heart items this edition breaks."""
    build, pass_on = build or M.build, pass_on or P.pass_on
    out = [f'{k} is new and nobody said yes to it' for k in spec if k not in heart['parts']]
    if spec != json.loads(json.dumps(S.SPEC)) and spec == json.loads((ROOT/'draft.json').read_bytes()):
        out.append('draft.json and spec.py say different things')
    tables = dict(strength=M.STRENGTH, builders=M.BUILDER, fronts=M.FRONT)
    for item in heart['items']:
        ok = all(tables[k] == v for k, v in item['frozen'].items() if k in tables)
        for part, frozen in item['frozen'].items():
            now = spec.get(part)
            ok &= all(isinstance(now, dict) and now.get(k) == v for k, v in frozen.items()) if part in MAY_GROW else now == frozen
        for word, parts in item.get('builds', {}).items():
            try:
                ok &= build(*parts) == word
            except (ValueError, KeyError, IndexError, TypeError):
                ok = False
        for heard, said in item.get('passes', {}).items():
            for teller in ('Nami', 'Oluwaseun', 'mama di mi'):
                now = pass_on(heard, teller), pass_on(heard, teller, True)
                ok &= now[0] == said.replace('NAME', teller) and now[1].removesuffix(', de Ravi') == now[0]
        if 'passingOn' in item['frozen']:
            ok &= P.STAIRS == item['frozen']['passingOn']['stairs']
        if item['id'] == 'build-any-word':
            ok &= machine_fault(build) is None
        if item['id'] == 'strengths':
            ok &= all(soft(w) and set(x) == {'plain', 'la', 'ra', 'na'} and all(x.values()) for w, x in spec.get('feelings', {}).items() if w not in item['frozen']['feelings'])
        if item['id'] == 'sound':
            ok &= hard <= item['hardAtMost']
        if item['id'] == 'counting' and ok:
            w = spec['counting']['words']
            said = [tuple(number(n, w)) for n in range(spec['counting']['upTo']+1)]
            ok &= len(set(said)) == len(said) and all(value(s, w) == n for n, s in enumerate(said))
        if not ok:
            out.append(item['id'])
    return out


def stamp(heart):
    return hashlib.sha256(json.dumps(heart, sort_keys=True).encode()).hexdigest()


def lesson_order():
    """The words in the order a learner meets them today."""
    canon = json.loads((ROOT/'base.json').read_bytes())
    known, seen = {x['token'] for x in canon['vocab']}, {}
    for d in range(1, 85):
        for s in canon['lessons'][str(d)]:
            if s.get('type') == 'word' and s['word'] in known:
                seen.setdefault(s['word'])
    return list(seen)


def hard_words(spec, order):
    return sum(not soft(w) and w not in spec['sound']['mayBreak'] for w in order[:200])


def main(args):
    heart, state = json.loads((ROOT/'heart.json').read_bytes()), ROOT/'heart.lock.json'
    if not state.exists():
        return 'RED. The lock is missing. Get it back from the last edition. Do not make a new one.'
    lock = json.loads(state.read_bytes())
    quotes = [a['peter'].strip() for a in heart['approvals']]
    if args == ['--lock']:
        new = [q for q in quotes if hashlib.sha256(q.encode()).hexdigest() not in lock['quotes']]
        if not new or min(map(len, new)) < 20:
            return 'Not locked. Add an approval with new words of Peter’s first.'
        M.save(state, json.dumps(dict(sha256=stamp(heart), quotes=[hashlib.sha256(q.encode()).hexdigest() for q in quotes]), indent=1)+'\n')
        print('locked')
        return None
    if lock['sha256'] != stamp(heart):
        return 'RED. The heart file changed and was not locked with Peter’s words.'
    spec = json.loads((ROOT/'draft.json').read_bytes())
    broken = faults(spec, heart, hard_words(spec, lesson_order()))
    if broken:
        return 'RED. Dropped, weakened or changed: '+', '.join(broken)
    waiting = [x['id'] for x in heart['items'] if not any(x['id'] in a['items'] for a in heart['approvals'])]
    print(f'GREEN. All {len(heart["items"])} hold.'+(f' Still waiting for Peter’s own words: {", ".join(waiting)}.' if waiting else ''))
    return None


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
