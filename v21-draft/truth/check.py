"""Checks the truth layer. Run: python3 check.py

1. Every Auma word in TRUTH.md is in version 20, or is one of the new forms listed here.
2. The stairs: tries every chain of up to six retellers and every mix of behaviours: honest, lazy, a liar, and a forger
   who names a witness who does not exist. The rule for passing on is the one in ../src/passing.py.
It tests that the rules fit together. It does not test people.
"""
from itertools import product
from pathlib import Path
import json
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from passing import STAIRS, pass_on as repeat, step  # noqa: E402


def pass_on(claim, me, how):
    """What reteller `me` says after hearing `claim` = (start, name, speaker)."""
    start, _, speaker = claim
    if how == 'liar':
        return ('nuna', None, me)
    if how == 'forger':
        return ('uditora', f'nobody-{me}', me)
    if how == 'lazy':
        return ('uditola', None, me)
    before = f'{start} de {claim[1]}' if claim[1] and start.startswith(('udito', 'fabulo')) else start
    return (repeat(before, speaker).split(' de ')[0], speaker, me)


def walk_back(chain):
    """Ask 'de sapa?' from the last speaker back. Return the person where the trail stops."""
    said = {c[2]: c for c in chain}
    at = chain[-1]
    while at[1] in said:
        at = said[at[1]]
    return at


def run_stairs():
    honest_ok = dict(nuna_never_spreads=True, never_steps_up=True, trail_reaches_witness=True, made_up_sticks=True, a_feeling_stays_at_the_bottom=True)
    table = []
    for n in range(1, 7):
        kept = named = forged = lost = 0
        for how in product(('honest', 'lazy', 'liar', 'forger'), repeat=n):
            chain = [('nuna', None, 'W')]
            for i, h in enumerate(how):
                chain.append(pass_on(chain[-1], f'P{i}', h))
            end = walk_back(chain)
            if end[2] == 'W':
                kept += 1
            elif end[1] is not None:
                forged += 1
            elif end[0] == 'nuna':
                named += 1
            else:
                lost += 1
            if set(how) == {'honest'}:
                rank = [STAIRS.index(c[0]) for c in chain]
                honest_ok['nuna_never_spreads'] &= all(c[0] != 'nuna' for c in chain[1:])
                honest_ok['never_steps_up'] &= rank == sorted(rank)
                honest_ok['trail_reaches_witness'] &= end[2] == 'W'
            assert not ('liar' not in how and 'forger' not in how and any(c[0] == 'nuna' for c in chain[1:]))
        fab = [('fabulo', None, 'W')]
        for i in range(n):
            fab.append(pass_on(fab[-1], f'P{i}', 'honest'))
        honest_ok['made_up_sticks'] &= fab[-1][0] == 'fabulo'
        for first in ('uditola', 'udito', 'uditora'):
            low = [(first, None, 'W')]
            for i in range(n):
                low.append(pass_on(low[-1], f'P{i}', 'honest'))
            rank = [STAIRS.index(c[0]) for c in low]
            honest_ok['never_steps_up'] &= rank == sorted(rank)
        for first in ('intu', 'intura', 'intuna', 'padi', 'padira', 'padina'):
            felt = [(first, None, 'W')]
            for i in range(n):
                felt.append(pass_on(felt[-1], f'P{i}', 'honest'))
            honest_ok['a_feeling_stays_at_the_bottom'] &= all(step(c[0]) == 3 for c in felt)
        table.append((n, 4**n, kept, named, forged, lost))
    return honest_ok, table


def run_words():
    canon = json.loads((Path(__file__).resolve().parents[1]/'base.json').read_text())
    known = {v['token'].strip('-') for v in canon['vocab']}
    roots = ['nuna', 'udito', 'padi', 'intu', 'fabulo']
    new = {r+s for r in roots for s in ('la', 'ra', 'na')} | {'fabulo'}
    text = (Path(__file__).parent/'TRUTH.md').read_text()
    head, tail = text.split('## The fifth word')
    text = head+tail[tail.index('## Twenty posts'):]
    bad, count = {}, 0
    for piece in re.findall(r'`([^`]+)`', text):
        for word in re.findall(r"[A-Za-z][a-z]*(?:-[a-z]+)*", piece):
            if word[0].isupper():
                continue
            count += 1
            parts = [word] if word in known | new else word.split('-')
            for p in parts:
                if p not in known | new and p not in {'la', 'ra', 'na'}:
                    bad.setdefault(p, piece)
    return count, bad


if __name__ == '__main__':
    ok, table = run_stairs()
    for k, v in ok.items():
        print('PASS' if v else 'FAIL', k)
    print('hands | chains tried | trail reaches the witness | trail stops at a liar who is named | trail stops at a name nobody can find | trail lost')
    for row in table:
        print(' | '.join(map(str, row)))
    print('if each person keeps the name 8 times in 10:', ', '.join(f'{n} hands {0.8**n:.0%}' for n in range(1, 7)))
    count, bad = run_words()
    print('PASS' if not bad else 'FAIL', f'words checked {count}, unknown {len(bad)}', bad or '')
    sys.exit(bool(bad) or not all(ok.values()))
