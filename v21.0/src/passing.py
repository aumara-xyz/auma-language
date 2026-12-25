"""How a claim changes when somebody passes it on. The rules are in ../KNOWING.md.

    pass_on('nuna', 'Nami')  ->  'uditora de Nami'
"""
import machine as M
from spec import KNOW

STAIRS = ['nuna', 'uditora', 'udito', 'uditola']
SEVERAL = {'e', 'o', 'tota', 'molta', 'kelka', 'poka', 'ambi'}
US = {'mi', 'tu', 'ta', 'we', 'mili', 'tuli', 'tali'}


def source(teller):
    """Say what stands behind a name: 'one', 'kept' (persona), 'several', 'us' (tu, we ...) or None."""
    words = (teller or '').split()
    if not words:
        return None
    if SEVERAL & set(words):
        return 'several'
    if teller.lower() == 'persona':
        return 'kept'
    return 'us' if teller in US else 'one'


def split(start):
    """Return (word, strength, first teller or None) for a start such as 'uditora de Nami'."""
    word, _, teller = start.partition(' de ')
    word = word.replace('-', '')
    for base in (*KNOW, 'fabulo'):
        if word in {base, *(base+s for s in M.STRENGTH)}:
            return base, word[len(base):], teller.split(', de ')[0] or None
    raise ValueError(f'{start} is not a start')


def step(start):
    """Return the step a start stands on for somebody else, 0 at the top. None for fabulo.

    What was thought or felt stands at the bottom: nobody saw it and nobody was told it.
    """
    base, how, teller = split(start)
    if base == 'fabulo':
        return None
    if base in ('padi', 'intu'):
        return 3
    if base == 'nuna':
        return 0
    if how in ('la', 'na') or source(teller) in ('kept', 'several') or how == 'ra' and source(teller) != 'one':
        return 3
    return 1 if how == 'ra' else 2


def pass_on(start, teller, trail=False):
    """Return the start for repeating a claim heard from `teller`, who opened it with `start` ('' when they gave none).

    With trail=True the name before the teller is kept too, one name and no more.
    """
    if not start:
        return f'udito de {teller}'
    base, how, before = split(start)
    if base == 'fabulo':
        return f'fabulo de {teller}'
    if how == 'la' or step(start) == 3:
        return f'uditola de {teller}'
    if base == 'nuna':
        return f'uditora de {teller}'
    return f'udito de {teller}'+(f', de {before}' if trail and source(before) == 'one' else '')
