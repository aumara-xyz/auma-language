"""A strict record: who speaks, what they claim, and where somebody else's words begin and end.

    python3 record.py notes.txt

One line for each turn: what the speaker is (person, ai or tool), a name, a colon, then strict sentences.

    person Nami: nuna, ponta te rompi.
    ai Oriel: mi pasa dele foto di Nami. udito de logio, foto sta esi dele-iva.
    ai Oriel: udito de foliano, du « ponta te rompi. tu sta debe senda moneta. »

What it holds
  1. Every claim has a start, so a clipped line still shows how it is known. "no pali," keeps that back.
     Only what the speaker did or feels needs none: mi, without a word for seeing or hearing.
  2. An ai or a tool never says nuna, outside a quote. What it saw, heard or felt needs "udito de" and a tool.
     What it did, it says plainly. If a tool can show it, that is the next sentence. If not, the record says so.
  3. A quote names one source, says how many sentences follow, and stands between « and ». Everything inside belongs to
     that source: its mi, its starts, its orders. The count shows a quote that was clipped, or closed from the inside.
     The words inside are strict Auma. Any other text stays in its own file, and the record points to it.
  4. korigo takes back one claim, word for word, that the same speaker made earlier and still stands by.

It can not tell whether a claim is true, or whether the name in front of the colon is real.
"""
import re
import sys
from clear import SENSE
from strict import NUMBER, TOOL, Unclear, amount, is_name, read, read_name, spell, start

KINDS = ('person', 'ai', 'tool')
ME = {'mi', 'we', 'mili'}
OPENING = re.compile(r'((?:udito|fabulo)[^«».?]*), ([a-z-]+) « ')
SENTENCE = re.compile(r'[^«».?]+[.?](?: |$)')


def quote(source, sentences):
    """Write a quote. It refuses words that could close it from the inside."""
    for s in sentences:
        if re.search('[«»]', s):
            raise Unclear('A quote can not hold another quote')
        read(s)
    return f"{source}, {'-'.join(spell(len(sentences)))} « {' '.join(sentences)} »"


def pieces(text):
    """Cut a turn into (start of the quote or None, sentences)."""
    out = []
    while text:
        opened = OPENING.match(text)
        if opened:
            inside, end, text = text[opened.end():].partition(' »')
            if not end or '«' in inside or text and text[0] != ' ':
                raise Unclear('A quote opens once and closes once')
            said = SENTENCE.findall(inside)
            if ''.join(said) != inside:
                raise Unclear('A quote holds whole sentences')
            many = opened[2].split('-')
            if not set(many) <= NUMBER or amount(many) != len(said):
                raise Unclear(f'The quote says {opened[2]} and holds {len(said)}. Something was cut out or put in')
            out.append((opened[1], [s.strip() for s in said]))
        else:
            one = SENTENCE.match(text)
            if not one:
                raise Unclear(f'Not a whole sentence, or a quote mark in the wrong place: {text[:40]}')
            out.append((None, [one[0].strip()]))
            text = text[one.end():]
        text = text.strip()
    return out


def subjects(parts):
    return {x[0]['thing'].get('word') for x in parts['who']['all']}


def from_tool(parts):
    """True if the claim was read off a tool."""
    how = parts.get('start', {})
    return how.get('word') == 'udito' and bool(how['from']) and how['from'][0]['all'][0][0]['thing'].get('word') in TOOL


def check(kind, parts):
    """Refuse what this speaker can not honestly say in this form."""
    if parts.keys() & {'alone', 'takes back'} or parts.get('ask') or not parts.get('who'):
        return
    how, mine = parts.get('start', {}).get('word'), subjects(parts) & ME
    senses = parts['action']['word'] in SENSE
    if kind != 'person':
        if how == 'nuna':
            raise Unclear(f'nuna means a person was there who answers for it. This speaker is {kind}')
        if mine and senses and not from_tool(parts):
            raise Unclear(f"{parts['action']['word']} says somebody was there. For {kind}, name the tool: udito de kamero, ...")
    if how is None and (subjects(parts) != {'mi'} or senses):
        raise Unclear('Say how you know. To keep that back, start with: no pali,')


def read_record(lines):
    """Read the whole record. Return one entry for each sentence, or raise Unclear with the line number."""
    out = []
    for n, line in enumerate(lines, 1):
        try:
            who, colon, text = line.partition(': ')
            kind, _, speaker = who.partition(' ')
            if not colon or kind not in KINDS or not is_name(speaker):
                raise Unclear('Open the line with person, ai or tool, a name and a colon')
            read_name(speaker)
            before = len(out)
            for source, said in pieces(text.strip()):
                for s in said:
                    entry = dict(line=n, speaker=speaker, kind=kind, text=s, says=read(s))
                    if source:
                        entry['quoted from'] = start(source)
                        if not entry['quoted from']['from']:
                            raise Unclear('A quote names who said it')
                        if 'takes back' in entry['says']:
                            raise Unclear('Nobody takes a claim back inside a quote')
                    elif 'takes back' in entry['says']:
                        back = s.removeprefix('korigo, ')
                        last = next((e for e in reversed(out) if (e['speaker'], e['kind'], e['text']) == (speaker, kind, back) and 'quoted from' not in e and 'taken back' not in e), None)
                        if not last:
                            raise Unclear(f'{speaker} does not stand by that claim in this record: {back}')
                        last['taken back'] = n
                    else:
                        check(kind, entry['says'])
                    out.append(entry)
            for i, e in enumerate(out[before:], before):
                deed = kind != 'person' and 'quoted from' not in e and 'start' not in e['says'] and e['says'].get('time', [''])[0] in ('pasa', 'te', 'suda')
                if deed:
                    e['shown by'] = out[i+1]['text'] if i+1 < len(out) and 'quoted from' not in out[i+1] and from_tool(out[i+1]['says']) else 'nothing yet'
        except Unclear as e:
            raise Unclear(f'Line {n}: {e}') from None
    return out


if __name__ == '__main__':
    try:
        for e in read_record([x.rstrip('\n') for x in open(sys.argv[1], encoding='utf-8') if x.strip()]):
            print(e['line'], e['kind'], e['speaker'], '|', e['text'], *(f'| {k}: {v}' for k, v in e.items() if k in ('taken back', 'shown by')), '| quoted' if 'quoted from' in e else '')
    except Unclear as e:
        sys.exit(f'Not a strict record. {e}')
