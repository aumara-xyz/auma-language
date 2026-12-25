"""Count how far the ten pieces go on today's dictionary. Writes ../COUNT.json and prints the totals."""
from pathlib import Path
import collections
import json
import re
import machine as M

CANON = json.loads((Path(__file__).resolve().parents[1]/'base.json').read_bytes())
WORDS = {x['token']: x['translation'] for x in CANON['vocab']}
# What this draft changes in the word list. Take a file away and its changes are gone.
CHANGES = [json.loads(p.read_bytes()) for p in sorted((Path(__file__).parent/'changes').glob('*.json'))]
for change in CHANGES:
    for old in change.get('retired', {}):
        del WORDS[old]
    WORDS.update(change['words'])
RETIRED = {old: new for change in CHANGES for old, new in change.get('retired', {}).items()}


def recipes():
    kind, out = None, {}
    for line in (Path(__file__).parent/'recipes.txt').read_text().splitlines():
        if line.startswith('#'):
            kind = re.search(r'\[(\w+)\]', line)[1] if '[' in line else kind
        elif '?' not in line and line.strip():
            word, parts = (x.strip() for x in line.split('='))
            if word in RETIRED:
                continue
            assert word in WORDS, word
            assert word not in out, word
            out[word] = (kind, parts.split('+'))
    return out


def resolve(word, made, seen=()):
    """Follow a word down to the words that have to be learned."""
    assert word not in seen, ('Circle', seen, word)
    if word not in made:
        return [word]
    return [p for part in made[word][1] for p in ([part] if part in PIECES else resolve(part, made, (*seen, word)))]


PIECES = {*M.FRONT, *M.STRENGTH, *M.BUILDER}


def newform(parts):
    f = parts[0] if len(parts) > 1 and parts[0] in M.FRONT else ''
    rest = parts[1:] if f else parts
    s = next((p for p in rest[1:] if p in M.STRENGTH), '')
    b = next((p for p in rest[1:] if p in M.BUILDER), '')
    assert len(parts) == 1+bool(f)+bool(s)+bool(b), parts
    return M.build(rest[0], f, s, b)


def work():
    """Return report, table, words to learn, recipes, joined words and grammar words."""
    made = recipes()
    grammar = {t for t in WORDS if '-' in t.strip('-') or t in {'mili', 'tuli', 'tali', 'itali', 'akuli', 'sinali'}}
    joined = {'medidina': 'medi+dina', 'findina': 'fin+dina', 'posmedi': 'pos+medi', 'noriesti': 'nori+esti', 'noriwesti': 'nori+westi',
              'sudiesti': 'sudi+esti', 'sudiwesti': 'sudi+westi', 'nomvorto': 'noma+vorto', 'vervorto': 'vorto', 'ritovorto': 'ritua+vorto',
              'kunparla': 'kon+parla', 'kunvoto': 'kon', 'kanonduba': 'kanon+duba', 'milona': 'mila', 'molakora': 'mola+kora', 'interfida': 'inter+fida',
              'samtempo': 'sama+tempo', 'tempsigno': 'tempo+signo', 'mansigno': 'mano+signo', 'anstata': '', 'sentimetro': 'sento+metro',
              'kilometro': 'metro', 'kilogramo': 'gramo'}
    joined = {t for t, p in joined.items() if len(p.split('+')) == 2 and t not in made}
    pieces = {t for t, (k, _) in made.items() if k == 'pieces'}
    twins = {t for t, (k, _) in made.items() if k == 'twins'}
    endings = {t for t in WORDS if t.startswith('-')}
    assert not grammar & (pieces | twins)
    learn = set(WORDS)-grammar-pieces-twins-joined
    for t in made:
        for p in resolve(t, made):
            assert p in PIECES or p in learn, (t, p)
    love = {'amala': 'love ya, I like', 'amara': 'I love you deeply', 'amana': 'I am devoted to you'}
    table = {t: dict(kind=k, parts=p, now=newform(p), meaning=love.get(t, WORDS[t])) for t, (k, p) in made.items()}
    report = dict(words=len(CANON['vocab']), alreadyFromNumbersAndPlural=len(grammar), madeWithPieces=len(pieces), twins=len(twins),
                  joinedFromTwoWords=len(joined), leftToLearn=len(learn), grammarEndings=len(endings))
    return report, table, learn, made, joined, grammar


def main():
    return work()[:4]


def touched():
    """Return version 20's words that go or change their meaning, and the lessons that use one."""
    old = {x['token']: x['translation'] for x in CANON['vocab']}
    words = {w for w in old if WORDS.get(w) != old[w]} | {w for w, t in work()[1].items() if t['now'] != w} | {'sana', 'amala', 'amara', 'amana'}
    text = {d: ' '.join(x.get(k, '') for x in s for k in ('word', 'sentence', 'aumaText')).lower() for d, s in CANON['lessons'].items()}
    return words, [d for d, t in text.items() if words & set(re.findall('[a-z]+', t))]


def pages():
    """Return the two files as text, by name. Only running this script writes them, so tests can read them side by side."""
    report, table, learn, _, joined, grammar = work()
    restored = {'sana': 'healthy (its January meaning; version 20 says heal)', 'ama': 'love, care'}
    show = lambda x: json.dumps(x, ensure_ascii=False, indent=1)+'\n'
    return {
        'words.json': show(dict(note='The words left to learn when the pieces do their work. Meanings from version 20, except where January is restored.', words={t: restored.get(t, WORDS[t]) for t in WORDS if t in learn})),
        'COUNT.json': show(dict(report=report, pieces=table, joined=sorted(joined), grammar=sorted(grammar), leftToLearn=sorted(learn)))}


if __name__ == '__main__':
    for name, text in pages().items():
        M.save(Path(__file__).resolve().parents[1]/name, text)
    print(json.dumps(main()[0], indent=1))
