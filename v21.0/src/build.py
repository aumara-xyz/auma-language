"""Build edition 21.0 from version 20's dictionary and the changes in changes/. Writes the data files, DICTIONARY.md, READERS.md
and RELEASE-NOTES.md. Version 20 is only read.

    python3 build.py           write
    python3 build.py --check   say what is out of date, write nothing
"""
from pathlib import Path
import json
import re
import sys
import count as C
import machine as M
import spec as S
import week as W

OUT = Path(__file__).resolve().parents[1]
OLD = json.loads((OUT.parent/'v20.0/auma-canon-v20.0.json').read_bytes())
FORTY = json.loads((OUT.parent/'v20.0/changes.json').read_bytes())['renamed']
STORIES = json.loads((OUT.parent/'v20.0/readers-v3.1.json').read_text().replace(' — ', ', '))
WAS = {x['token']: x for x in OLD['vocab']}
RENAMED = {'ira': 'ikari', 'bora': 'bosani', 'proda': 'fiero', 'feka': 'tazga', 'abri': 'buka'}
MERGED = {'beta': 'buka', 'ruma': 'sonia', 'itino': 'iti', 'prova': 'masuro'}
# Spellings that went before version 20, for looking up. Version 20's own forty are read from its changes.json.
EARLIER = dict(deja='suda', agon='ante', skirvi='skrivi', lingua='lingwa', despues='pos', siti='tirsta', justa='te', pasuna='pasa', nu='nau', todi='bado')
SWEAR = ('tazga', 'damu', 'skata', 'skota')
# What a built word says, where version 20's word for it was only a thing or only an action.
BOTH = {'orisana': 'get well again, healing', 'maklara': 'explain, explanation', 'masuro': 'make sure, confirm', 'reusa': 'use again', 'finasa': 'an end, being over',
        'malura': 'very bad, evil', 'ikarira': 'furious', 'amira': 'a dear friend', 'mavela': 'show', 'noforta': 'weak'}
MEANING = {'teni': 'have, hold', 'klara': 'clear, in your head or in words. At the front: of course', 'proba': 'try, test',
           '-iva': 'done to: koka-iva, cooked', '-imo': 'first, second and so on: un-imo', '-li': 'more than one, on six words only',
           'ama': 'love, care', 'sana': 'healthy', 'kori': 'kind', 'brani': 'brave', 'amala': 'love ya, I like', 'amara': 'I love you deeply', 'amana': 'I am devoted to you',
           'fabulo': 'it never happened (a story, a joke, a made-up picture)', 'nuna': 'I was there', 'udito': 'someone told me', 'padi': 'I worked it out', 'intu': 'I just feel it',
           'korigo': 'I was wrong, a correction', 'moga': 'might. In front of a sentence, a wish: may', 'tazga': 'a burst of strong feeling, like fuck', 'fota': 'take a photo', 'mili': 'we, without you', 'we': 'we, and you are with us'}
NOTE = {'huga': 'In Bangladesh a rude word is one vowel away. We are looking for a Bengali speaker who can tell us how it sounds.',
        'tazga': 'It adds heat and no meaning. Put it right before the word it heats up, and before the no if there is one.'}
CUE = dict(a='ah', e='eh', i='ee', o='oh', u='oo')
PAIRS = ('kr', 'tr', 'pr', 'br', 'gr', 'dr', 'fr', 'kl', 'pl', 'bl', 'gl', 'fl')
STORY = {'penso neda': 'pensa neda', 'mama dona amala': 'mama dona amara'}
STORY_EN = {'Mother gives unconditional love.': 'Mother gives deep love.'}


def say(word):
    """How to say it, with the beat in capitals: 'salama' is 'sah-LAH-mah'."""
    if not set(word) & set(CUE):
        return {'hm': 'hmm', 'sh': 'shh'}[word]
    out = []
    for part in word.strip('-').split('-'):
        spots, starts = [i for i, ch in enumerate(part) if ch in CUE], [0]
        for a, b in zip(spots, spots[1:]):
            between = part[a+1:b]
            starts.append(b if not between else a+1 if between in PAIRS or len(between) == 1 else a+2)
        beats = [re.sub(r'g(?=ee|eh)', 'gh', ''.join(CUE.get(ch, ch) for ch in part[s:e])) for s, e in zip(starts, [*starts[1:], len(part)])]
        if len(beats) > 1:
            beats[-2] = beats[-2].upper()
        out.append('-'.join(beats))
    return ' '.join(out)


def built_from(parts):
    return ' + '.join(p+'-' if p in M.FRONT else '-'+p if p in {*M.STRENGTH, *M.BUILDER} else p for p in parts)


def dictionary():
    """Every word: the ones to learn, the ones that are built, and the older ones that a shorter list no longer needs."""
    _, table, learn, _, joined, grammar = C.work()
    week = {w: n for n, (_, new, _, _) in enumerate(W.DAYS, 1) for w in new.split()}
    out, number = [], len(WAS)
    back = {new: old for old, new in RENAMED.items()}
    for w, x in WAS.items():
        if w in RENAMED or w in MERGED:
            continue
        out.append(dict(word=w, id=x['id']))
    out += [dict(word=new, id=WAS[old]['id'], was=old) for new, old in back.items()]
    for w in C.WORDS:
        if w not in WAS and w not in back:
            number += 1
            out.append(dict(word=w, id=f'A{number:04}', new=True))
    for x in out:
        w = x['word']
        x['say'] = say(w)
        x['meaning'] = MEANING.get(w, C.WORDS.get(w, '')).replace(' — ', ', ')
        made = table.get(w)
        x['kind'] = 'ending' if w[0] == '-' else 'older' if made and made['now'] != w else 'built' if made else 'number' if '-' in w else 'joined' if w in joined else 'word'
        if made and made['now'] != w:
            x['now'] = made['now']
        elif made:
            x['parts'] = made['parts']
        if w in WAS and x['kind'] != 'older' and w in {**C.CHANGES[0]['words'], 'kori': 0, 'sana': 0, 'amala': 0, 'amara': 0, 'amana': 0} and w != 'sonia':
            x['meantInVersion20'] = WAS[w]['translation']
        if w in week:
            x['week1Day'] = week[w]
        if w in SWEAR:
            x['swearWord'] = True
        if w in NOTE:
            x['note'] = NOTE[w]
    have = {x['word'] for x in out}
    for w, x in table.items():
        if x['now'] not in have:
            out.append(dict(word=x['now'], say=say(x['now']), meaning=BOTH.get(x['now'], C.WORDS[w]), kind='built', parts=x['parts']))
            have.add(x['now'])
    return sorted(out, key=lambda x: x['word'].strip('-'))


def dropped(words):
    """Every spelling that is gone, with the word to say today."""
    by = {x['word']: x for x in words}
    out = {}
    for old, new in {**EARLIER, **FORTY}.items():
        new = {**RENAMED, **MERGED}.get(new, new)
        out[old] = by[new].get('now', new)
    return out


def stories():
    """Version 20's eight stories, in the words of version 21."""
    swap = {w: x['now'] for w, x in C.work()[1].items() if x['now'] != w and w != 'uno'} | RENAMED | MERGED
    out = []
    for r in STORIES['readers']:
        lines = []
        for x in r['lines']:
            a, e = x['a'], x['e']
            for old, new in STORY.items():
                a = a.replace(old, new)
            for old, new in STORY_EN.items():
                e = e.replace(old, new)
            lines.append(dict(a=re.sub('[a-z]+', lambda m: swap.get(m[0], m[0]), a), e=e))
        out.append(dict(id=r['id'], title=re.sub('[a-z]+', lambda m: swap.get(m[0], m[0]), r['title']), titleEn=r['titleEn'], intro=r['intro'], lines=lines, followUp=r['followUp']))
    return out


def edition():
    spec = json.loads(json.dumps({k: v for k, v in S.SPEC.items() if k not in ('softCore', 'softToday')}))
    words = dictionary()
    kinds = {k: sum(x['kind'] == k for x in words) for k in ('word', 'number', 'joined', 'ending', 'built', 'older')}
    return dict(version='canon-v21.0', revision=2, date='2026-12-25', status='open edition', license='CC BY-SA 4.0',
                note='The pattern holds, the words are free to change with use. No learner, no native speaker and no Deaf signer has tried it yet.',
                design=spec, count=kinds, words=words, retired=[dict(word=w, id=WAS[w]['id'], now=n) for w, n in {**RENAMED, **MERGED}.items()], retiredEarlier=dropped(words),
                week=[dict(day=n, title=t, words=new.split(), pieces=more.split(), say=[dict(zip(('auma', 'english'), x.split('|'))) for x in lines]) for n, (t, new, more, lines) in enumerate(W.DAYS, 1)])


def dictionary_page(ed):
    def cell(x):
        bits = ['**Swear word.** '+x['meaning'] if x.get('swearWord') else x['meaning']]
        if x['kind'] == 'older':
            bits.append(f'*Older. Now say* **{x["now"]}**')
        elif x['kind'] == 'built':
            bits.append(f'*Built:* {built_from(x["parts"])}')
        if 'meantInVersion20' in x:
            bits.append(f'*In version 20:* {x["meantInVersion20"]}')
        if 'note' in x:
            bits.append(x['note'])
        return '. '.join(b.rstrip('.') for b in bits)+('.' if len(bits) > 1 else '')
    n = ed['count']
    out = ['# The dictionary', '',
           f'**{n["word"]:,} words to learn, and ten pieces that build the rest.** You don’t need them all: [the first week](WEEK-ONE.md) uses {sum(len(d["words"]) for d in ed["week"])}. If a word you want isn’t here, [build it](MACHINE.md) or [ask for one](GROW.md).', '',
           '- Lean on the part in capitals. A wrong lean is never a mistake.',
           '- **Built** words come apart into pieces. They are here to show the pattern. You can build many more, and they count right away.',
           f'- **Older** words, {n["older"]} of them, are still understood. You don’t need to learn them, because another word does the job.',
           '- Each feeling also has a light, a deep and a lasting form: [FEELINGS](FEELINGS.md).',
           '- A few words may sound bad in a language we don’t know. [Tell us](https://github.com/aumara-xyz/auma-language/issues/new?template=went-wrong.yml).', '',
           '## The ten pieces', '', '| Piece | Say | What it does |', '| --- | --- | --- |',
           *(f'| **-{p}** | {say(p)} | {x} |' for p, x in {**M.STRENGTH, **M.BUILDER}.items()), *(f'| **{p}-** | {say(p)} | {x} |' for p, x in M.FRONT.items()), '',
           '## Three more endings', '', '| Word | Say | Meaning |', '| --- | --- | --- |']
    row = lambda x: f'| **{x["word"]}** | {x["say"]} | {cell(x)} |'
    out += [row(x) for x in ed['words'] if x['kind'] == 'ending']
    letter = ''
    for x in ed['words']:
        if x['kind'] == 'ending':
            continue
        if x['word'][0] != letter:
            letter = x['word'][0]
            out += ['', f'## {letter.upper()}', '', '| Word | Say | Meaning |', '| --- | --- | --- |']
        out.append(row(x))
    gone = {**{x['word']: x['now'] for x in ed['retired']}, **ed['retiredEarlier']}
    out += ['', '## Dropped spellings', '', 'You may still meet these in older texts. They never come back with another meaning.', '', '| Before | Now say |', '| --- | --- |', *(f'| {a} | **{b}** |' for a, b in sorted(gone.items()))]
    return '\n'.join(out)+'\n'


def readers_page(tales):
    out = ['# Eight short stories', '', 'The stories of version 20, in the words of version 21. The first is the easiest. Read one line, cover the English, then tell it back to each other.', '']
    for i, r in enumerate(tales, 1):
        out += [f'## {i}. {r["titleEn"]}', '', f'**{r["title"]}**', '', r['intro'], '', '| Auma | English |', '| --- | --- |', *(f'| {x["a"]} | {x["e"]} |' for x in r['lines']), '',
                f'**Talk about it.** {r["followUp"]["prompt"]}', '', '<details><summary>What to listen for</summary>', '', r['followUp']['listenFor'], '', '</details>', '']
    return '\n'.join(out).rstrip()+'\n'


def changes(ed):
    by = {x['word']: x for x in ed['words']}
    rank = lambda x: x['id']
    return dict(
        spelling=[dict(id=x['id'], old=x['was'], new=x['word'], meaning=x['meaning']) for x in sorted((x for x in ed['words'] if 'was' in x), key=rank)],
        merged=[dict(id=WAS[a]['id'], old=a, new=b, meaning=by[b]['meaning']) for a, b in MERGED.items()],
        meaning=[dict(id=x['id'], word=x['word'], before=x['meantInVersion20'], now=x['meaning']) for x in sorted((x for x in ed['words'] if 'meantInVersion20' in x), key=rank)],
        new=[dict(id=x['id'], word=x['word'], meaning=x['meaning']) for x in ed['words'] if x.get('new')],
        older=[dict(id=x['id'], old=x['word'], now=x['now'], meaning=WAS[x['word']]['translation']) for x in ed['words'] if x['kind'] == 'older'])


def notes_page(ch):
    origin = {w: y for c in C.CHANGES for w, y in c.get('from', {}).items()}
    holes = {r[1]: r[3].split('. ')[0] for r in C.CHANGES[1]['holes']}
    text = (OUT/'src/release-notes.md').read_text().replace('{MEANINGS}', str(len(ch['meaning']))).replace('{LESSONS}', str(len(C.touched()[1])))
    tables = dict(
        SPELLING=['| Before | Now | Meaning | Why |', '| --- | --- | --- | --- |', *(f'| {x["old"]} | **{x["new"]}** | {x["meaning"]} | {WHY[x["old"]]} |' for x in ch['spelling']+ch['merged'])],
        MEANING=['| Word | In version 20 | Now | For the old meaning say |', '| --- | --- | --- | --- |', *(f'| **{x["word"]}** | {x["before"]} | {x["now"]} | {INSTEAD[x["word"]]} |' for x in ch['meaning'])],
        NEW=['| Word | Meaning | Where it comes from |', '| --- | --- | --- |', *(f'| **{x["word"]}** | {x["meaning"]} | {origin.get(x["word"]) or holes.get(x["word"]) or FROM[x["word"]]} |' for x in ch['new'])],
        OLDER=['| Before | Now | Meaning |', '| --- | --- | --- |', *(f'| {x["old"]} | **{x["now"]}** | {x["meaning"]} |' for x in ch['older'])],
        COUNTS=[f'**In numbers:** {len(ch["spelling"]+ch["merged"])} words are spelled another way, {len(ch["meaning"])} mean something else, {len(ch["new"])} are new, and {len(ch["older"])} no longer have to be learned.'])
    for name, lines in tables.items():
        assert f'<!-- {name} -->' in text, name
        text = text.replace(f'<!-- {name} -->', '\n'.join(lines))
    return text


WHY = {'ira': 'irana, holding a grudge, means “of Iran” in several languages', 'bora': 'borana, a boredom that stays, is the name of a people in Ethiopia and Kenya',
       'proda': 'prodana, proud for good, means “sold” in several Slavic languages', 'feka': 'It was the English word in disguise. tazga is only Auma’s: no body, no sex, no god, no illness, no group of people in it',
       'abri': 'January’s word for open, with the soft sound', 'beta': 'The same idea as abri. One word is enough', 'ruma': 'The same idea twice',
       'itino': 'Out loud it is the same as `iti no`, this isn’t. Say iti for one or for many', 'prova': 'One sound from `proba`, try, and the same sound for many Spanish speakers'}
INSTEAD = {'kori': 'brani', 'sana': 'masana', 'suba': 'sub', 'sanatano': 'templo', 'tano': 'tera', 'timi': 'tempo', 'sorta': 'destina', 'susa': 'nomoda, not wet', 'amala': 'say it in words: `mi sempre ama tu`',
           'amara': 'say it in words: `mi ama tu e mi voli besa tu`', 'amana': 'say it in words: `we ama vila di we`'}
FROM = {'tari': 'January’s word', 'bado': 'Swahili bado, still'}


def pages():
    ed, tales = edition(), stories()
    ch = changes(ed)
    show = lambda x: json.dumps(x, ensure_ascii=False, indent=1)+'\n'
    return {'auma-canon-v21.0.json': show(ed), 'readers-v21.0.json': show(dict(version='readers-v21.0', canonVersion='canon-v21.0', readers=tales)), 'changes.json': show(ch),
            'DICTIONARY.md': dictionary_page(ed), 'READERS.md': readers_page(tales), 'RELEASE-NOTES.md': notes_page(ch)}


if __name__ == '__main__':
    late = []
    for name, text in pages().items():
        if '--check' in sys.argv:
            late += [] if (OUT/name).exists() and (OUT/name).read_text() == text else [name]
        else:
            M.save(OUT/name, text)
    if late:
        sys.exit('Out of date: '+', '.join(late))
    print('21.0 is built from its data')
