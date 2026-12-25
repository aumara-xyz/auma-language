"""Strict Auma. Every word and every sentence comes apart in exactly one way.

    python3 strict.py "nuna-ra, ami di mi pasa no koka sopa en tomo."

Everyday Auma stays loose. Strict Auma is for anything that must not be misread: records, promises, a machine's memory.

Words
  1. Pieces are joined with a hyphen, and the word stays whole: hapi-ra, lero-ari, bona-sa, ma-lero-ari.
  2. A word written without a hyphen is one word, always. vera, kemo and noma are never taken apart.
  3. A word that is not in the list, and not built this way, is an error. It is never guessed.

Sentences: one claim in each, every place in this order.
  start,   ask   who   TIME   no   can/must   no   action   what   (en, a, kon ... + thing)
  4. The time word is required. It shows where who ends and the action begins. sta is right now.
  5. no stands only in its two places. "mi sta no esi hapi" denies it. "mi sta esi no-hapi" says the opposite feeling.
  6. Inside a place: how many or which one first, then the thing, then the words that describe it.
     di belongs to the thing just before it: ami di sina di mi is a friend of my child.
     Only the words in describe.txt describe. A word that only describes is not a thing, except after esi, senti, sembla and manea.
     e or o joins whole things, one kind to a place. en, kon and the others belong to the action, never to a thing.
  7. ask is ka for yes or no, or kemo, keno, ketu, komo. sapa, kosa and kwanto stand in the place they ask about, with no ka.
  8. udito and fabulo may name who it came from: "udito de Ravi, de Nami, ...". uditora always does. That is one name, one
     tool (dosio, foliano, kamero ...), or persona alone when the name is kept back. Never two joined, never a crowd, never tu.
     A name that is also a word gets persona in front, here and as the first word of a sentence: de persona Vera.
     A name is never a start, and keeps to one alphabet.
  9. Two claims are two sentences. gratao. stands alone, and so do ka nuna? and de sapa?
 10. korigo takes back one claim and says it again in full: "korigo, nuna, ponta te rompi."
 11. One number to a thing. How many stands outside no: "tota proba sta no esi bona" is none of them. Not all of them is said
     with kelka. e under no is neither, and o does not go there. A joined list means each one, so no number may stand beside it.
     we, mili, tuli and tali act as one group: we pasa kompra du pano is two in all. For each, name them.
 12. A clock time is the hour, then the minute: en horono-seti minuta-tri-des. 0 to 23, 0 to 59.
 13. padi-ra names what can show it: "padi-ra de dosio Proba-Log, ...". Without that, say padi.
 14. A link may open the sentence: porke, enton, bado, ke, si. links.py says how they join.
 15. tari stands after the time word, and says it would be so if things were different: mi fura tari beni.
     moga at the very front is a wish, about what is to come: moga tu fura esi sana.
 16. "no pali," as a start: I am not saying how I know. sen-tempo as the time word: nobody said when.
"""
import itertools
import json
import re
import sys
import unicodedata
from pathlib import Path
import count
import machine as M
from heart import number, value
from spec import FEEL, SPEC
from clear import KNOW, MODAL, SILENT, TIME as TIMES, marker

DAY = {'nau', 'hodi', 'doma', 'yesta'}
TIME = {t for t in TIMES if t not in DAY}
OPEN = {'en', 'a', 'de', 'kon', 'sen', 'por', 'par', 'tra', 'kontra', 'inter', 'sub', 'suba', 'supra', 'asta', 'durante', 'dum', 'ante', 'pos', 'proksima', 'esepte', 'koma'}
FIRST = {'pasa', 'fura'}
NUMBER = {'nula', 'un', 'du', 'tri', 'kuatro', 'han', 'heksa', 'seti', 'soka', 'suna', 'des', 'sento', 'mila', 'milona', 'bilona', 'trilona'}
SCALE = ('trilona', 'bilona', 'milona', 'mila')
WHICH = {'iti', 'ita', 'itino', 'itali', 'akuli', 'tota', 'kelka', 'molta', 'poka', 'ambi', 'prima', 'altera', 'sama'}
MORE = {'supero', 'plu', 'maks', 'min', 'tro'}
NOBODY = {'nosapa', 'nulao'}
HOW_MANY = {'tota', 'kelka', 'molta', 'poka', 'ambi'}
SPAN = {'durante', 'dum', 'ante', 'pos', 'asta'}
LIMIT = {'horono': (0, 23), 'minuta': (0, 59), 'mensa': (1, 12), 'dina': (1, 7)}
HIDDEN = re.compile('[\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u202a-\u202e\u2060-\u206f\u3164\ufe00-\ufe0f\ufeff\uffa0\U000e0000-\U000e0fff]')
LONGEST = 1000
DESCRIBE = set((Path(__file__).parent/'describe.txt').read_text().split()) | set(FEEL)
STATE = {'esi', 'senti', 'sembla', 'manea'}
LINK = ('porke', 'enton', 'ke', 'si', 'bado')
ALWAYS_ALONE = {'mi', 'tu', 'ta', 'we', 'mili', 'tuli', 'tali', 'weto', 'sote', *DAY}
OLD = {w: f'{w[:3]}-{w[3:]}' for w in ('amala', 'amara', 'amana')} | {'sanatano': 'sana-tano'}
ASK = {'ka', 'kemo', 'keno', 'ketu', 'komo'}
FILL = {'sapa', 'kosa', 'kwanto'}
ALONE = {'gratao.', 'ka nuna?', 'de sapa?'}
SMALL = {*OPEN, *TIME, *MODAL, *KNOW, *ASK, 'no', 'ke', 'e', 'o', 'di', 'ma', 'si', 'pero', 'porke', 'kwando', 'enton', 'dono', 'solo', 'anke', 'ingawa', 'tari', 'bado'}
NO_OPPOSITE = {'ama', 'konfida', 'respeta', 'spera', 'ami'}
WORDS = {w for w in {*count.WORDS, 'fabulo'} if not w.startswith('-')}
BASES = {w for w in WORDS if '-' not in w} - SMALL - NUMBER - WHICH - FILL - MORE - ALWAYS_ALONE - OLD.keys()
# What can hold words or a picture without being a person. The list may grow.
TOOL = {'kontrolo', 'dosio', 'foliano', 'foto', 'video', 'audio', 'filma', 'gazeto', 'aplika', 'kamero', 'makino', 'libro', 'mesaja', 'letera', 'horaro',
        'raporto', 'logio', 'skirmo', 'noto', 'papero', 'horlojo', 'maparo', 'avizo', 'eniro'}
ONE_ALPHABET = {'HIRAGANA': 'CJK', 'KATAKANA': 'CJK', 'KATAKANA-HIRAGANA': 'CJK', 'IDEOGRAPHIC': 'CJK'}


DIGITS = SPEC['counting']['words']


def is_name(text):
    """A name opens with a capital, or with a letter from an alphabet that has none."""
    return text[:1].isupper() or text[:1].isalpha() and (text[0].lower() == text[0].upper() or unicodedata.name(text[0], '').startswith('GEORGIAN'))


def read_name(text):
    """Read a name, or raise Unclear. The parts of a full name are joined with a hyphen."""
    letters = [c for c in text if c not in "-'’ʻʼ"]
    if HIDDEN.search(text) or unicodedata.normalize('NFKC', text) != text or not all(unicodedata.category(c)[0] in 'LM' for c in letters) or re.search(r"^[-'’]|[-'’]$|[-'’]{2}", text):
        raise Unclear(f'{text} is not written as a name')
    used = {unicodedata.name(c, '?').split(' ')[0] for c in letters if c.isalpha()}
    used = {ONE_ALPHABET.get(a, a) for a in used}
    if len(used) != 1:
        raise Unclear(f'{text} mixes alphabets: {", ".join(sorted(used))}')
    parts = text.split('-')
    if len(parts) > 1 and any(p in ('e', 'o') or p.lower() in WHICH for p in parts):
        raise Unclear(f'{text} is a crowd, not a name')
    if marker(text.lower().replace('-', '')) or any(marker(p.lower()) for p in parts):
        raise Unclear(f'{text} is a way of knowing, so it can not be a name')
    alphabet, = used
    return {'name': text, **({} if alphabet == 'LATIN' else {'alphabet': alphabet.lower()})}


def also_a_word(text):
    """True if somebody who only hears this name could take it for a word."""
    low = text.lower()
    built = M.parse(low.replace('-', ''), WORDS)
    return low in WORDS or low in SMALL or any(p[3] in ('ari', 'tano') or p[1] in FEEL for p in built)


class Unclear(ValueError):
    """The text is not strict Auma. The message says where."""


def amount(parts):
    """Work out what a number says. Small before big multiplies, small after big adds."""
    for i, name in enumerate(SCALE):
        if name in parts:
            at = parts.index(name)
            return (amount(parts[:at]) if at else 1)*1000**(4-i)+(amount(parts[at+1:]) if parts[at+1:] else 0)
    return value(parts, DIGITS)


def spell(n):
    """Say a number the one right way."""
    out = []
    for i, name in enumerate(SCALE):
        many, n = divmod(n, 1000**(4-i))
        out += (spell(many) if many > 1 else [])+[name]*bool(many)
    return out+(number(n, DIGITS) if n or not out else [])


def word(text):
    """Take one strict word apart. Return its parts, or raise Unclear."""
    if is_name(text):
        return read_name(text)
    if text in OLD:
        raise Unclear(f'{text} had another meaning in version 20. Write {OLD[text]}')
    if text in NUMBER:
        return {'number': text}
    if text in WORDS and '-' not in text:
        return {'word': text}
    parts = text.split('-')
    if all(p in NUMBER for p in parts):
        if spell(amount(parts)) != parts:
            raise Unclear(f'{text} is not how that number is said')
        return {'number': text}
    if parts[-1] == 'imo' and parts[:-1] and all(p in NUMBER for p in parts[:-1]) and spell(amount(parts[:-1])) == parts[:-1]:
        return {'number': '-'.join(parts[:-1]), 'ending': 'imo'}
    if len(parts) == 2 and parts[0] == 'dina' and parts[1] in NUMBER or parts[0] in (*LIMIT, 'anua') and parts[1:] and all(p in NUMBER for p in parts[1:]):
        n = amount(parts[1:])
        low, high = LIMIT.get(parts[0], (0, 10**15))
        if spell(n) != parts[1:] or not low <= n <= high:
            raise Unclear(f'{text}: there is no such {count.WORDS[parts[0]]}'+('. A clock time is horono-seti minuta-tri-des' if parts[0] == 'horono' else ''))
        return {'word': parts[0], 'number': '-'.join(parts[1:])}
    out, rest = {}, parts
    if len(rest) > 1 and rest[0] in M.FRONT:
        out['front'], rest = rest[0], rest[1:]
    if rest[0] not in BASES:
        raise Unclear(f'{text}: {rest[0]} is not a word that takes pieces')
    out['word'], rest = rest[0], rest[1:]
    for name, group in (('strength', M.STRENGTH), ('builder', M.BUILDER), ('ending', ('iva',))):
        if rest and rest[0] in group:
            out[name], rest = rest[0], rest[1:]
    if out.get('front') == 'no' and (out['word'] in NO_OPPOSITE or out['word'] not in DESCRIBE):
        raise Unclear(f'{text}: no- goes only on words that describe, and never on ama, konfida, respeta, spera or ami')
    if rest:
        raise Unclear(f'{text}: {rest[0]} is not a piece, or stands in the wrong place')
    return out


def join(parts):
    return '-'.join(parts[k] for k in ('front', 'name', 'word', 'number', 'strength', 'builder', 'ending') if k in parts)


def split_on(tokens, marks):
    """Cut a list at the marks. Return the pieces and the marks found."""
    out, found = [[]], []
    for t in tokens:
        if t in marks:
            found.append(t)
            out.append([])
        else:
            out[-1].append(t)
    return out, found


def quiet(token):
    """Read a word, or nothing if it is not one."""
    return word(token) if set(token.split('-')) <= NUMBER | {'imo'} else {}


def describes(parts):
    """True for a word that can stand behind a thing and say what it is like."""
    return parts.get('ending') in ('iva', 'imo') or parts.get('word') in DESCRIBE and 'builder' not in parts


def item(tokens, where):
    """Read one thing: how many or which, the thing, what describes it. supero, plu and their kind belong to the word after them."""
    if not tokens:
        raise Unclear(f'Something is missing in the place for {where}')
    for t in tokens:
        if t in SMALL:
            raise Unclear(f'{t} can not stand in the place for {where}')
    at = 0
    while at < len(tokens)-1 and (tokens[at] in WHICH | MORE | {'kwanto'} or 'number' in quiet(tokens[at]) or tokens[at] in NUMBER):
        at += 1
    if any(t in WHICH or 'number' in quiet(t) for t in tokens[at+1:]):
        raise Unclear(f'How many and which one come before the thing, in the place for {where}')
    if sum('number' in quiet(t) and 'ending' not in quiet(t) or t == 'kwanto' for t in tokens[:at+1]) > 1:
        raise Unclear(f'{" ".join(tokens)}: one number to a thing. A number of several words has hyphens')
    if at+1 < len(tokens) and any(t in MORE for t in tokens[:at]):
        raise Unclear(f'{" ".join(tokens)}: words that describe come after the thing')
    if any(re.fullmatch(f'minuta(-({"|".join(NUMBER)}))+', t) for t in tokens) and not (len(tokens) == 2 and tokens[0].startswith('horono-')):
        raise Unclear('A minute follows its hour: horono-seti minuta-tri-des')
    if len(tokens) > 1 and any(t.startswith('horono-') for t in tokens) and not (tokens[0].startswith('horono-') and len(tokens) == 2 and tokens[1].startswith('minuta-')):
        raise Unclear('A clock time is the hour, 0 to 23, then the minute, and nothing else')
    lone = [t for t in tokens if t in ALWAYS_ALONE | FILL-{'kwanto'} or t == 'esi']
    if lone and len(tokens) > 1:
        raise Unclear(f'{lone[0]} stands alone, in the place for {where}')
    if tokens[-1] in MORE:
        raise Unclear(f'{tokens[-1]} needs a word after it')
    thing, after = word(tokens[at]), [word(t) for t in tokens[at+1:]]
    for i, x in enumerate(after):
        if x.get('word') in MORE and i+1 < len(after) and describes(after[i+1]):
            continue
        if not describes(x) and not (i == 0 and ('name' in x and 'word' in thing or x.get('word') == 'minuta')):
            raise Unclear(f'{" ".join(tokens)}: {join(x)} does not describe anything. Use di, a second sentence, or put the thing first')
    if after and describes(thing):
        raise Unclear(f'{" ".join(tokens)}: the thing comes first, then the words that describe it')
    return {'first': [word(t) for t in tokens[:at]], 'thing': thing, 'described by': after}


def shared_out(out):
    """Refuse a sentence that does not say who gets how many, or what is denied."""
    all_places = [('who', out['who']), *([('what', out['what'])] if 'what' in out else []), *((o, t) for o, t in out['places'])]
    if (out['no'] or out.get('no after modal')) and any(t['join'] == 'o' for _, t in all_places):
        raise Unclear('no with o has two readings. For neither, say e')
    if (out['no'] or out.get('no after modal')) and any(x['thing'].get('word') in NOBODY or x['thing'].get('number') == 'nula' or {'number': 'nula'} in x['first'] for _, t in all_places for chain in t['all'] for x in chain):
        raise Unclear('no beside nobody, nothing or zero has two readings. Deny it once')
    first = lambda t: [x for chain in t['all'] for x in chain[0]['first']]
    number = [i for i, (o, t) in enumerate(all_places) if o not in SPAN and any('number' in x and 'ending' not in x or x.get('word') == 'kwanto' for x in first(t))]
    many = [i for i, (_, t) in enumerate(all_places) if t['join'] == 'e' or any(x.get('word') in HOW_MANY for x in first(t))]
    if number and set(number+many) != {number[0]}:
        raise Unclear('Each of them, or together? Use one sentence for each')
    if len({x['word'] for _, t in all_places for x in first(t) if x.get('word') in HOW_MANY}) > 1:
        raise Unclear('Two how-many words in one claim can be read two ways. Use two sentences')


def mean(parts):
    """Say what a claim comes to: one plain sentence for each thing in a joined list, and how many it speaks of."""
    places = {k: v for k, v in [('who', parts['who']), ('what', parts.get('what')), *enumerate(t for _, t in parts['places'])] if v}
    split = [[(k, dict(join=None, all=[c])) for c in v['all']] if v['join'] == 'e' else [(k, v)] for k, v in places.items()]
    out = []
    for one in itertools.product(*split):
        now, one = {**{k: v for k, v in parts.items() if k != 'link'}, 'places': [list(p) for p in parts['places']]}, dict(one)
        for k, v in one.items():
            if isinstance(k, int):
                now['places'][k][1] = v
            else:
                now[k] = v
        out.append(write(now))
    words = {x.get('word') for v in places.values() for c in v['all'] for x in c[0]['first']}
    denied = parts['no'] or parts.get('no after modal')
    how = 'none of them' if 'tota' in words and denied else 'every one' if 'tota' in words else 'some, not all' if 'kelka' in words else ''
    return {'claims': out, **({'of how many': how} if how else {})}


def things(tokens, where):
    """Read the words that fill one place, as a list joined by e or o. Each entry is a thing, then the things it belongs to."""
    parts, joins = split_on(tokens, {'e', 'o'})
    if len(set(joins)) > 1:
        raise Unclear(f'e and o in one place can be read two ways, in the place for {where}')
    if any(p and p[0].startswith('horono-') for p in parts) and any('minuta' in p for p in parts):
        raise Unclear('Strict Auma has one clock form: horono-seti minuta-tri-des')
    chains = [[item(x, where) for x in split_on(p, {'di'})[0]] for p in parts]
    if any(x['thing'].get('word') == 'horono' and ('number' in x['thing'] and len(c) > 1 or any(f.get('ending') == 'imo' for f in x['first']+x['described by'])) for c in chains for x in c):
        raise Unclear('A clock time is the hour, 0 to 23, then the minute, and nothing else')
    return {'join': joins[0] if joins else None, 'all': chains}


def teller(text, base, how):
    """Read one source: a name, a tool, or persona alone. Raise Unclear for anything else."""
    words = text.split(' ')
    first, rest = words[0], words[1:]
    if (base, text) == ('fabulo', 'mi') or text == 'persona':
        pass
    elif is_name(first):
        word(first)
        if rest:
            raise Unclear(f'{text}: one name. Join the parts of a full name with a hyphen')
        if also_a_word(first):
            raise Unclear(f'{first} is also a word. Say de persona {first}')
    elif first == 'persona' and len(rest) == 1 and is_name(rest[0]):
        word(rest[0])
    elif first in TOOL and (not rest or len(rest) == 1 and is_name(rest[0]) or len(rest) == 2 and rest[0] == 'di' and is_name(rest[1])):
        if (base, how) == ('udito', ['ra']):
            raise Unclear(f'{first} was not there, so it is udito and not udito-ra')
    else:
        raise Unclear(f'{text} is not one source. Give one name, one tool, or persona alone')
    return things(words, 'who it came from')


def start(text):
    """Read what stands before the sentence itself."""
    if text == SILENT:
        return {'word': SILENT, 'from': []}
    first, *more = text.split(', de ')
    head, _, nearest = first.partition(' de ')
    base, *how = head.split('-')
    if FILL & set(text.replace(',', '').split(' ')):
        raise Unclear('A start does not ask. To ask, say: de sapa?')
    if base not in KNOW or len(how) > 1 or how and how[0] not in KNOW[base]:
        raise Unclear(f'{head} is not a start')
    tellers = ([nearest] if nearest else [])+more
    if head == 'padi-ra' and (len(tellers) != 1 or tellers[0].split(' ')[0] not in TOOL):
        raise Unclear('padi-ra names what can show it: padi-ra de dosio Proba-Log. Without that, say padi')
    if tellers and base not in ('udito', 'fabulo') and head != 'padi-ra' or how == ['la'] and len(tellers) > 1:
        raise Unclear(f'{head} does not take that name')
    if len(tellers) > 2 or more and not nearest or len(set(tellers)) < len(tellers):
        raise Unclear('One name, and one more at most')
    if head == 'udito-ra' and not tellers:
        raise Unclear('udito-ra always names who was there, or says de persona')
    return {'word': base, **({'strength': how[0]} if how else {}), 'from': [teller(t, base, how) for t in tellers]}


def read(sentence):
    """Take one strict sentence apart, or raise Unclear."""
    text = sentence
    if len(text) > LONGEST:
        raise Unclear(f'Longer than {LONGEST} letters. Use more sentences')
    if text.endswith(' no ka?'):
        raise Unclear('no ka? makes a claim and asks at once. Say the claim with its start, and ask by itself')
    link, _, rest = text.partition(' ')
    if link in LINK:
        inner = read(rest)
        if inner.keys() & {'alone', 'takes back', 'link', 'wish'} or inner['ask'] or text.endswith('?'):
            raise Unclear(f'After {link} comes a claim')
        return {'link': link, **inner}
    if text in ALONE:
        return {'alone': text}
    if text == 'korigo.':
        raise Unclear('korigo takes back one claim. Say that claim again after it: korigo, nuna, ponta te rompi.')
    if text.startswith('korigo, '):
        back = read(text.removeprefix('korigo, '))
        if back.keys() & {'alone', 'takes back', 'wish'} or text.endswith('?'):
            raise Unclear('Only a claim can be taken back')
        return {'takes back': back}
    if not re.fullmatch(r"[^\s,.?]+(?: [^\s,.?]+)*(?:, [^\s,.?]+(?: [^\s,.?]+)*)*[.?]", text):
        raise Unclear('Single spaces, a comma after the start, and . or ? at the end')
    out, (*head, body) = {}, text[:-1].split(', ')
    if head:
        out['start'] = start(', '.join(head))
    tokens = body.split(' ')
    if not head and is_name(tokens[0]) and also_a_word(tokens[0]):
        raise Unclear(f'{tokens[0]} opens the sentence, and it is also a word. If it is a name, say persona {tokens[0]}')
    if tokens[0] == 'moga':
        if head:
            raise Unclear('A wish claims nothing, so it takes no start')
        out['wish'] = bool(tokens.pop(0))
    fill = FILL & set(tokens)
    out['ask'] = tokens.pop(0) if tokens and tokens[0] in ASK else None
    if 'wish' in out and (fill or out['ask']):
        raise Unclear('A wish does not ask')
    if len(fill)+bool(out['ask']) != text.endswith('?'):
        raise Unclear('A question has one asking word and ? at the end')
    at = next((i for i, t in enumerate(tokens) if t in TIME), None)
    if at is None:
        raise Unclear('No time word. Say pasa, fura, sta, suda, te, ven or abi before the action')
    out['who'], tokens = things(tokens[:at], 'who'), tokens[at:]
    out['time'] = [tokens.pop(0)]
    if tokens and tokens[0] in TIME:
        if out['time'][0] not in FIRST or tokens[0] in FIRST:
            raise Unclear('Two time words: pasa or fura comes first')
        out['time'].append(tokens.pop(0))
        if out['time'][1] == 'sen-tempo':
            raise Unclear('sen-tempo says nobody said when, so no other time word fits')
    if tokens[:1] == ['tari']:
        out['tari'] = bool(tokens.pop(0))
    if 'wish' in out and (out['time'] != ['fura'] or 'tari' in out):
        raise Unclear('A wish is about what is to come: moga tu fura esi sana')
    out['no'] = tokens[:1] == ['no'] and bool(tokens.pop(0))
    if tokens and tokens[0] in MODAL:
        out['modal'] = tokens.pop(0)
        out['no after modal'] = tokens[:1] == ['no'] and bool(tokens.pop(0))
    if not tokens or tokens[0] in SMALL | FILL | WHICH:
        raise Unclear('No action')
    out['action'] = word(tokens.pop(0))
    if not out['action'].keys() & {'word'} or 'number' in out['action']:
        raise Unclear('A name or a number is not an action')
    cut = next((i for i, t in enumerate(tokens) if t in OPEN), len(tokens))
    if cut:
        out['what'] = things(tokens[:cut], 'what')
        if out['action'].get('word') not in STATE and any(describes(chain[0]['thing']) for chain in out['what']['all']):
            raise Unclear(f'{" ".join(tokens[:cut])} describes, and here a thing is needed. How something is done has no place yet')
    out['places'], tokens = [], tokens[cut:]
    while tokens:
        cut = next((i for i, t in enumerate(tokens[1:], 1) if t in OPEN), len(tokens))
        out['places'].append([tokens[0], things(tokens[1:cut], tokens[0])])
        tokens = tokens[cut:]
    used = [o for o, _ in out['places']]
    twice = {o for o in used if o != 'en' and used.count(o) > 1}
    if twice:
        raise Unclear(f'{min(twice)} stands there twice, so it is not clear what goes with it. Use two sentences')
    if out['action'].get('ending') == 'iva' and 'what' in out or 'par' in used and out['action'].get('ending') != 'iva':
        raise Unclear('With -iva the thing it happened to stands in front, and par names who did it. par goes nowhere else')
    shared_out(out)
    return out


def say(place):
    """Turn the things in one place back into words."""
    one = lambda x: ' '.join(map(join, [*x['first'], x['thing'], *x['described by']]))
    return f" {place['join']} ".join(' di '.join(map(one, chain)) for chain in place['all'])


def write(parts):
    """Turn the parts back into the sentence. write(read(x)) is always x."""
    if 'alone' in parts:
        return parts['alone']
    if 'takes back' in parts:
        return 'korigo, '+write(parts['takes back'])
    head = parts['link']+' ' if 'link' in parts else ''
    if 'start' in parts:
        s = parts['start']
        head += join(s)+''.join((' de ' if not i else ', de ')+say(t) for i, t in enumerate(s['from']))+', '
    out = ['moga'*('wish' in parts), parts['ask'], say(parts['who']), *parts['time'], 'tari'*('tari' in parts), 'no'*parts['no'], parts.get('modal'), 'no'*parts.get('no after modal', False),
           join(parts['action']), say(parts['what']) if 'what' in parts else '', *(f'{o} {say(t)}' for o, t in parts['places'])]
    text = head+' '.join(x for x in out if x)
    return text+('?' if parts['ask'] or set(re.split(r'[ ,]+', text)) & FILL else '.')


def lookalikes():
    """Today's words that look as if they carry a piece, and those where what is left is a real word."""
    looks, tempting = [], {}
    plain = [w for w in count.WORDS if '-' not in w]
    for w in plain:
        if any(w.startswith(f) and len(w) > len(f) for f in M.FRONT) or any(w.endswith(e) and len(w) > len(e) for e in (*M.STRENGTH, *M.BUILDER)):
            looks.append(w)
        found = [M.say(p) for p in M.parse(w, plain) if sum(map(bool, p)) > 1]
        if found:
            tempting[w] = found
    return looks, tempting


if __name__ == '__main__':
    if sys.argv[1:] == ['--lookalikes']:
        looks, tempting = lookalikes()
        print(len(looks), 'look as if they carry a piece;', len(tempting), 'would leave a real word:')
        for w, found in tempting.items():
            print(f'  {w} ({count.WORDS[w]}): {" | ".join(found)}')
    else:
        try:
            print(json.dumps(read(' '.join(sys.argv[1:])), ensure_ascii=False, indent=1))
        except Unclear as e:
            sys.exit(f'Not strict Auma. {e}')
