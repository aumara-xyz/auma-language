"""How linked claims hang together. One reading for each pattern.

    porke  because     enton  so, then     bado  even so     ke  what was said, known or wanted     si  if

  1. A sentence with no link stands on its own. It starts clean: whatever came before is closed.
  2. porke, enton, bado and ke join their sentence to the one just before it, and to nothing else.
  3. After ke you are inside what was said or known, until a sentence with no link.
     After si you are inside what is only supposed, until its enton is done. What follows is claimed again.
  4. si opens a condition and one enton closes it. Several si in a row all have to hold. Between si and its enton
     nothing else fits, but a si sentence may have one ke.

What stands inside is not claimed by the speaker.

    mi sta sabe. ke tu fura beni.                   I know that you will come.
    si pluva fura beni. enton mi fura no beni.      If it rains, I won't come.
    pluva pasa beni. enton Nami pasa pali. ke ponta pasa rompi.
"""
from strict import LINK, Unclear


def tie(links):
    """Take the link of each sentence, None for none. Return for each: the sentence it joins, and what it stands inside."""
    out, inside, open_if, had_ke = [], (), None, False
    for i, link in enumerate(links):
        if open_if is None and link != 'ke' and inside and inside[-1][0] == 'supposed':
            inside = inside[:-1]
        if open_if is not None and not (link in ('si', 'enton') or link == 'ke' and not had_ke):
            raise Unclear(f'Sentence {i+1}: every si needs its enton first')
        if link is None:
            inside, to = (), None
        elif link == 'si':
            if open_if is None:
                open_if, inside = i, (*inside, ('supposed', i))
            to, had_ke = open_if if open_if != i else None, False
        elif i == 0:
            raise Unclear(f'{link} needs a sentence before it')
        elif link == 'ke':
            to, had_ke = i-1, open_if is not None
            if open_if is None:
                inside = (*inside, ('content', i-1))
        else:
            to, open_if = (open_if if open_if is not None and link == 'enton' else i-1), None
        out.append(dict(link=link, joins=to, inside=inside if not (link == 'ke' and open_if is not None) else (*inside, ('content', i-1))))
    if open_if is not None:
        raise Unclear('The last si has no enton')
    return out


def claimed(tied):
    """True if the speaker stands behind the sentence."""
    return not tied['inside']
