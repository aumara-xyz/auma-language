"""How a claim changes when somebody passes it on. The rules are in ../KNOWING.md.

    pass_on('nuna', 'Nami')  ->  'uditora de Nami'
"""
import machine as M
from spec import KNOW

STAIRS = ['nuna', 'uditora', 'udito', 'uditola']


def split(start):
    """Return (word, strength, first teller or None) for a start such as 'uditora de Nami'."""
    word, _, teller = start.partition(' de ')
    word = word.replace('-', '')
    for base in (*KNOW, 'fabulo'):
        if word in {base, *(base+s for s in M.STRENGTH)}:
            return base, word[len(base):], teller.split(', de ')[0] or None
    raise ValueError(f'{start} is not a start')


def step(start):
    """Return the step a start stands on, 0 at the top, or None where the stairs do not apply."""
    base, how, teller = split(start)
    if base not in ('nuna', 'udito'):
        return None
    if base == 'nuna':
        return 0
    if how in ('la', 'na') or how == 'ra' and not teller:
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
    if how == 'la' or before == 'persona' or step(start) == 3:
        return f'uditola de {teller}'
    if base == 'nuna':
        return f'uditora de {teller}'
    return f'udito de {teller}'+(f', de {before}' if trail and before else '')
