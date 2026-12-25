"""Write ../HOLES.md from changes/2-holes.json, and check every pick and every candidate."""
from pathlib import Path
import json
import count as C
import machine as M
from clear import read
from heart import soft

OUT = Path(__file__).resolve().parents[1]
DATA = json.loads((OUT/'src/changes/2-holes.json').read_bytes())


def candidates(row):
    return [c.split(',')[0] for c in row[4].split(' | ') if c]


def one_apart(a, b):
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    a, b = sorted((a, b), key=len)
    return len(b)-len(a) == 1 and any(b[:i]+b[i+1:] == a for i in range(len(b)))


def faults(new):
    """Return what is wrong with a new word: its sound, a word that is there, or a form that sounds like something else."""
    others = {w for w in C.WORDS if '-' not in w and w != new}
    made = {w: b for b in others for p, w in M.forms(b).items() if sum(map(bool, p)) == 1}
    mine = [w for p, w in M.forms(new).items() if sum(map(bool, p)) <= 1]
    return ([] if soft(new) else [f'{new} is hard'])+[f'{w} is also {made.get(w, w)}' for w in mine if w in others or w in made]


if __name__ == '__main__':
    rows = DATA['holes']
    kinds = {k: [r for r in rows if r[2] == k] for k in ('built', 'back', 'phrase', 'new', 'open')}
    for r in kinds['new']:
        assert r[1] in DATA['words'] and not faults(r[1]), (r[1], faults(r[1]))
    for r in rows:
        if r[2] == 'open':
            continue
        assert all('unclear' not in x for x in read(r[5])), (r[5], read(r[5]))
    line = lambda r: f"| **{r[0]}** | **{r[1]}** | {r[3]} | {r[4].replace(' | ', '<br>') or 'none needed'} | `{r[5]}` {r[6]} |"
    head = ['| Idea | My pick | Why | Other candidates | Try it |', '| --- | --- | --- | --- | --- |']
    near = {r[1]: sorted(w for w in C.WORDS if '-' not in w and one_apart(w, r[1])) for r in kinds['new']}
    M.save(OUT/'HOLES.md', '\n'.join([
        '# Words for the holes', '',
        f'**{len(rows)} ideas were missing. {len(kinds["built"])} can be built from words that are there, {len(kinds["back"])} are words whose January meaning comes back, {len(kinds["phrase"])} is said in two words, {len(kinds["new"])} need a new word, and {len(kinds["open"])} are still open.** The open ones are on [LOOKING-FOR-SPEAKERS](LOOKING-FOR-SPEAKERS.md).', '',
        '**“I like” needs no new word.** It is `amala`: love, light. The biggest hole was made when that ending was taken out, and it closes when the ending comes back.', '',
        '- mi **amala** teo. I like tea.', '- mi **ama** tu. I love you.', '- mi **amara** tu. I love you deeply.', '',
        'To a person, `mi amala tu` is both “I like you” and “love ya”. That is on purpose. For “I’d like some water”, say `mi voli akwa`.', '',
        '**This changes what version 20 teaches.** There amala is unconditional love and sana is heal.', '',
        '## No new word needed', '', *head, *map(line, kinds['built']+kinds['back']+kinds['phrase']), '',
        '## New words', '', f'None of the {len(kinds["new"])} comes from a Romance language.', '', *head, *map(line, kinds['new']), '',
        '## Still open', '', '| Idea | What went wrong | Other candidates |', '| --- | --- | --- |', *(f"| **{r[0]}** | {r[3]} | {r[4].replace(' | ', '<br>')} |" for r in kinds['open']), '',
        '## What was checked', '',
        '- **By program:** each new word keeps the soft sound, is free, and none of its forms with one piece is spelled like another word. One letter from another word: '+('; '.join(f'{w} from {", ".join(n)}' for w, n in near.items() if n) or 'none')+'.',
        '- **By program, with lists that are not in this folder:** no hit in the rude-word lists I have. They miss a lot. They found nothing wrong with `ikuti` and `asiki` either.',
        '- **By two fresh AI readers, by ear:** after what they found I dropped four of my first picks, `walau`, `ikuti`, `moe` and `asiki`. What they found in the others is in the table.',
        '- **[read]** marks a meaning I looked up on 25 December 2026. The rest is what I know, and it can be wrong. **No native speaker has been asked.**', '',
        '## What it doesn’t settle', '',
        '- `amala` and `amara` differ by l and r. “I like you” heard as “I love you deeply” will happen. The heart keeps both endings, so this is the price.',
        '- `ingawa` joins two claims. The strict form says the same from the other end, with [bado](BACK.md).',
        f'- The {len(kinds["new"])} new words make the list to learn longer by {len(kinds["new"])}.', ''])+'\n')
    print({k: len(v) for k, v in kinds.items()}, near)
