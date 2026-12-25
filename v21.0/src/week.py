"""The first week as data. Writes ../WEEK-ONE.md, and checks that no day uses a word or a piece from a later day."""
from pathlib import Path
import re
import count as C
import machine as M
from spec import FABULO, KNOW

OUT = Path(__file__).resolve().parents[1]
# title | new words | new pieces | sentences to say that night
DAYS = [
    ('Say how you feel, and get help', 'salama mi tu ta ama esi hapi trisa ikari lasa  no komprende ripeta plisa kosa vorto', 'la ra na',
     ['mi ama tu.|I love you.', 'mi amara tu.|I love you deeply.', 'mi esi hapila.|I’m pleased.', 'ta esi trisara.|They’re grieving.',
      'mi no komprende.|I don’t understand.', 'ripeta, plisa.|Say it again, please.', 'kosa vorto?|Which word?']),
    ('Ask, and know if you’re invited', 'ka ya e we mili voli sabe beni tabera akwa iti musika komika ajabu', '',
     ['ka tu voli akwa?|Do you want water?', 'we tabera.|We’re eating, you too.', 'mili tabera.|We’re eating, without you.', 'mi amala iti musika.|I like this music.',
      'iti esi komika!|This is funny!', 'iti esi ajabu.|This is weird.', 'mi no sabe.|I don’t know.']),
    ('Count everything with twelve words', 'nula un du tri kuatro han heksa seti soka suna des sento dina mensa', '',
     ['des-seti|17', 'kuatro-des-heksa|46', 'suna-sento-suna-des-suna|999', 'iti esi dina-tri.|It’s Wednesday.', 'mensa-des-du|December']),
    ('Were you there?', 'nuna udito padi intu de sapa pali pasa korigo', '',
     ['nuna, ta pasa beni.|I was there, they came.', 'udito de Nami, ta pasa beni.|Nami told me they came.', 'padila, ta pasa beni.|A rough guess: they came.', 'intu, ta esi trisa.|I just feel it: they’re sad.', 'nuna?|Were you there?', 'de sapa?|From whom?',
      'mi no voli pali.|I don’t want to say.', 'korigo.|I was wrong.']),
    ('A guessing game: build a word, let a friend guess it', 'lero koka kanta libro hanini', 'ari tano sa',
     ['hapisa|happiness', 'kokari|someone who cooks', 'kantari|someone who sings', 'lerari|someone who learns', 'lerotano|a place to learn', 'librotano|a place of books', 'mi haninira tu.|I miss you so much.']),
    ('Turn a word around', 'sana kalma legi bona adilu', 'ma re no ori',
     ['iti esi noadilu!|This isn’t fair!', 'mi esi nosana.|I’m ill.', 'relegi iti, plisa.|Read this again, please.', 'mi malero tu.|I teach you.', 'mi orikalma.|I’m calming down again.', 'iti esi nobona.|This is bad.']),
    ('Nothing new. Look what you can do', '', '',
     ['salama! ka tu esi sana?|Hello! Are you well?', 'ya. mi esi lasala. e tu?|Yes. A bit tired. And you?', 'Nami pasa pali, ta voli beni.|Nami said they want to come.', 'nuna, ta pasa kanta. iti pasa esi komikara!|I was there, they sang. It was hilarious!']),
]


def late(days=DAYS):
    """Every (day, word) that is used before it is taught."""
    out, words, pieces = [], set(), set()
    for n, (_, new, more, lines) in enumerate(days, 1):
        words |= set(new.split())
        pieces |= set(more.split())
        starts = {w: 1 for w in (*KNOW, 'fabulo') if w in words}
        for line in lines:
            for token in re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*", line.split('|')[0]):
                if token[0].isupper() or token in words or all(p in words for p in token.split('-')):
                    continue
                if not any(set(filter(None, (f, s, b))) <= pieces for f, base, s, b in M.parse(token, {**{w: 1 for w in words}, **starts})):
                    out.append((n, token))
    return out


HEAD = '''# The first week

One step a day, fifteen minutes, with one friend. **Nobody has tried it yet.** You would be the first.

Start here: [day 1](DAY-ONE.md) · [day 2](DAY-TWO.md) · [day 3](DAY-THREE.md) · [day 4](DAY-FOUR.md) · [day 5](DAY-FIVE.md) · [day 6](DAY-SIX.md) · [day 7](DAY-SEVEN.md)

**Before any lesson, day 0:** think of somebody you love, and say one true `mi ama tu`. [Day 1](DAY-ONE.md) starts with it.
'''
TAIL = '''
**Why it is in this order**

Four AI reviewers each imagined a learner who quits, three of them on day 5 and one on day 2. This order answers them. No real learner has.

- **Repair phrases on day 1.** You will get stuck on the first evening, so you can say so.
- **Questions on day 2,** numbers on day 3.
- **The past on day 4,** because nuna is about something that already happened.
- **Day 5 is a game.** One person builds a word, the other guesses what it means. No list to learn.
- **-sa is on day 5,** the quality of: `hapisa` happiness.
- **Things friends say:** this is funny, this is weird, not fair, I miss you. `komika`, `ajabu`, `adilu` and `hanini` are new. An AI reviewer, Gemini, pointed at the holes.
- **Day 7 has no new words.** It is for finding out what stayed.

**On day 4, together with intu:** a feeling about a person is still a claim about them. `intu, ta esi ikari` is fine to say to a friend and cruel to post.

**The week after:** `fura` for what is to come, `fabulo` for what never happened, the clock, your age and a full date. [Small questions](QUESTIONS.md) has the answers.

**What to watch.** Day 1 has the most new words, and three of its lines are learned whole. Day 3 is a pattern: twelve number words, no exceptions. I said all 1,000 numbers from 0 to 999 by rule, read them back, and got every one right. If learners drown, stretch days 5 and 6 over a second week and leave days 1 to 4 alone.

**The old hand of five** (six is han-un, five and one) saves four words and makes numbers longer: 99 is `han-kuatro-des-han-kuatro`. Peter dropped it himself in December 2025. Keep it as a trick for remembering: show six on your fingers.
'''

if __name__ == '__main__':
    assert not late(), late()
    for _, new, _, _ in DAYS:
        assert all(w in C.WORDS for w in new.split()), [w for w in new.split() if w not in C.WORDS]
    many = [len(new.split()) for _, new, _, _ in DAYS]
    rows = ['| Day | The unlock | New words | What you can say that night |', '| --- | --- | --- | --- |']
    for n, (title, new, more, lines) in enumerate(DAYS, 1):
        show = ', '.join(('**-'+p+'**' if p not in M.FRONT else f'**{p}-**') for p in more.split())
        rows.append(f"| **{n}** | **{title}** | {show+'<br>' if show else ''}{', '.join(new.split())} | {'<br>'.join('`'+a+'` '+b for a, b in (x.split('|') for x in lines))} |")
    pieces = sum(len(m.split()) for _, _, m, _ in DAYS)
    M.save(OUT/'WEEK-ONE.md', '\n'.join([HEAD, *rows, '', f'**By day 7:** {sum(many)} words, {pieces} pieces, four ways to say how you know, and every number to 999. At most {max(many)} new words a day, and none on day 7.', TAIL.strip()])+'\n')
