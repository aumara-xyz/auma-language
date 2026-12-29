"""AUMA.md: the whole language on one page. The rules are cut from the pages of this edition, the words come from its data.
subjects.txt says under which subject a word stands. Nothing here adds a rule, a word or a meaning."""
from pathlib import Path
import re
import machine as M
import spec as S

OUT = Path(__file__).resolve().parents[1]
HERE = {'FOUNDATION.md': '#the-rules', 'MACHINE.md': '#ten-pieces-and-any-word', 'FEELINGS.md': '#the-feelings', 'KNOWING.md': '#how-you-know', 'QUESTIONS.md': '#small-questions'}
# Remarks about how a rule came to be. They stay on the page they come from.
CUT = {'MACHINE.md': [' January said it like this: “Suffixes are productive and valid even if derived forms are not explicitly listed.”', ' January had 12.', ' 31 of them are written out in [FEELINGS](FEELINGS.md).', ' new, see'],
       'FEELINGS.md': ['New in version 21. '],
       'KNOWING.md': [' Version 20 taught it on day 84. The [first week](WEEK-ONE.md) has it on day 4.', ' Teach that on the same day as intu.'],
       'FOUNDATION.md': [' *(turned around in 21)*', ' **New:**', ' [How they join](MACHINE.md)', ' [More](KNOWING.md)']}
# On one page the questions are no longer on a page of their own.
SWAP = {'FOUNDATION.md': {'have [a page of their own](QUESTIONS.md). So do [all the words that sound alike](MISHEARD.md), worst first.': 'are [further down](QUESTIONS.md). [All the words that sound alike](MISHEARD.md) have a page of their own, worst first.'}}


def subjects():
    lines = [x for x in (OUT/'src/subjects.txt').read_text().splitlines() if x and x[0] != '#']
    return {name: words.split() for name, words in (x.split(': ', 1) for x in lines)}


def anchor(heading):
    """The name GitHub gives a heading."""
    return '#'+re.sub(r'[^\w\- ]', '', heading.lower()).replace(' ', '-')


def source(name):
    text = (OUT/name).read_text()
    for bit, other in {**dict.fromkeys(CUT.get(name, []), ''), **SWAP.get(name, {})}.items():
        assert bit in text, (name, bit)
        text = text.replace(bit, other)
    return text


def cut(name, heading, level=3, title=None):
    """One part of a page, up to the next heading that is as big, with its links made to work from here."""
    text = source(name)
    found = re.search(rf'^(#+) (?:\d+\. )?{re.escape(heading)}$', text, re.M)
    assert found, (name, heading)
    rest = text[found.end():]
    end = re.search(rf'^#{{1,{len(found[1])}}} ', rest, re.M)
    body = rest[:end.start() if end else None].strip()
    if level:
        body = f'{"#"*level} {title or heading}\n\n{body}'
    return link(body)


def link(text):
    def to(m):
        name, path = m.groups()
        return '['+(name.lower().replace('-', ' ') if name.isupper() else name)+']('+(path if '://' in path or path[0] == '#' else path[3:].removeprefix('AUMA.md') if path.startswith('../') else HERE.get(path) or 'v21.0/'+path)+')'
    return re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', to, text)


def small_helpers():
    """From BACK.md: what each one says, where it stands, and how it is used."""
    out = []
    for part in re.split(r'^## ', source('BACK.md'), flags=re.M)[1:]:
        head, where, uses = part.split('\n\n')[:3]
        assert where.startswith('**Where it stands:**') and uses.startswith('- '), head
        out += [f'### {head}', '', where, '', uses, '']
    return link('\n'.join(out).strip())


def page(ed, say, cell, gone):
    by = {x['word']: x for x in ed['words']}
    row = lambda w: f'| **{w}** | {by[w]["say"]} | {cell(by[w])} |'
    table = ['| Word | Say | Meaning |', '| --- | --- | --- |']
    groups, n = subjects(), ed['count']
    older = [x['word'] for x in ed['words'] if x['kind'] == 'older']
    pieces = [*(f'| **-{p}** | {say(p)} | {x} |' for p, x in {**M.STRENGTH, **M.BUILDER}.items()), *(f'| **{p}-** | {say(p)} | {x} |' for p, x in M.FRONT.items())]
    first = [w for d in ed['week'] for w in d['words']]
    out = ['# Auma', '',
           '**The whole language on one page.** Version 21.0: how it sounds, the rules, the endings, the feelings, how you know, the numbers, and every word with its meaning.', '',
           f'You don’t need all of it. [The first week](v21.0/WEEK-ONE.md) uses {len(first)} words. **Nobody has tried it yet:** no learner, no native speaker. The pattern holds, the words can still change while people use them.', '',
           '[How it sounds](#how-it-sounds) · [The rules](#the-rules) · [The endings](#the-endings) · [The feelings](#the-feelings) · [How you know](#how-you-know) · [Numbers, clock and calendar](#numbers-clock-and-calendar) · [Small helpers](#small-helpers) · [Small questions](#small-questions) · [The words](#the-words)', '',
           '## How it sounds', '',
           cut('FOUNDATION.md', 'One letter, one sound'), '',
           cut('FOUNDATION.md', 'Lean on the next-to-last vowel'), '',
           cut('FOUNDATION.md', 'When the line is bad'), '',
           '## The rules', '']
    for rule in ('Who, does, what', 'Count and point before, describe after', 'One or many', 'di joins an owner', 'ke opens a sentence inside a sentence', 'Asking', 'no denies what comes right after it',
                 'Time goes before the action', 'Turn it around with -iva', 'More and less'):
        out += [cut('FOUNDATION.md', rule), '']
    out += ['## The endings', '',
            '### Ten pieces, and any word', '',
            '| Piece | Say | What it does |', '| --- | --- | --- |', *pieces, '',
            link(re.search(r'^Learn a piece once.*$', source('FOUNDATION.md'), re.M)[0]), '',
            link('\n\n'.join(re.findall(r'^\*\*(?:Order|Joining):\*\*.*$', source('MACHINE.md'), re.M))), '',
            f'**no-** goes on {S.SPEC["noGoesOn"]}. **ori-** goes {S.SPEC["oriGoesOn"]}.', '',
            cut('MACHINE.md', 'Where the strengths may go'), '',
            '### Three more endings', '', *table, *(row(x['word']) for x in ed['words'] if x['kind'] == 'ending'), '',
            cut('FOUNDATION.md', 'Brand new words come from use'), '',
            '## The feelings', '', cut('FEELINGS.md', 'One feeling, four strengths', 0).split('\n## ')[0].strip(), '',
            '## How you know', '', cut('FOUNDATION.md', 'Say how you know', 0), '',
            cut('KNOWING.md', 'The starts'), '', cut('FEELINGS.md', 'The same three on how you know'), '',
            cut('KNOWING.md', 'Passing it on'), '', cut('KNOWING.md', 'An AI, a camera, a sensor'), '',
            '## Numbers, clock and calendar', '', '| Word | Say | Number |', '| --- | --- | --- |',
            *(row(w) for w in ('nula', 'un', 'du', 'tri', 'kuatro', 'han', 'heksa', 'seti', 'soka', 'suna', 'des', 'sento', 'mila', 'milona', 'bilona', 'trilona')), '',
            cut('FOUNDATION.md', 'Numbers without an end'), '', cut('FOUNDATION.md', 'Clock and calendar'), '',
            '## Small helpers', '', small_helpers(), '',
            '## Small questions', '', link(re.search(r'^> .*$', source('QUESTIONS.md'), re.M)[0]), '']
    for q in re.findall(r'^## (.*)$', source('QUESTIONS.md'), re.M):
        out += [cut('QUESTIONS.md', q), '']
    out += ['## What you can count on', '', cut('FOUNDATION.md', 'What you can count on', 0), '',
            '## What we know is missing', '', cut('FOUNDATION.md', 'What we know is missing', 0), '',
            '## The words', '',
            f'{n["word"]:,} words to learn, and the ones that numbers and pieces make from them. If a word you want isn’t here, [build it](#the-endings) or [ask for one](v21.0/GROW.md).', '',
            '- Lean on the part in capitals. A wrong lean is never a mistake.',
            '- **Built** words come apart into pieces. You can build many more, and they count right away.',
            '- A few words may sound bad in a language we don’t know. [Tell us](https://github.com/aumara-xyz/auma-language/issues/new?template=went-wrong.yml).', '',
            ' · '.join(f'[{g}]({anchor(g)})' for g in groups), '']
    for name, words in groups.items():
        out += [f'### {name}', '', *table, *map(row, words), '']
    out += ['## Older words', '', f'{len(older)} words that are still understood. You don’t need to learn them, because another word does the job.', '', *table, *map(row, older), '',
            '## Dropped spellings', '', 'You may still meet these in older texts. They never come back with another meaning.', '', '| Before | Now say |', '| --- | --- |', *(f'| {a} | **{b}** |' for a, b in sorted(gone.items())), '',
            '---', '',
            'Learn it a day at a time: [the first week](v21.0/WEEK-ONE.md). Read it: [eight short stories](v21.0/READERS.md). Shape it: [how a word gets in, changes and fades](v21.0/GROW.md).', '',
            'Made by Peter Viviani, with AI. [CC BY-SA 4.0](LICENSE). What you say, write, sing or film in Auma is yours.']
    return '\n'.join(out)+'\n'
