"""Check a proposed word against the whole dictionary before anyone falls in love with it.

    python3 v19.1/src/new_word.py lanterna

A clean result means only that a person can start looking. It never accepts a word.
"""
from itertools import combinations
from pathlib import Path
import json
import re
import sys

HERE = Path(__file__).resolve().parents[1]
LETTERS = set('abdefghijklmnoprstuvwyz')
VOWELS = set('aeiou')

# Sounds that commonly fall together for speakers of these first languages. Approximate, from general
# descriptions of each language. No listening test has been run.
EARS = {
    'Arabic': dict(p='b', v='f', o='u', e='i'),
    'French': dict(h=''),
    'Hindi': dict(w='v', f='p', z='j'),
    'Japanese': dict(l='r', v='b'),
    'Korean': dict(l='r', f='p', v='b', z='j'),
    'Mandarin': dict(b='p', d='t', g='k', v='w'),
    'Russian': None,  # An o outside the beat sounds like a.
    'Spanish': dict(v='b', z='s'),
}


def beat(word):
    """Index of the vowel that carries the beat, or None for a word of one vowel."""
    at = [i for i, ch in enumerate(word) if ch in VOWELS]
    return at[-2] if len(at) > 1 else None


def heard(word, ear):
    if EARS[ear] is None:
        keep = beat(word)
        keep = word.find('o') if keep is None else keep
        return ''.join('a' if ch == 'o' and i != keep else ch for i, ch in enumerate(word))
    return ''.join(EARS[ear].get(ch, ch) for ch in word)


def slid(word):
    """The word with every glide written as a vowel. Two words may never differ only by this."""
    return word.replace('w', 'u').replace('y', 'i')


def distance(a, b):
    row = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            new.append(min(new[-1]+1, row[j]+1, row[j-1]+(x != y)))
        row = new
    return row[-1]


def check(word, taken, retired=()):
    """Return the list of reasons to stop. An empty list means no machine-visible problem."""
    out = []
    if not word or set(word)-LETTERS:
        return ['Use only the 23 Auma letters, small: '+' '.join(sorted(LETTERS))]
    if word in taken:
        return ['The word exists already.']
    if word in retired:
        return ['This spelling was used before with another meaning. Retired spellings never come back.']
    if len(word) < 5:
        out.append('Too short. Nine in ten four-letter words already sit one letter from another word. Use five or more.')
    if word[-1] not in VOWELS | {'n', 's'}:
        out.append('End in a vowel, n or s.')
    if re.search('[^aeiou]{3}', word):
        out.append('Three consonants together are hard for most of the world. Use two at most.')
    if re.search(r'([a-z])\1', word):
        out.append('No doubled letters.')
    close = sorted(t for t in taken | set(retired) if distance(word, t) == 1)
    if close:
        out.append('One letter away from: '+', '.join(close))
    same = sorted(t for t in taken if slid(t) == slid(word))
    if same:
        out.append('Only a glide keeps it apart from: '+', '.join(same))
    for ear in EARS:
        same = sorted(t for t in taken if t != word and heard(t, ear) == heard(word, ear))
        if same:
            out.append(f'A {ear} speaker may hear the same word as: '+', '.join(same))
    return out


def crowding(tokens):
    """How full is the space of short words? Used by the release report."""
    words = sorted(tokens)
    near = {}
    for a, b in combinations(words, 2):
        if abs(len(a)-len(b)) < 2 and distance(a, b) == 1:
            near.setdefault(a, set()).add(b)
            near.setdefault(b, set()).add(a)
    pairs = sum(map(len, near.values()))//2
    share = {}
    for size in range(4, 9):
        group = [w for w in words if len(w) == size]
        share[size] = [sum(w in near for w in group), len(group)]
    merged = {}
    for ear in EARS:
        groups = {}
        for w in words:
            groups.setdefault(heard(w, ear), []).append(w)
        merged[ear] = sorted(g for g in groups.values() if len(g) > 1)
    return dict(oneLetterPairs=pairs, sharesByLength=share, merged=merged)


def load():
    canon = json.loads((HERE/'auma-canon-v19.1.json').read_bytes())
    taken = {x['token'].strip('-') for x in canon['vocab']}
    return taken, set(canon['foundation']['retiredSpellings'])-taken


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    stops = check(sys.argv[1], *load())
    print('\n'.join('✗ '+x for x in stops) if stops else
          '✓ No problem a machine can see.\n'
          'Now a person has to ask:\n'
          '1. Can you already say it with words everyone has?\n'
          '2. Is it rude, sacred or a brand in Arabic, Bengali, French, German, Hindi, Indonesian, Japanese, Korean, '
          'Mandarin, Polish, Portuguese, Russian, Spanish, Swahili or Turkish? Ask people who grew up with them.\n'
          '3. Did two strangers understand it in a sentence?')
    sys.exit(bool(stops))
