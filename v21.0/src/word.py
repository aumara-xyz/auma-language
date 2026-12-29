"""Look up a word, take a built one apart, or check a new one.

    python3 word.py salama        a word on the list
    python3 word.py librotano     built: libro + -tano
    python3 word.py suteki        free: does it sound right, and what is it close to?
"""
from pathlib import Path
import json
import re
import sys
import count as C
import holes
import machine as M
from build import say

ED = json.loads((Path(__file__).resolve().parents[1]/'auma-canon-v21.0.json').read_bytes())
WORDS = {x['word']: x for x in ED['words']}
RETIRED = {**ED['retiredEarlier'], **{x['word']: x['now'] for x in ED['retired']}}


def look(word):
    """Return what there is to say about a word, one line each."""
    if word in RETIRED:
        return [f'{word} was dropped. Now say {RETIRED[word]}.']
    if word in WORDS:
        x = WORDS[word]
        out = [f'{word} ({x["say"]}): {x["meaning"]}']
        if 'now' in x:
            out.append(f'This is an older word. {x["now"]} does the job: {WORDS[x["now"]]["say"]}')
        return out+([x['note']] if 'note' in x else [])
    bases = {w: 1 for w, x in WORDS.items() if x['kind'] in ('word', 'older', 'joined')}
    found = [p for p in M.parse(word, bases)]
    if found:
        out = [f'{word} ({say(word)}) is Auma, because you can build it:']+[f'  {M.say(p)}, from {p[1]}: {WORDS[p[1]]["meaning"]}' for p in found]
        return out+(['It comes apart more than one way. If your friend looks puzzled, say it in full.'] if len(found) > 1 else [])
    if '-' in word.strip('-') and all(p in WORDS or '-'+p in WORDS for p in word.split('-')):
        return [f'{word} ({say(word)}) is Auma. It is joined with hyphens:']+[f'  {p}: {(WORDS.get("-"+p) if i and "-"+p in WORDS else WORDS[p])["meaning"]}' for i, p in enumerate(word.split('-'))]
    if not word:
        return ['Type a word after word.py, like: python3 word.py salama']
    if not re.fullmatch('[abdefghijklmnoprstuvwyz]{2,}', word) or not set(word) & set('aeiou'):
        return [f'{word} can’t be an Auma word. Use the letters a to z without c, q or x, and at least one vowel.']
    near = sorted(w for w in C.WORDS if '-' not in w and holes.one_apart(w, word))
    wrong = [f.removeprefix(word+' is ') if f == f'{word} is hard' else f for f in holes.faults(word)]
    out = [f'{word} ({say(word)}) is free. Nobody has given it a meaning yet.']
    out.append('It has two consonants together or a hard ending. The soft sound is one consonant, one vowel.' if 'hard' in wrong else 'It has the soft sound.')
    out += [f'Watch out: {f}.' for f in wrong if f != 'hard']
    out.append(f'One letter away from: {", ".join(near)}.' if near else 'No other word is one letter away.')
    return out+['This says nothing about how it sounds in other languages. Ask somebody who speaks one.']


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print('\n'.join(look(sys.argv[1].lower())))
