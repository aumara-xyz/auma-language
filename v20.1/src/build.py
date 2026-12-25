"""Build edition 20.1 from the locked v19.0 files. Nothing in v19.0 is edited.

    python3 v20.1/src/build.py          write the edition
    python3 v20.1/src/build.py --check  compare without writing
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parent
BASE = ROOT/'v19.0'
sys.setrecursionlimit(5000)
sys.path[:0] = [str(HERE/'src'), str(BASE/'src'), str(ROOT/'tools')]

from foundation import as_data, page
from grammar import settle
from handbook import book
from lessons import ADDED, EDITS, SENSE_SCALE
from new_word import beat, crowding
from numbers_auma import read as read_number
from practice import quick_sheet
from schema_check import validate
from speech import CHUNK
from words import CHANGES, NEW, OLD, WAITING, rename

VERSION, DATE, CANON = '20.1', '2026-12-25', 'auma-canon-v20.1.json'
PARENT = 'b0ea69bcaf0de6d499b35f1dc4807455a46e19c5d2b1cbf52882b2b830fbc88c'
READERS = '9c3720aed78cc5e3b63eee84f025acd88c57f35dcd77066c1a61b4402ededc3b'


def require(ok, info):
    if not ok:
        raise ValueError(info)


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=1)+'\n'


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def pinned(name, digest):
    raw = (BASE/name).read_bytes()
    require(sha(raw) == digest, 'v19.0 changed: '+name)
    return json.loads(raw)


# ---- sound ------------------------------------------------------------------
CUE = dict(a='ah', e='eh', i='ee', o='oh', u='oo')


def cue(token):
    """A plain reading aid in the style of the dictionary: 'naska' → 'nahs-kah'."""
    out = []
    for part in token.split('-'):
        vowels = [i for i, ch in enumerate(part) if ch in CUE]
        starts = [0]
        for a, b in zip(vowels, vowels[1:]):
            between = b-a-1
            pair = part[a+1:b]
            starts.append(b if not between else b-1 if between == 1 else
                          a+1 if pair in ('kr', 'tr', 'pr', 'br', 'gr', 'dr', 'fr', 'kl', 'pl', 'bl', 'gl', 'fl') else b-1)
        ends = starts[1:]+[len(part)]
        for s, e in zip(starts, ends):
            chunk = ''.join(CUE.get(ch, ch) for ch in part[s:e])
            out.append(re.sub(r'g(?=ee|eh)', 'gh', chunk))
    return '-'.join(out)


def say(token, pronunciation):
    """The reading aid again, with the beat in capitals. 'sah-lah-mah' → 'sah-LAH-mah'."""
    groups, chunks = [], re.split('[- ]', pronunciation)
    for part in re.split('[- ]', token.strip('-')):
        n = sum(ch in CUE for ch in part)
        groups.append(chunks[:max(n, 1)])
        chunks = chunks[max(n, 1):]
    require(not chunks, ('Beat does not fit', token, pronunciation))
    for g in groups:
        if len(g) > 1:
            g[-2] = g[-2].upper()
    return ' '.join('-'.join(g) for g in groups)


# ---- reading Auma ------------------------------------------------------------
STRONG = {'damu', 'feka', 'skata', 'skota'}
STRONG_STEPS = [*range(10), 16, 19, 20]  # Day 82, by index. They keep their place in the data.
NAMED = ('dina', 'mensa', 'horono', 'anua')
PASSIVES = {t+'-iva' for t in ('tabera', 'skrivi', 'lava', 'koka', 'dona')}


def words(text):
    require(not any(ch.isalpha() and not ch.isascii() for ch in text), ('Unexpected letters', text))
    text = re.sub(r'\b(?:Nami|Kano)\b|(?m:^)\s*[AB]:', ' ', text)
    return re.findall('[a-z]+(?:-[a-z]+)*', text.lower())


def terms(text, v):
    """Every dictionary entry a line relies on. Raises on anything the Foundation does not allow."""
    for t in words(text):
        if t in v:
            yield t
        elif t in PASSIVES:
            yield from (t[:-4], '-iva')
        else:
            head, _, tail = t.partition('-')
            if head in NAMED:
                yield head
                t = tail
            elif t.endswith('-imo'):
                yield '-imo'
                t = t[:-4]
            read_number(t)
            yield from t.split('-')


# ---- the edition --------------------------------------------------------------
def columns(lessons, added):
    """Spread the new right answers evenly over the three places, never three times running."""
    slots = []
    for day, steps in lessons.items():
        slots += [s['correctIndex'] for s in steps if s['type'] == 'quiz']
        slots += [None for s in added.get(int(day), []) if s['type'] == 'quiz']
    left = [(len(slots)+2-i)//3-slots.count(i) for i in range(3)]

    def fill(at):
        if at == len(slots):
            return True
        if slots[at] is not None:
            return not (at > 1 and slots[at-2] == slots[at-1] == slots[at]) and fill(at+1)
        for i in sorted(range(3), key=lambda i: sha(f'v20.1/{at}/{i}')):
            if left[i] and not slots[max(at-2, 0):at] == [i, i]:
                slots[at], left[i] = i, left[i]-1
                if fill(at+1):
                    return True
                slots[at], left[i] = None, left[i]+1
        return False

    require(fill(0), 'No even spread of answers')
    return iter(slots)


def produce():
    c = rename(pinned('auma-canon-v19.json', PARENT))
    readers = rename(pinned('readers-v3.json', READERS))
    history = pinned('auma-canon-v19.json', PARENT)
    for key in ('deprecatedForms', 'v15ChangeLog', 'v15_1ChangeLog', 'v16ChangeLog', 'v17ChangeLog', 'v18ChangeLog', 'v19ChangeLog'):
        c[key] = copy.deepcopy(history[key])  # History keeps the spellings of its own time.
    for row in c['deprecatedForms']:
        row['current'] = rename(row['current'])  # What to say now is not history.

    c.update(version='canon-v20.1', contentStatus='locked-v20.1', exportDate=DATE)
    c['track'].update(contentStatus=c['contentStatus'], sourceVersion=c['version'])
    c['assemblyNote'] = ('Edition 20.1. The Foundation sets out six promises and sixteen rules. Forty spellings change and no meaning does. The four swear words are marked as swear words. Words can still change until the first promise starts. '
                         'All 1,086 entries carry a permanent number. Every v19.0 lesson step keeps its day and index. New steps follow the old ones.')
    c['releaseMetadata'].update(
        version=VERSION, status='locked', baseGitSha='801919c74ad6a9d546931413a0ac13ceef2bf1e9', schema='auma-canon-v20.1.schema.json',
        publication='Requested by Peter Viviani on 25 December 2026, to put right what 20.0 left behind. It takes effect when merged to main. No site change, model training or native-speaker review is implied.')
    for i, x in enumerate(c['vocab'], 1):
        t = x['token']
        x.update(id=f'A{i:04d}', contentStatus='locked-v20.1')
        if t in OLD:
            x.update(pronunciation=cue(t), formerly=[OLD[t]])
        x['say'] = say(t, x['pronunciation'])
        if t in STRONG:
            x['strongLanguage'] = True
    for a, b in zip(history['vocab'], c['vocab']):
        if 'notes' in a:
            b['notes'] = copy.deepcopy(a['notes'])  # Research notes argue about the spellings of their own time.
            if isinstance(a['notes'], str) and rename(a['notes']) != a['notes']:
                b['notes'] += ' (Written with the spellings of 19.0.)'
    v = {x['token']: x for x in c['vocab']}
    for t in v:
        beats = [b for b in map(beat, t.strip('-').split('-')) if b is not None]
        require(sum(chunk.isupper() for chunk in re.split('[- ]', v[t]['say'])) == len(beats), ('Beat', t))
    for row in CHANGES:
        c['deprecatedForms'].append(dict(deprecated=f"{row['old']} = {row['meaning']}", current=f"{row['new']} = {row['meaning']}", reason='v20.1: '+row['why']))

    c['journey'][81].update(title='The Count', subtitle='Add, subtract, multiply and divide.')
    notice = 'Day 82 contains strong language. Keep that day and its later reviews optional.'
    c['practice_v19'] = json.loads(json.dumps(c['practice_v19']).replace(notice, 'Day 82 is arithmetic. Its strong-language steps are marked in the data and stay out of the app and the course pages.'))
    require(notice not in json.dumps(c['practice_v19']), 'Old notice')
    edited, added = [], {}
    places = columns(c['lessons'], ADDED)
    for day, steps in c['lessons'].items():
        d = int(day)
        for (a, i), fields in EDITS.items():
            if a == d:
                steps[i].update(fields)
        for s in steps:
            if s['type'] == 'word':
                s['pronunciation'] = v[s['word']]['pronunciation']
        if d == 82:
            for i in STRONG_STEPS:
                steps[i]['strongLanguage'] = True
            steps[10]['content'] = 'Five ways to work with numbers. These are verbs in Auma.'
        old = history['lessons'][day]
        edited += [[d, i] for i, (a, b) in enumerate(zip(old, steps)) if a != b]
        for s in steps:
            if s['type'] == 'quiz':
                require(next(places) == s['correctIndex'], ('Answer moved', d))
        for s in copy.deepcopy(ADDED.get(d, [])):
            if s['type'] == 'quiz':
                target = next(places)
                s['options'].insert(target, s['options'].pop(0))
                s['correctIndex'] = target
            added.setdefault(day, []).append(len(steps))
            steps.append(s)
        c['practice_v19']['batches'][day][-1][1] = len(steps)
    c['stats'].update(totalQuizzes=sum(s['type'] == 'quiz' for ls in c['lessons'].values() for s in ls), totalSteps=sum(map(len, c['lessons'].values())))

    p = c['practice_v19']
    p['readersFile'] = 'readers-v3.1.json'
    p['dialogues']['canonVersion'] = p['senses']['canonVersion'] = readers['canonVersion'] = c['version']
    for g in p['senses']['groups']:
        if g['id'] == 'sense.scale':
            g.update(copy.deepcopy(SENSE_SCALE))
    for r in p['senses']['reverseLookup']:
        r['tokens'].sort()
    for row in p['support']:
        for g in row['gloss']:
            g['sound'] = v[g['token']]['say']
    settle(c['grammarReference_v19'])
    p['grammarCases'] = [x['id'] for x in c['grammarReference_v19']['cases']]

    c['foundation'] = as_data(CHANGES, WAITING)
    c['v20_1ChangeLog'] = dict(date=DATE, status='locked', base=PARENT, changes=[
        'Publish the Foundation: sixteen rules that later editions may extend but not reverse, and six promises. The first promise, that words keep their spelling, has not started yet',
        'Change twenty spellings: seventeen that insult or hurt people elsewhere and three that are easily mistaken for another word. Six day, month and number names move with them',
        'Change twenty more spellings with a milder problem in some language, because each had a clean replacement',
        'Mark the four swear words and their lesson steps on Day 82 as strong language, with no age attached. Day 82 opens on arithmetic',
        'Put right the old spellings that 20.0 left in the grammar tables for tutors, the retired-forms table, the guides and the proposal checker',
        'Settle no, questions inside sentences, large numbers, decimals, clock times and dates',
        'Fix the beat on the next-to-last vowel and show it in every entry',
        'Give every entry a permanent number'])
    changes = dict(
        base=PARENT, rule='Every v19.0 step keeps its day and index. New steps come after the old ones in the same day.',
        renamed=NEW, addedSteps=added, editedSteps=edited, ids={x['id']: x['token'] for x in c['vocab']})
    return c, readers, changes


def schema():
    s = json.loads((BASE/'auma-canon-v19.schema.json').read_bytes())
    s['title'] = 'Auma v20.1 canonical release'
    props = s['properties']
    props['version'] = {'const': 'canon-v20.1'}
    props['contentStatus'] = {'const': 'locked-v20.1'}
    props['releaseMetadata']['properties'].update(version={'const': VERSION}, schema={'const': 'auma-canon-v20.1.schema.json'})
    props['foundation'] = {'type': 'object', 'required': ['promises', 'rules', 'clearForms', 'openOnPurpose', 'decider', 'retiredSpellings', 'changedWords']}
    props['v20_1ChangeLog'] = {'type': 'object', 'required': ['date', 'status', 'base', 'changes']}
    s['required'] += ['foundation', 'v20_1ChangeLog']
    item = props['vocab']['items']
    item['properties'].update(contentStatus={'const': 'locked-v20.1'}, id={'type': 'string', 'pattern': '^A[0-9]{4}$'}, say={'type': 'string', 'minLength': 1})
    item['required'] += ['id', 'say']
    item['properties']['strongLanguage'] = {'const': True}
    for step in s['$defs']['step']['oneOf']:
        step['properties']['strongLanguage'] = {'const': True}
    return s


def check(c, readers, changes):
    issues = validate(c, schema())
    require(not issues, issues[:5])
    old = json.loads((BASE/'auma-canon-v19.json').read_bytes())
    v = {x['token']: x for x in c['vocab']}
    day = {t: x['introducedDay'] for t, x in v.items()}
    require(len(v) == len({x['id'] for x in c['vocab']}) == 1086, 'Entry lost or doubled')
    for a, b in zip(old['vocab'], c['vocab']):
        require(NEW.get(a['token'], a['token']) == b['token'], ('Order', a['token']))
        for f in ('translation', 'introducedDay', 'protectedCore', 'sacredCore', 'teachingMode', 'stabilityClass'):
            require(a.get(f) == b.get(f), ('Meaning or status moved', b['token'], f))
        if b['token'] not in OLD:
            require(a['pronunciation'] == b['pronunciation'], ('Sound moved', b['token']))
        require(b['ttsKey'] == b['token'], b['token'])
        # The aid must spell the word back, letter for letter.
        if b['token'] not in ('hm', 'sh'):
            letters = ''
            for part in re.split('[- ]', b['say'].lower()):
                m = CHUNK.fullmatch(re.sub('gh(?=ee|eh)', 'g', part))
                letters += m[1]+{y: x for x, y in CUE.items()}[m[2]]+m[3]
            require(letters == b['token'].replace('-', ''), ('Reading aid', b['token'], b['say']))
    checked = 0

    def line(text, limit, where):
        nonlocal checked
        for t in terms(text, v):
            require(day[t] and day[t] <= limit or t == 'auma', ('Too early', where, t, day[t]))
            checked += 1

    for d, steps in c['lessons'].items():
        before = old['lessons'][d]
        require([(s['type'], s.get('word')) for s in steps[:len(before)]] == [(s['type'], NEW.get(s.get('word'), s.get('word'))) for s in before], ('Step moved', d))
        for i, s in enumerate(steps):
            if s['type'] == 'quiz':
                require(len(set(s['options'])) == 3, ('Options', d, i))
            if i >= len(before):
                line(s.get('aumaText', ''), int(d), (d, i))
                for o in s.get('options', []):
                    line(o, int(d), (d, i))
            elif s['type'] == 'word':
                require(s['word'] in words(s['sentence']), ('Card without its word', d, i))
                line(s['sentence'], int(d), (d, i))
    require([i for i, s in enumerate(c['lessons']['82']) if 'strongLanguage' in s] == STRONG_STEPS, 'Strong-language steps')
    for d, steps in c['lessons'].items():
        for i, s in enumerate(steps):
            require('strongLanguage' in s or not STRONG & set(words(json.dumps({k: x for k, x in s.items() if k in ('word', 'sentence', 'options', 'aumaText')}))), ('Swear word outside the strong-language steps', d, i))
    keys = [s['correctIndex'] for ls in c['lessons'].values() for s in ls if s['type'] == 'quiz']
    require(max(map(keys.count, range(3)))-min(map(keys.count, range(3))) <= 1, 'Uneven answer columns')
    require(not any(keys[i] == keys[i+1] == keys[i+2] for i in range(len(keys)-2)), 'Three answers in one column')
    for r in readers['readers']:
        for x in r['lines']:
            line(x['a'], r['maxDay'], r['id'])
    for x in c['grammarReference_v19']['cases']:
        line(x['auma'], x['day'], x['id'])
        require(x['verdict'] in ('model', 'also-valid', 'repair', 'ask', 'hold'), x['id'])
    for r in c['foundation']['rules']:
        for x in r['examples']:
            line(x['auma'], 84, r['id'])
    for x in c['foundation']['clearForms']:
        line(x['sayInstead'], 84, x['words'])
    # No learner-facing Auma may still use a changed spelling.
    gone = re.compile(r'\b(%s)\b' % '|'.join(NEW), re.I)
    for name, part in [('lessons', c['lessons']), ('practice', c['practice_v19']), ('cases', c['grammarReference_v19']), ('readers', readers)]:
        require(not gone.search(json.dumps(part)), 'Old spelling left in '+name)
    rest = {k: x for k, x in c.items() if not k.endswith('ChangeLog') and k not in ('deprecatedForms', 'foundation', 'vocab')}
    require(not gone.search(json.dumps(rest)), 'Old spelling left in the canon')
    require(not any(gone.search(row['current']) for row in c['deprecatedForms']), 'Old spelling given as the current form')
    return checked


def outputs():
    c, readers, changes = produce()
    checked = check(c, readers, changes)
    shown = copy.deepcopy(c)
    v = {x['token']: x for x in c['vocab']}
    for x in shown['vocab']:
        x['pronunciation'] = x['say']
    for steps in shown['lessons'].values():
        for s in steps:
            if s['type'] == 'word':
                s['pronunciation'] = v[s['word']]['say']
    # The marked steps stay in the data and out of the course pages.
    shown['lessons']['82'] = [s for s in shown['lessons']['82'] if 'strongLanguage' not in s]
    shown['practice_v19']['batches']['82'] = [[0, len(shown['lessons']['82'])]]
    pages = book(shown, readers)
    pages['FIRST-CONVERSATION.md'] = quick_sheet(c['practice_v19']['support'])
    for name, text in pages.items():
        up = '../'*(1+name.count('/'))
        text = re.sub(r'\]\((?:\.\./)?(SPEECH\.md)', lambda m: f']({up[3:]}{m[1]}', text)
        text = text.replace('Dictionary 19\n', 'Dictionary 20.1\n').replace('V19.', 'V20.1.').replace('V19 ·', 'V20.1 ·').replace('new practice for v19.', 'new practice for v19 and v20.1.')
        text = text.replace('A dash in the Day column', 'Lean on the part in capitals. A dash in the Day column')
        text = text.replace('**Optional strong language.** For arithmetic alone, begin with Mathematics and skip the vocabulary questions about insults.',
                            'This day is arithmetic. `kruda`, `emosio`, `malu` and `pesta` carry the same day number. Look them up in [the dictionary](../DICTIONARY.md).')
        pages[name] = text
    rows = pages['DICTIONARY.md'].replace('Use [the meaning guide]', 'Four entries are swear words and are marked. They are not in the app. Use [the meaning guide]', 1)
    for t in sorted(STRONG):
        rows, n = re.subn(r'(\| \*\*%s\*\* \| [^|]+ \| )' % t, r'\1**Swear word.** ', rows)
        require(n == 1, ('Mark', t))
    pages['DICTIONARY.md'] = rows
    pages['FOUNDATION.md'] = page(c['foundation'])
    # The conversations and the meaning guide are the v19.0 pages with every changed word put right.
    here = ('SENSES.md', 'GARDEN.md', 'SPEECH.md', 'GRAMMAR.md')
    for name in ('SPEAK.md', *here):
        text = rename((BASE/name).read_text(encoding='utf-8'))
        text = re.sub(r'\]\((?!https?:|#|\.\./)([^)]+)\)', lambda m: ']('+(m[1] if m[1] in here or m[1].startswith('garden/') else '../v19.0/'+m[1])+')', text)
        text = text.replace('Auma v19 ', 'Auma v20.1 ')
        if name in ('GRAMMAR.md', 'SPEECH.md', 'GARDEN.md'):
            title, rest = text.split('\n', 1)
            text = title+'\n\n*The 19.0 guide with today’s spellings. Where it leaves something open, [the Foundation](FOUNDATION.md) may have settled it.*\n'+rest
        pages[name] = text.replace('**Locked v19 reference.** ', '').replace('v19.0/src/garden.py', 'v20.1/src/garden.py').replace('The baseline digest pins the v19 canon.', 'The baseline digest pins this edition’s canon.')
    canon = dump(c)
    for path in sorted((BASE/'garden').rglob('*.json')):
        draft = json.loads(path.read_bytes())
        old = draft['proposedToken'].split()
        draft = dict(rename(draft), baseSha256=sha(canon))
        if draft['proposedToken'].split() != old:
            draft['pronunciation'] = ' '.join(v[t]['pronunciation'] for t in draft['proposedToken'].split())
        pages[path.relative_to(BASE).as_posix()] = json.dumps(draft, ensure_ascii=False, indent=2)+'\n'
    files = {CANON: canon, 'auma-canon-v20.1.schema.json': dump(schema()), 'readers-v3.1.json': dump(readers), 'changes.json': dump(changes), **pages}
    crowd = crowding({t for t, x in v.items() if x['teachingMode'] == 'card' and '-' not in t and t not in ('hm', 'sh')})
    quizzes = [s['correctIndex'] for ls in c['lessons'].values() for s in ls if s['type'] == 'quiz']
    files['VALIDATION.json'] = dump(dict(
        status='locked', parent=PARENT, canon=sha(files[CANON]), lessons=84, vocabulary=len(v), steps=c['stats']['totalSteps'],
        quizzes=len(quizzes), answerPositions=[quizzes.count(i) for i in range(3)], addedSteps=sum(map(len, changes['addedSteps'].values())),
        editedSteps=len(changes['editedSteps']), changedWords=NEW, wordUsesChecked=checked, crowding=crowd,
        limits='Computed checks on written text. No learner, listener or native speaker has tested this edition.'))
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true', help='compare without writing')
    args = parser.parse_args()
    for name, text in outputs().items():
        path = HERE/name
        if args.check:
            require(path.is_file() and path.read_bytes() == text.encode(), 'Stale output '+name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode())
        print(sha(text), name)


if __name__ == '__main__':
    main()
