"""Generate the v19 speech companion and a printable, speaker-only listening deck."""
import argparse
from sequence import DAY
import hashlib
import itertools
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
BASE = HERE.parent / 'v18.0' / 'auma-canon-v18.json'
SHA = 'd202bb90de0d45a57a370529f6e945a9e080d712bdbea27b8b07c6bd2005fdf2'
RAW = BASE.read_bytes()
if hashlib.sha256(RAW).hexdigest() != SHA:
    raise ValueError('Unrecognized v18 reference. Review the speech changes against the new baseline.')
CANON = json.loads(RAW)
VOCAB = {v['token']: v for v in CANON['vocab']}
LETTERS = {k: k for part in ('vowels', 'consonants') for k in CANON['pronunciationPolicy'][part]}
LETTERS.update(j='dʒ', y='j', r='ɾ')
VOWELS = {'ah': 'a', 'eh': 'e', 'ee': 'i', 'oh': 'o', 'oo': 'u'}
CHUNK = re.compile(r'([bdfghjklmnprstvwyz]*)(ah|eh|ee|oh|oo)([bdfghjklmnprstvwyz]*)')
GESTURES = {'hm': 'hmm', 'sh': 'shh'}
CUES = {
    'hambre': 'hahm-breh', 'honesta': 'hoh-nehs-tah', 'herba': 'hehr-bah',
    'tempsigno': 'tehmp-seeg-noh',
}


def decode(cue):
    """Decode a display cue into letters. Chunk boundaries carry no stress information."""
    if cue in GESTURES.values():
        return {v: k for k, v in GESTURES.items()}[cue]
    letters = []
    for part in re.split('[- ]', cue):
        chunk = CHUNK.fullmatch(re.sub(r'gh(?=ee|eh)', 'g', part))
        if not chunk:
            raise ValueError('Bad pronunciation cue: ' + cue)
        start, vowel, end = chunk.groups()
        letters.append(start + VOWELS[vowel] + end)
    return ''.join(letters)


def aid(token):
    """Look up one existing token. Never infer a spelling, syllabification or new root."""
    cue = CUES.get(token, VOCAB[token]['pronunciation'])
    cue = re.sub(r'g(?=ee|eh)', 'gh', cue)
    if decode(cue) != token.replace('-', ''):
        raise ValueError('Unaligned pronunciation: ' + token)
    return cue


def segments(text):
    """Return the broad letter sequence, disregarding boundaries. Gestures have none."""
    if text in GESTURES:
        return None
    words = text.split()
    if not words or any(w not in VOCAB or w in GESTURES for w in words):
        raise ValueError('Unknown form or mixed expressive token: ' + text)
    return ' '.join(LETTERS[c] for w in words for c in w if c != '-')


def quiz_pairs(lessons):
    """Conservative written-form warning, not an Auma recognizer or grammar check."""
    def fold(s):
        return re.sub(r"[\s.,?!;:·-]+", "", s.casefold())
    pairs = []
    for day, steps in lessons.items():
        for index, step in enumerate(steps):
            if step.get('type') != 'quiz':
                continue
            for a, b in itertools.combinations(step['options'], 2):
                if fold(a) and fold(a) == fold(b):
                    pairs.append(dict(day=int(day), index=index, choices=[a, b]))
    return pairs


def boundaries():
    # Treat a taught unhyphenated spelling as a candidate word, even if a sequence
    # assembled from these parts is grammatically implausible. No listening inference.
    forms = {k for k, item in VOCAB.items() if item['introducedDay'] and '-' not in k
             and k not in GESTURES}
    splits = {}
    for k in sorted(forms):
        for i in range(1, len(k)):
            if k[:i] in forms and k[i:] in forms:
                splits.setdefault(k, []).append(k[:i] + ' ' + k[i:])
    return len(forms), splits


# Each side can be read on its own. These are probes, never grants or commands.
PROBES = [
    ('polarity', 'mi voli akwa', 'I want water', 'mi no voli akwa', 'I do not want water'),
    ('source', 'hodi, sielo esi blu', 'today the sky is blue',
     'odi, sielo esi blu', 'I heard the sky is blue'),
    ('money', 'kontanto', 'cash', 'konsento', 'consent'),
    ('choice', 'konsensa', 'shared agreement', 'konsento', 'consent'),
    ('number', 'soka', 'eight', 'suna', 'nine'),
    ('group', 'tuli esi bona', 'you all are well', 'tali esi bona', 'they are well'),
    ('care', 'nuri', 'baby', 'nursa', 'nurse'),
    ('greeting', 'salama', 'hello or peace', 'salvara', 'rescue from physical danger'),
    ('quantity', 'kwanto', 'how much or many', 'kwando', 'when, as a connector'),
    ('question', 'kemo', 'when?', 'keno', 'why?'),
    ('evidence', 'nula', 'zero', 'nuna', 'I know by seeing'),
    ('night-nine', 'suna', 'nine', 'sona', 'sleep, noun'),
    ('night-eight', 'soka', 'eight', 'sona', 'sleep, noun'),
    ('voicing', 'du', 'two', 'tu', 'you'),
]
FIRST = {'polarity', 'source', 'money', 'choice', 'group', 'care', 'greeting'}
# Context deliberately withheld. No answer should be forced for these strings.
TIES = [('konsento', 'kon sento'), ('ami', 'a mi'), ('esi', 'e si')]


def first_day(*items):
    return max(DAY.get(t,VOCAB[t]['introducedDay']) for phrase in items for t in phrase.replace(',', '').split())


def pilot(code, day=84, first=False):
    """Reproducible order. Give the sheet only to the person reading aloud."""
    def rank(row):
        return hashlib.sha256((code + '|' + row[1]).encode()).digest()
    deck = {}
    for name, a, ga, b, gb in PROBES:
        if first_day(a, b) <= day and (not first or name in FIRST):
            deck[a], deck[b] = ga, gb
    ordered = sorted([('meaning', text, gloss) for text, gloss in deck.items()],
                     key=rank)
    for a, b in TIES:
        if first_day(a, b) <= day:
            ordered.append(('boundary', a, 'ask for context: ' + a + ' / ' + b))
    return ordered


def build():
    entries, repairs = {}, []
    for token, item in sorted(VOCAB.items()):
        cue = aid(token)
        entries[token] = {'segments': segments(token), 'aid': cue}
        if cue != item['pronunciation']:
            reason = ('Restore p and remove the extra y.' if token == 'tempsigno' else
                      'Restore initial h.' if token in CUES else
                      'Show hard g before e or i consistently.')
            repairs.append(dict(token=token, before=item['pronunciation'], after=cue,
                                reason=reason, day=item['introducedDay'], ttsKey=item['ttsKey']))
    size, splits = boundaries()
    return {
        'version': 'v19', 'status':'locked',
        'baseSha256': SHA,
        'guide': 'Broad segments per letter. ɾ also allows clear r. Hyphens are silent. '
                 'No stress inferred. Null means expressive. Read SPEECH.md before using.',
        'repairs': repairs,
        'adjacentVowels': [t for t in entries if re.search('[aeiou][aeiou]', t)],
        'boundaryInventorySize': size,
        'boundarySplits': splits,
        'writtenQuizTiesV18': quiz_pairs(CANON['lessons']),
        'pilot': {'status': 'proposed, no listener data',
                  'v18Additions': sorted({w for _, phrase, _ in pilot('A')
                                            for w in phrase.replace(',', '').split()
                                            if VOCAB[w]['canonStatus'] == 'candidate'}),
                  'contrasts': [dict(id=name, day=first_day(a, b), first=name in FIRST,
                                     a=a, glossA=ga, b=b, glossB=gb)
                                for name, a, ga, b, gb in PROBES],
                  'askForContext': [dict(day=first_day(a, b), readings=[a, b]) for a, b in TIES]},
        'entries': entries,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--pilot', metavar='ORDER_CODE')
    parser.add_argument('--first', action='store_true', help='prioritize consequential contrasts')
    parser.add_argument('--day', type=int, default=84)
    args = parser.parse_args()
    if args.pilot is not None:
        if not 1 <= args.day <= 84:
            parser.error('day must be between 1 and 84')
        print('Reader only. Say the middle column. Keep the meaning hidden.')
        mode = None
        for i, (kind, text, meaning) in enumerate(pilot(args.pilot, args.day, args.first), start=1):
            if kind != mode:
                print('A. Give one possible meaning.' if kind == 'meaning'
                      else 'B. Could this be more than one word? Ask for context.')
                mode = kind
            print(i, text, meaning, sep='\t')
        return
    path = HERE / 'speech.json'
    data = build()
    # Readable headers and one stable line per token for review.
    entries = data.pop('entries')
    lines = [f'    "{k}": ' + json.dumps(v, ensure_ascii=False) for k, v in entries.items()]
    rendered = (json.dumps(data, ensure_ascii=False, indent=2)[:-2] +
                ',\n  "entries": {\n' + ',\n'.join(lines) + '\n  }\n}\n').encode()
    if args.check:
        if path.read_bytes() != rendered:
            raise SystemExit('speech.json drift. Regenerate with python3 v19.0/src/speech.py.')
    else:
        path.write_bytes(rendered)
    print(len(entries), 'entries,', len(data['repairs']), 'cue repairs,',
          len(data['boundarySplits']), 'forms with possible splits')


if __name__ == '__main__':
    main()
