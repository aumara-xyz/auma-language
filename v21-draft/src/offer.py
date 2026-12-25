"""Write ../OFFER.md: the changes to the heart that wait for Peter, tried out without switching them on."""
from pathlib import Path
import json
import count as C
import machine as M
from heart import number, soft
from clash import clashes, words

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
    bases = words()
    was = len(clashes(bases))
    M.BUILDER['sa'] = M.BUILDER.pop('ina')
    now = len(clashes(bases))
    M.BUILDER['ina'] = M.BUILDER.pop('sa')
    M.save(OUT/'OFFER.md', '\n'.join([
        '# One change that waits for Peter', '',
        '*Ready, tried out, and **not switched on**. All of it is in the [heart](HEART.md), so only Peter’s own words can turn it on.*', '',
        '## -sa for the quality of a thing, in place of -ina', '',
        f'- Built words that sound like another word: **{was} with -ina, {now} with -sa**.',
        '- The one exception in the machine goes away. `hapisa` is happiness, `hapina` stays content for good.',
        '- It also ends `kamina`, an insult in Hindi and Urdu.',
        '- The cost: `bonina` and `sabina` become `bonasa` and `sabesa`. And -ina was Peter’s sound.', '',
        '**I recommend it.** So does Gemini, and Grok’s imagined learner quit over that exception.', '',
        '## Feeling words', '', '| Now | On offer | From | Why |', '| --- | --- | --- | --- |',
        *(f"| {old} | {'**'+x[0]+'**' if x[0] else 'open'} | {x[1]} | {x[2]} |" for old, x in OFFER['feelings'].items()), '',
        '## Number words that fit the soft sound', '', '| Now | On offer | From |', '| --- | --- | --- |', *(f'| {old} | **{x[0]}** | {x[1]} |' for old, x in OFFER['numbers'].items()), '',
        'All 1,000 numbers from 0 to 999 still come out different. The cost: kuatro and heksa are one day old in version 20, and Spanish and Italian speakers lose two words they know on sight. **I would wait with these** until people outside Europe have counted out loud with both.', '',
        '*Every word on offer is soft and free. No native speaker has been asked.*', ''])+'\n')
    print(was, now)
