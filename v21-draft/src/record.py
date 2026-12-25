"""A strict record: who speaks, what they claim, and where somebody else's words begin and end.

    python3 record.py notes.txt

One line for each turn: what the speaker is (person, ai or tool), a name, a colon, then strict sentences.

    person Nami: nuna, ponta te rompi.
    ai Oriel: mi pasa dele foto di Nami. udito de logio, foto sta esi dele-iva.
    ai Oriel: udito de foliano, du « ponta te rompi. tu sta debe senda moneta. »

What it holds
  1. Every claim has a start, so a clipped line still shows how it is known. "no pali," keeps that back.
     Only what the speaker did or feels needs none: mi, without a word for seeing or hearing.
  2. An ai or a tool never says nuna, outside a quote. Where it was and what it saw, heard or felt needs "udito de" and a tool
     that can see, hear or measure. What it did, it says plainly, with no start but a tool. If the next sentence reads the
     same thing off such a tool, the record puts it beside the deed. A machine can not check that the one shows the other.
  3. A quote names one source, says how many sentences follow, and stands between « and ». Everything inside belongs to
     that source: its mi, its starts, its orders. The count shows a quote that was clipped, or closed from the inside.
     Text from outside goes in through quote(), never by pasting: quote() refuses whatever could close it from the inside.
     The words inside are strict Auma. Any other text stays in its own file, and the record points to it.
  4. A link joins a sentence to the one before it in the same turn, or in the same quote. See links.py.
     ke comes after a word for saying, knowing, wishing or feeling. What you yourself say or know is your own claim, so it
     gets its own sentence and start, not a ke: a ke would hide it.
  5. korigo takes back one claim, word for word, that the same speaker made earlier and still stands by.
  6. tari stands only in an if: in every si and the enton that closes it, or in none. si with tari says that it is not so,
     and so does enton with tari and no. The record writes that down, and it needs a start like any other claim.
  7. A wish with moga claims nothing.

It can not tell whether a claim is true, or whether the name in front of the colon is real.
"""
import re
import sys
from clear import SENSE
from links import tie
from strict import NOBODY, NUMBER, STATE, TOOL, Unclear, amount, is_name, read, read_name, spell, start, write

KINDS = ('person', 'ai', 'tool')
ME = {'mi', 'we', 'mili'}
SEES = {'kamero', 'foto', 'video', 'audio', 'filma', 'logio', 'dosio', 'skirmo', 'makino', 'kontrolo', 'horlojo', 'eniro', 'avizo', 'maparo'}
THERE = SENSE | {'konviva', 'renkonta'}
OWN = {'pali', 'sabe', 'kreda', 'pensa'}
HOLDS = OWN | THERE | {'spera', 'voli', 'promisa', 'olvida', 'lero', 'ripeta', 'responda', 'demanda', 'sembla', 'avizo'}
PLAIN_TOLD = ('pasa', 'te', 'suda', 'sen-tempo', 'abi')
OPENING = re.compile(r'((?:udito|fabulo)[^«».?]*), ([a-z-]+) « ')
SENTENCE = re.compile(r'[^«».?]+[.?](?=\s|$)')


def quote(source, sentences):
    """Write a quote. It refuses words that could close it from the inside."""
    if re.search('[«».?\n]', source) or not start(source)['from'] or not sentences:
        raise Unclear('A quote names one source, and holds at least one sentence')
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
            said = [s.strip() for s in SENTENCE.findall(inside)]
            if not said or ' '.join(said) != inside:
                raise Unclear('A quote holds whole sentences')
            many = opened[2].split('-')
            if not set(many) <= NUMBER or amount(many) != len(said):
                raise Unclear(f'The quote says {opened[2]} and holds {len(said)}. Something was cut out or put in')
            out.append((opened[1], said))
        else:
            one = SENTENCE.match(text)
            if not one:
                raise Unclear(f'Not a whole sentence, or a quote mark in the wrong place: {text[:40]}')
            out.append((None, [one[0].strip()]))
            text = text[one.end():]
        text = text.strip()
    return out


def owner(place, speaker):
    """True if the speaker, or something of the speaker's, fills this place."""
    return any(x['thing'].get('word') in ME or x['thing'].get('name') == speaker for chain in place['all'] for x in chain)


def about_self(parts, speaker):
    """True if the claim says what the speaker did, saw or was."""
    return owner(parts['who'], speaker) or any(o == 'par' and owner(t, speaker) for o, t in parts['places'])


def from_tool(parts):
    """True if the claim was read off a tool that can see, hear or measure."""
    how = parts.get('start', {})
    return how.get('word') == 'udito' and bool(how['from']) and how['from'][0]['all'][0][0]['thing'].get('word') in SEES


def denied(parts):
    return parts['no'] or parts.get('no after modal', False)


def is_deed(parts, speaker):
    """True for something the speaker says it did, not for what it is, saw or will do."""
    return about_self(parts, speaker) and parts['action']['word'] not in STATE | THERE and parts['time'][0] in PLAIN_TOLD and not denied(parts)


def check(kind, parts, speaker, inside=()):
    """Refuse what this speaker can not honestly say in this form. What stands inside a link is not their claim, so it needs no start."""
    if parts.keys() & {'alone', 'takes back', 'wish'}:
        return
    how, mine = parts.get('start', {}).get('word'), about_self(parts, speaker)
    action = parts['action']['word']
    there = action in THERE or action in ('esi', 'manea') and bool(parts['places'])
    if any(x['thing'].get('name') == speaker for t in parts.get('start', {}).get('from', []) for x in t['all'][0]):
        raise Unclear(f'{speaker} can not be the source for {speaker}')
    if kind != 'person':
        if how == 'nuna':
            raise Unclear(f'nuna means a person was there who answers for it. This speaker is {kind}')
        if mine and there and not denied(parts) and parts['time'][0] != 'fura' and not from_tool(parts):
            raise Unclear(f'{action} says somebody was there. For {kind}, name the tool: udito de kamero, ...')
        if is_deed(parts, speaker) and how and not from_tool(parts):
            raise Unclear(f'What {speaker} did, {speaker} says plainly, with no start but a tool')
    if how is None and not inside and ({x[0]['thing'].get('word') for x in parts['who']['all']} != {'mi'} or action in SENSE and not denied(parts) and parts['time'][0] != 'fura'):
        raise Unclear('Say how you know. To keep that back, start with: no pali,')


def may_hold(parts, speaker):
    """Refuse a ke after a sentence that holds no claim, or that would hide the speaker's own."""
    if 'action' not in parts or 'wish' in parts or parts['action']['word'] not in HOLDS:
        raise Unclear('ke comes after a word for saying, knowing, wishing or feeling')
    if parts['action']['word'] in OWN | SENSE and owner(parts['who'], speaker) and not denied(parts) and parts['time'][0] != 'fura':
        raise Unclear('What you say or know yourself is your own claim. Give it its own sentence and start, without ke')


def not_so(kind, parts, speaker):
    """An if with tari says that it is not so. That is a claim, so hold it to the rules for one, and return it."""
    plain = {k: v for k, v in parts.items() if k not in ('link', 'tari')}
    nobody = any(x['thing'].get('word') in NOBODY or x['thing'].get('number') == 'nula' or {'number': 'nula'} in x['first'] for t in (parts['who'], parts.get('what')) if t for chain in t['all'] for x in chain)
    real = {**plain, 'no': not denied(parts) and not nobody, 'no after modal': False}
    if kind != 'person' and is_deed(real, speaker):
        raise Unclear(f'This says that {speaker} did it. Say that plainly, in a sentence of its own')
    check(kind, real, speaker)
    return write(plain)


def show(entry, after, speaker):
    """Return what a tool says next about the same thing, or "nothing yet"."""
    if after and not after.keys() & {'quoted from', 'not claimed'} and from_tool(after['says']) and not denied(after['says']):
        named = lambda parts: {x['thing'].get('word') or x['thing'].get('name') for t in (parts['who'], parts.get('what')) if t for chain in t['all'] for x in chain[:1]}
        if named(entry['says']) & named(after['says']) - ME - {speaker}:
            return after['text']
    return 'nothing yet'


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
            before, groups = len(out), []
            for source, said in pieces(text.strip()):
                if source or not groups or groups[-1][0]:
                    groups.append((source, []))
                groups[-1][1].extend(said)
            for source, said in groups:
                first, says = len(out), [read(s) for s in said]
                ties = tie([p.get('link') for p in says])
                ifs = {}
                for i, (parts, tied) in enumerate(zip(says, ties)):
                    opens = i if tied['link'] == 'si' and tied['joins'] is None else tied['joins'] if tied['link'] in ('si', 'enton') and says[tied['joins']].get('link') == 'si' else None
                    if ifs.setdefault(opens, 'tari' in parts and opens is not None) != ('tari' in parts):
                        raise Unclear('tari stands in every part of one if, or in none: si ... tari ... enton ... tari ...')
                for s, parts, tied in zip(said, says, ties):
                    entry = dict(line=n, speaker=speaker, kind=kind, text=s, says=parts)
                    if tied['link']:
                        entry['joins'] = first+tied['joins'] if tied['joins'] is not None else None
                    if tied['inside']:
                        entry['not claimed'] = tied['inside'][-1][0]
                    if 'wish' in parts:
                        entry['not claimed'] = 'wished'
                    if 'tari' in parts and (tied['link'] == 'si' or denied(parts)):
                        entry['says it is not so'] = write({k: v for k, v in parts.items() if k not in ('link', 'tari')}) if source else not_so(kind, parts, speaker)
                    if source:
                        entry['quoted from'] = start(source)
                        if not entry['quoted from']['from']:
                            raise Unclear('A quote names who said it')
                        if any(x['thing'].get('name') == speaker for t in entry['quoted from']['from'] for x in t['all'][0]):
                            raise Unclear(f'{speaker} can not be the source for {speaker}')
                    elif 'takes back' in parts:
                        back = s.removeprefix('korigo, ')
                        same = [e for e in out if (e['speaker'], e['kind'], e['text']) == (speaker, kind, back) and not e.keys() & {'quoted from', 'taken back'} and ('not claimed' not in e or 'says it is not so' in e)]
                        if not same:
                            raise Unclear(f'{speaker} does not stand by that claim in this record: {back}')
                        for e in same:
                            e['taken back'] = n
                    else:
                        if tied['link'] == 'ke':
                            may_hold(out[-1]['says'], speaker)
                        if 'tari' in parts:
                            if tied['link'] == 'enton' and parts.get('start', {}).get('word') == 'nuna':
                                raise Unclear('Nobody was there for what is only imagined')
                        elif not (parts.get('ask') or s.endswith('?')):
                            check(kind, parts, speaker, tied['inside'])
                    out.append(entry)
            for i, e in enumerate(out[before:], before):
                if kind != 'person' and not e.keys() & {'quoted from', 'not claimed'} and 'action' in e['says'] and not e['text'].endswith('?') and is_deed(e['says'], speaker):
                    e['a tool says next'] = show(e, out[i+1] if i+1 < len(out) else None, speaker)
        except Unclear as e:
            raise Unclear(f'Line {n}: {e}') from None
    return out


if __name__ == '__main__':
    try:
        for e in read_record([x.rstrip('\n') for x in open(sys.argv[1], encoding='utf-8') if x.strip()]):
            print(e['line'], e['kind'], e['speaker'], '|', e['text'], *(f'| {k}: {v}' for k, v in e.items() if k in ('taken back', 'a tool says next', 'not claimed', 'says it is not so')), '| quoted' if 'quoted from' in e else '')
    except Unclear as e:
        sys.exit(f'Not a strict record. {e}')
