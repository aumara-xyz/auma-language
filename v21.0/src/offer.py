"""Write ../OFFER.md: spellings that are still open, tried out without switching them on."""
from pathlib import Path
import json
import count as C
import machine as M
from heart import number, soft

OUT = Path(__file__).resolve().parents[1]
OFFER = json.loads((OUT/'src/offer.json').read_bytes())


def faults():
    """Return what is wrong with the words on offer: a hard sound, a word that is taken, or numbers that fall together."""
    out = []
    picks = [(old, x[0]) for part in ('feelings', 'numbers') for old, x in OFFER[part].items() if x[0]]
    for old, new in picks:
        out += [f'{new} is hard'] if not soft(new) else []
        out += [f'{new} is taken'] if new in C.WORDS else []
    digits = [OFFER['numbers'].get(w, [w])[0] for w in 'nula un du tri kuatro han heksa seti soka suna des sento'.split()]
    if len({tuple(number(n, digits)) for n in range(1000)}) != 1000:
        out.append('two numbers sound the same')
    return out


if __name__ == '__main__':
    assert not faults(), faults()
    M.save(OUT/'OFFER.md', '\n'.join([
        '# Spellings that are still open', '',
        '*Tried out, and **not in version 21**. The [heart](HEART.md) lets a spelling move and never a meaning. The people who speak Auma can settle these.*', '',
        '## A feeling word', '', '| Now | On offer | From | Why |', '| --- | --- | --- | --- |',
        *(f"| {old} | {'**'+x[0]+'**' if x[0] else 'open'} | {x[1]} | {x[2]} |" for old, x in OFFER['feelings'].items()), '',
        '## Number words that fit the soft sound', '', '| Now | On offer | From |', '| --- | --- | --- |', *(f'| {old} | **{x[0]}** | {x[1]} |' for old, x in OFFER['numbers'].items()), '',
        'All 1,000 numbers from 0 to 999 still come out different. The cost: kuatro and heksa are one day old in version 20, and Spanish and Italian speakers lose two words they know on sight. **Leave these** until people outside Europe have counted out loud with both.', '',
        '*Every word on offer is soft and free. No native speaker has been asked.*', ''])+'\n')
    print('nothing wrong with the words on offer')
