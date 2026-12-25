"""The heart check. It goes red if an edition drops, weakens or changes anything in heart.json.

    python3 heart.py            check the draft, the machine and the lock
    python3 heart.py --lock     lock again. It refuses without a new approval in Peter's words

heart.json holds a full frozen copy of each part, and words the machine must still build. It holds the pattern: love, light,
deep, lasting, the ten pieces, how you know. Two things are open until people have used them. The feeling words and the
number words may be spelled another way, and more feelings may join. No feeling and no number may go, change its meaning or
swap places with another. Everything else has to match exactly, in the draft and in the machine.

This stops accidents. It does not stop somebody who sets out to change it, because anyone who can edit this file can edit
the lock. What stops that is a person: nobody but Peter approves a change to these files.
"""
from pathlib import Path
import functools
import hashlib
import json
import re
import sys
import count as C
import machine as M
import passing as P
import spec as S

ROOT = Path(__file__).resolve().parents[1]
SOFT = re.compile(r'^(?:[bdfghjklmnprstvwyz]?[aeiou](?:ng|[mn])?)+$')
RESPELL = {'feelings', 'counting'}


@functools.cache
def built():
    """Every form somebody can build from version 20's words, the feelings and the ways of knowing."""
    bases = {x['token'] for x in C.CANON['vocab'] if '-' not in x['token']} | {*S.FEEL, *S.KNOW}
    return {w.replace('-', '') for b in bases for p, w in M.forms(b).items() if any(p)}


@functools.cache
def taken():
    return built() | {x['token'] for x in C.CANON['vocab']} | {*S.KNOW, 'fabulo', 'tari', 'bado'}


@functools.cache
def free(word):
    """True for a soft word that is not there yet and that nobody can take for a built one."""
    return bool(re.fullmatch('[a-z]{2,}', word)) and soft(word) and word not in taken()


def held(part, now, frozen, item):
    """True if this part still says what was frozen. In RESPELL a word may be written another way, if it is soft and new."""
    if part not in RESPELL or type(now) is not type(frozen):
        return now == frozen
    if part == 'counting':
        a, b = now.get('words'), frozen['words']
        return {**now, 'words': b} == frozen and isinstance(a, list) and len(a) == len(b) and len(set(a)) == len(a) and \
            all(x == y or isinstance(x, str) and free(x) for x, y in zip(a, b))
    kept = {w: x for w, x in now.items() if w in frozen}
    new = [x for w, x in now.items() if w not in frozen and free(w)]
    return all(kept[w] == x if w in kept else item != 'ama' and x in new for w, x in frozen.items())


def respelled(spec, heart):
    """The words that are written another way than in the heart file: old, new."""
    old = {k: v for item in heart['items'] for k, v in item['frozen'].items() if k in RESPELL and item['id'] != 'ama'}
    named = {json.dumps(x, sort_keys=True): w for w, x in spec['feelings'].items()}
    pairs = [(w, named[json.dumps(x, sort_keys=True)]) for w, x in old['feelings'].items() if w not in spec['feelings']]
    return pairs+[(a, b) for a, b in zip(old['counting']['words'], spec['counting']['words']) if a != b]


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
    """The joining rule once more, written on its own, to hold the machine against."""
    word = base+strength
    word = word[:-1]+builder if builder == 'ari' and word[-1] in 'aeiou' else word+builder
    return front+('-' if front and front[-1] == word[0] else '')+word


def machine_fault(build):
    """Try every word in the draft with every mix of pieces. Return the first that comes out wrong."""
    for base in [*json.loads((ROOT/'words.json').read_bytes())['words'], 'nuvira', 'dokulo']:
        for f in ('', 'ma', 're', 'no', 'ori'):
            for s in ('', 'la', 'ra', 'na'):
                for b in ('', 'ari', 'sa', 'tano'):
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
            ok &= held(part, spec.get(part), frozen, item['id'])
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
            ok &= all(soft(w) and w not in built() and set(x) == {'plain', 'la', 'ra', 'na'} and all(x.values()) for w, x in spec.get('feelings', {}).items() if w not in item['frozen']['feelings'])
        if item['id'] == 'sound':
            ok &= hard <= item['hardAtMost']
        if item['id'] == 'counting' and ok:
            w = spec['counting']['words']
            said = [number(n, w) for n in range(spec['counting']['upTo']+1)]
            ok &= len({''.join(s) for s in said}) == len(said) and all(value(s, w) == n for n, s in enumerate(said))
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
    changed = ', '.join(f'{a} is now {b}' for a, b in respelled(spec, heart))
    print(f'GREEN. All {len(heart["items"])} hold.'+(f' Still waiting for Peter’s own words: {", ".join(waiting)}.' if waiting else '')+(f' Spelled another way: {changed}.' if changed else ''))
    return None


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
