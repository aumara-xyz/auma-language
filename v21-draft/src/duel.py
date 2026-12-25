"""Write ../DUEL.md: January's words against today's. The picks are hand made, in duel.txt. The script counts and checks."""
from pathlib import Path
import collections
import json
import re
import count as C
import machine as M
from heart import soft

OUT = Path(__file__).resolve().parents[1]
ROWS = [[c.strip() for c in line.split('|')] for line in (OUT/'src/duel.txt').read_text().splitlines() if line and line[0] != '#']
FIRST_WEEK = 'ama kosa pali'.split()
IN_DRAFT = {'amala', 'amara', 'amana', 'sanatano'}


def strings(value):
    if isinstance(value, str):
        yield value.lower()
    elif isinstance(value, (dict, list)):
        for v in value.values() if isinstance(value, dict) else value:
            yield from strings(v)


def cost(words):
    """Return (lesson steps touched, all steps, days, reader lines touched, all reader lines)."""
    words, steps, total, days = set(words), 0, 0, set()
    has = lambda text: bool(words & set(re.findall('[a-z]+', text)))
    for day, lesson in C.CANON['lessons'].items():
        for step in lesson:
            total += 1
            if has(' '.join(strings(step))):
                steps += 1
                days.add(day)
    lines = list(strings(C.CANON['readers']))
    return steps, total, len(days), sum(map(has, lines)), len(lines)


def table(rows):
    mark = {'T': 'today', 'J': '**January**', '=': 'even'}
    return ['| Word | In January | Today | Better | Why |', '| --- | --- | --- | --- | --- |'] + [
        f"| **{w}**{'' if soft(w) else ' ⚠'} | {j}. *Now:* {now} | {t}. *Then:* {then} | {mark[p]} | {why} |" for w, j, now, t, then, p, why in rows]


if __name__ == '__main__':
    tally = collections.Counter(r[5] for r in ROWS)
    won = [r for r in ROWS if r[5] == 'J']
    gaps = [r for r in ROWS if r[2] == 'NO WORD']
    # What a move touches: the word itself, and the words that step aside for it.
    move = {r[0] for r in won} | {'beta', 'abri', 'hospitalo'}
    a, b = cost(move), cost({r[0] for r in ROWS})
    first = [r for r in ROWS if r[0] in FIRST_WEEK]
    rest = sorted((r for r in ROWS if r[0] not in FIRST_WEEK), key=lambda r: ('J=T'.index(r[5]), r[0]))
    M.save(OUT/'DUEL.md', '\n'.join([
        '# January’s words against today’s', '',
        '*Eleven of the twelve winners are back in this draft, as one change of their own: src/changes/1-january.json. `kori` waits for Peter, because it is in the heart.*', '',
        f'**{len(ROWS)} words kept their spelling and changed their meaning. Today’s meaning is better for {tally["T"]}, January’s for {tally["J"]}, and {tally["="]} are even.** I found no sign that Peter was asked before they changed.', '',
        '## What I can’t claim', '',
        '- These are one AI’s picks. No native speaker has seen them. [read] marks the few I looked up today. The rest is what I know of these languages, and it can be wrong.',
        '- **My test favours Spanish, Portuguese, Italian and French,** because the main question was “who would know this word?” and they have the most speakers near these spellings. January reached further. If reaching beyond Europe counts more, then `minu` drink, `kesi` cut, `tupa` close and `toka` speak also move to January. That is Peter’s choice to make.',
        '- **One rule decided many rows:** if moving a word leaves today’s idea with no word at all, I didn’t move it. The three love words are the exception, because the endings are Peter’s.',
        '- 22 more words were flagged by the script and only had their wording changed, like `kalma` relaxed and calm.', '',
        '## What happened', '',
        'The March meanings look like guesses from the sound of the word: `laka` sounds like *lacrima*, a tear, so it became cry. Good guesses, often. But a guess fits only its own word. **So some ideas were left with two words and others with none.**', '',
        f'## {len(gaps)} ideas January had a word for and today doesn’t', '',
        ', '.join(f'**{r[1]}** ({r[0]})' for r in gaps)+'.', '',
        'Three more were lost because the word itself vanished: **to like** (suki), **to follow** (seki), **curious** (kura). suki and seki can’t come back as they were: in Russian and Polish suki is an insult, and seki sits close to a Korean one. **Not having a word for “I like” is the biggest hole in version 20.** The draft offers a way to fill most of them, see [HOLES](HOLES.md).', '',
        '## The first week', '', *table(first), '',
        'The other first-week words either mean the same, like `mi` and `hapi`, or came later than January, like `voli`, `tabera` and `nuna`. `sana` is settled in the draft already. So **the first week doesn’t change.**', '',
        '## All the others', '', '*Now* is today’s word for January’s idea. *Then* is January’s word for today’s idea. ⚠ breaks the soft sound.', '', *table(rest), '',
        '## What it would cost', '',
        f'**Moving January’s {tally["J"]} winners back:** {a[0]} of {a[1]:,} lesson steps, on {a[2]} of 84 days, and {a[3]} of {a[4]} reader lines. {len(IN_DRAFT)} of the {tally["J"]} are in the draft already. The app reads the same list, so it follows. `kori` sits in the heart’s list of feelings as brave, so moving it needs Peter’s own words.', '',
        f'**Moving all {len(ROWS)} back:** {b[0]} steps on {b[2]} days, and {b[3]} reader lines. It would also make many of the {tally["T"]} harder to recognise.', '',
        '**My pick:** move January’s winners back, then find words for the holes, starting with “to like”. Lessons wait until the words are settled.', ''])+'\n')
    print(dict(tally), 'gaps', len(gaps), 'cost', a, b)
