"""Build and take apart Auma words with ten pieces.

    python3 machine.py hapira            take a word apart
    python3 machine.py --all sana        show every word one base can make

One word = one front piece at most, the base word, one strength at most, one builder at most.
A front piece changes nothing. A back piece that starts with a vowel (-ari, -ina) takes the place of the last vowel.
A word that ends in -i does not take -ina, because hapi + -ina would sound like hapi + -na. The plain word names the quality.
"""
from pathlib import Path
import json
import os
import sys

FRONT = dict(ma='make it so', re='again', no='the opposite', ori='back to how it was')
STRENGTH = dict(la='light', ra='deep', na='lasting')
BUILDER = dict(ari='someone who', ina='the quality of', tano='the place of')
VOWELS = 'aeiou'


def save(path, text):
    """Write a file in one step, and only when it changed, so that nobody reading it at that moment finds it empty."""
    path = Path(path)
    if not path.exists() or path.read_text() != text:
        new = path.with_name(f'.{path.name}.{os.getpid()}')
        new.write_text(text)
        os.replace(new, path)


def glue(word, piece):
    """Add a piece at the back. A piece that starts with a vowel takes the place of the word's last vowel."""
    return word[:-1]+piece if piece[0] in VOWELS and word[-1] in VOWELS else word+piece


def build(base, front='', strength='', builder=''):
    if builder == 'ina' and not strength and base[-1] == 'i':
        raise ValueError(f'{base} names its own quality. {base}ina would sound like {base} + na.')
    word = base
    for piece in (strength, builder):
        word = glue(word, piece) if piece else word
    # ma + akurata: a hyphen, and a small gap in speech, or the two vowels run together.
    return front+('-' if front and front[-1] == word[0] else '')+word


def forms(base):
    """Every word one base can make, with the parts that made it: 5 x 4 x 4 = 80, the base included (75 for a word in -i)."""
    return {(f, s, b): build(base, f, s, b) 
            for f in ('', *FRONT) for s in ('', *STRENGTH) for b in ('', *BUILDER)
            if not (b == 'ina' and not s and base[-1] == 'i')}


def parse(word, bases):
    """All ways to take a word apart. More than one answer is a fault in the language."""
    return [(f, base, s, b) for base in bases if base[:-1] in word
            for (f, s, b), made in forms(base).items() if made == word]


def say(parts):
    f, base, s, b = parts
    return ' + '.join(x for x in (f and f'{f}- ({FRONT[f]})', base, s and f'-{s} ({STRENGTH[s]})', b and f'-{b} ({BUILDER[b]})') if x)


def load():
    return json.loads((Path(__file__).resolve().parents[1]/'words.json').read_bytes())


if __name__ == '__main__':
    words = load()['words']
    if sys.argv[1:2] == ['--all']:
        for parts, w in forms(sys.argv[2]).items():
            print(w, '=', say((parts[0], sys.argv[2], *parts[1:])))
    elif len(sys.argv) == 2:
        found = parse(sys.argv[1], words)
        print('\n'.join(say(p) for p in found) or 'Not built from any word in the draft.')
    else:
        sys.exit(__doc__)
