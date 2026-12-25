"""Read everyday Auma and report only what is openly said. One record for each sentence.

    python3 clear.py "nunara, tota proba esi bona"

It reads fixed places. It never guesses. If something is in the wrong place or not a word, it says so in "unclear".
For a form that comes apart one way only, see strict.py.
"""
import json
import re
import sys
import count
import machine as M
from passing import source
from spec import KNOW as SOURCES, FEEL, FABULO

KNOW = {**SOURCES, 'fabulo': FABULO}
TIME = dict(pasa='past', fura='future', suda='already done', te='a moment ago', ven='about to', abi='goes on or keeps happening', sta='right now',
            **{'sen-tempo': 'time not said'}, nau='now', hodi='today', doma='tomorrow', yesta='yesterday')
MODAL = dict(pude='can', debe='must', devri='should', moga='might')
SILENT = 'no pali'
JOIN = dict(porke='because', enton='so, then', bado='even so', si='if')
SENSE = {'vela', 'mira', 'rongo', 'toka', 'senti'}
QUESTION = {'sapa', 'kosa', 'ketu', 'komo', 'kemo', 'keno', 'kwanto'}
GROUP = dict(we='you are included', mili='you are left out')


def marker(word):
    """Return (word, strength) if this is one of the ways of knowing."""
    if word in KNOW:
        return word, ''
    return (word[:-2], word[-2:]) if word[:-2] in KNOW and word[-2:] in KNOW[word[:-2]] else None


def known(word):
    """A word with a capital letter is a name."""
    return word[0].isupper() or word in count.WORDS or word in QUESTION or all(p in count.WORDS or '-'+p in count.WORDS for p in word.split('-')) or \
        bool(marker(word)) or bool(M.parse(word, {**count.WORDS, **FEEL}))


WHO = r"(?:persona(?: [^\W\d_][\w’'-]*)?|[^\W\d_][\w’'-]*(?: di [^\W\d_][\w’'-]*)?)"


def answer(body):
    """Read a start that stands alone, the answer to nuna? or de sapa?: 'udito de Nami', 'padila'. None if it is not one."""
    found = re.fullmatch(rf"([a-z]+)(?: de ({WHO}(?: (?:e|o) {WHO})*))?(?:, de ({WHO}))?", body)
    if not found or not marker(found[1]) or found[3] and not found[2]:
        return None
    word, teller, before = found.groups()
    base, how = marker(word)
    if teller and base not in ('udito', 'fabulo') or any(w in TIME or w in MODAL or w == 'esi' for w in (teller or '').split()):
        return None
    out = {'answers': 'how they know', 'knows by': KNOW[base][how or 'plain'], 'asked or told': 'told'}
    if teller:
        out['from'] = teller
    if before:
        out['and before that from'] = before
    if base == 'udito' and (source(teller) == 'several' or how == 'ra' and source(teller) in (None, 'us')):
        out.update({'knows by': KNOW[base]['la'], 'unclear': f'{word} needs one name, so it counts as uditola'})
    return out


def one(text):
    asked = text.endswith('?')
    body = text.rstrip('.?!').strip()
    out, unclear = {'knows by': 'not said'}, []
    alone = None if asked else answer(body)
    if alone:
        return alone
    agree = asked and re.fullmatch(r'(.+?),? no ka', body)
    if agree:
        # It makes a claim and asks you to agree, so it counts as told.
        body, asked = agree[1], False
    link, _, after = body.partition(' ')
    if link in JOIN and after:
        out['joined by'], body = JOIN[link], after
    first, pause, rest = body.partition(',')
    word, _, teller = first.strip().partition(' de ')
    if pause and first.strip() == SILENT:
        out['knows by'], body = 'the speaker keeps that back', rest
    if pause and first.strip() == 'korigo' and rest.strip():
        return {'takes back': one(rest.strip()+('?' if asked else '.'))}
    if pause and marker(word):
        base, how = marker(word)
        out['knows by'] = KNOW[base][how or 'plain']
        if teller and base not in ('udito', 'fabulo'):
            unclear.append(f'{word} is your own, so it can not come from somebody else')
        if teller:
            out['from'] = teller
        if base == 'udito' and (source(teller) == 'several' or how == 'ra' and source(teller) in (None, 'us')):
            out['knows by'] = KNOW[base]['la']
            unclear.append(f'{word} needs one name, so it counts as uditola')
        if teller and re.match(r' de [^,]+,', rest):
            before, _, rest = rest.partition(',')
            out['and before that from'] = before.strip().removeprefix('de ')
            rest = rest if ',' not in before else ''
        body = rest
    words = re.findall(r'[^\W\d_]+(?:-[^\W\d_]+)*', body)
    if words == ['de', 'sapa'] and asked:
        return {'asks for the source': 'from whom', 'asked or told': 'asked'}
    if words == ['korigo']:
        return {'takes back': 'I was wrong'}
    if words[:1] == ['ka'] and len(words) == 2 and marker(words[1]) or asked and len(words) == 1 and marker(words[0]):
        return {'asks for the source': KNOW[marker(words[-1])[0]]['plain'], 'asked or told': 'asked'}
    unclear += [f'{w} is a way of knowing, in the wrong place' for w in words if marker(w)]
    unclear += ['ka stands in front of the question' for w in words[1:] if w == 'ka']
    unclear += [f'{w} is not a word I can read' for w in words if not known(w)]
    if out['knows by'] == 'not said' and words[:1] == ['mi'] and len(words) > 1 and not asked and not SENSE & set(words):
        out['knows by'] = 'it is about the speaker'
    feelings = [(p, w) for w in words for p in M.parse(w, FEEL)[:1]]
    out['asked or told'] = 'asked' if asked or words[:1] == ['ka'] or QUESTION & set(words[:2]) else 'told'
    if agree:
        out['asked or told'] = 'told, and you are asked to agree'
    if words[:1] == ['moga']:
        if out['knows by'] == 'not said' and not {'pasa', 'te', 'suda', 'sta', 'abi', 'tari'} & set(words):
            out.update({'knows by': 'it claims nothing', 'asked or told': 'wished'})
        else:
            unclear.append('a wish is about what is to come, and takes no start')
    if 'tari' in words:
        out['real or not'] = 'only imagined, and it says that it is not so' if out.get('joined by') == 'if' or 'no' in words else 'only imagined: it would be so if things were different'
        unclear += [f'{w} opens a second claim, so give it its own sentence' for w in words[1:] if w in ('bado', 'porke')]
    elif out.get('joined by') == 'if':
        out['real or not'] = 'open: it may be so'
    out['when'] = ', '.join(TIME[w] for w in words if w in TIME) or 'not said'
    out['can or must'] = ', '.join(MODAL[w] for w in words if w in MODAL)
    out['denied'] = ' '.join(words[i+1] for i, w in enumerate(words[:-1]) if w == 'no')
    out['who is in'] = ', '.join(GROUP[w] for w in words if w in GROUP)
    out['feeling'] = ', '.join(M.say(p) for p, _ in feelings)
    out['unclear'] = '; '.join(unclear)
    return {k: v for k, v in out.items() if v}


def lower(text):
    """Drop the capital that opens a sentence, if the list knows the word. Every other capital is a name: Amara, Hana, Ma."""
    return re.sub(r'(^|[.?!]\s+)([^\W\d_]+(?:-[^\W\d_]+)*)', lambda m: m[1]+(m[2].lower() if known(m[2].lower()) else m[2]), text.strip())


def read(text):
    """Return one record for each sentence. A source never reaches past its own sentence."""
    return [one(s) for s in re.findall(r'[^.?!]+[.?!]?', lower(text)) if re.search(r'\w', s)]


if __name__ == '__main__':
    print(json.dumps(read(' '.join(sys.argv[1:])), ensure_ascii=False, indent=1))
