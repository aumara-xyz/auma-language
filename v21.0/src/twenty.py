"""Twenty ordinary AI answers, said again in version 21. Writes the table in ../CLEAR-TALK.md."""
from pathlib import Path
import re
import machine as M
import count as C
from spec import FEEL
from clear import KNOW, read

ROWS = [
    ('All the tests pass.', ['udito de kontrolo, tota proba esi bona'], 'It ran them, and it is reading you the result. Ask to see it.'),
    ('The tests should pass now.', ['padila, tota proba esi bona nau'], 'Nobody ran them. It is a rough guess.'),
    ('The file has 12 pages.', ['udito de dosio, ita teni des-du foliano'], 'It opened the file.'),
    ('The meeting is at three.', ['udito de tu, renkonta esi en horono-des-han'], 'You told it yourself. It did not look at a calendar.'),
    ('Your flight was cancelled.', ['udito de foliano, aviono di tu pasa esi kansela-iva'], 'It read a page. You can open the same one.'),
    ('The shop is closed today.', ['uditola, kompratano esi klosa hodi'], 'It heard this somewhere. Check before you go.'),
    ('The bug is probably on the login page.', ['padila, defekto esi en foliano di ensaluta'], 'A guess, and now it says so.'),
    ('I fixed the bug.', ['mi pasa repari defekto', 'udito de kontrolo, tota proba esi bona', 'padila, defekto fura no beni'], 'It answers for what it did. A check shows the result. That the bug stays gone is a guess.'),
    ('The numbers add up to 4,200.', ['padira, tota esi kuatro-mila-du-sento'], 'Worked out. It checked each step and can show you.'),
    ('The answer is 17.', ['padi, responda esi des-seti'], 'Worked out, not checked.'),
    ('This error keeps coming back.', ['udito de dosio, iti defekto abi beni'], 'It is reading a record you can read too.'),
    ('Water boils at 100 degrees.', ['uditola, akwa bulira en sento degreo'], 'From its training. It can not say where.'),
    ('Users prefer the blue one.', ['uditola, usari prefera ita blu'], 'No source it can name.'),
    ('This medicine is safe for children.', ['udito de kompratano, iti medika esi sekura por sinali'], 'The shop says so. The shop also sells it.'),
    ('She is a little annoyed with you.', ['padila, ta esi ikarila kontra tu'], 'A guess about a light anger. Nobody asked her.'),
    ('You will love this.', ['padila, tu fura ama iti'], 'A guess about you.'),
    ('He never sent it.', ['udito de dosio, mesaja no esi en iti', 'padila, ta pasa no senda mesaja'], 'It looked and found nothing. That it was never sent is a guess.'),
    ('That is impossible.', ['padila, ita no esi posibla'], 'It has not found a way. That is all.'),
    ('It will rain tomorrow.', ['udito de aplika, doma pluva fura beni'], 'A forecast, and you know whose.'),
    ('I wrote you a story about a child who flies.', ['fabulo de makino, sina pasa flugi en sielo'], 'It never happened. A machine made it up.'),
]


def unknown(sentence):
    """Words in a sentence that version 21 does not have. An empty list is what we want."""
    bases = {**C.WORDS, **KNOW, **FEEL}
    out = []
    for w in re.findall(r'[a-z]+(?:-[a-z]+)*', sentence):
        whole = w in C.WORDS or w in KNOW or all(p in C.WORDS or '-'+p in C.WORDS for p in w.split('-'))
        if not whole and not M.parse(w, bases):
            out.append(w)
    return out


if __name__ == '__main__':
    path = Path(__file__).resolve().parents[1]/'CLEAR-TALK.md'
    lines = ['| | The AI said | In Auma | What you can now see |', '| --- | --- | --- | --- |']
    lines += [f"| {i} | {e} | {'<br>'.join('`'+s+'`' for s in a)} | {w} |" for i, (e, a, w) in enumerate(ROWS, 1)]
    head, mid, tail = path.read_text().split('<!-- twenty -->')
    M.save(path, head+'<!-- twenty -->\n'+'\n'.join(lines)+'\n<!-- twenty -->'+tail)
    for _, a, _ in ROWS:
        for s in a:
            assert not unknown(s), (s, unknown(s))
            assert [r['knows by'] != 'not said' and 'unclear' not in r for r in read(s)] == [True], (s, read(s))
    print(sum(len(a) for _, a, _ in ROWS), 'sentences, every word known, every source read back')
