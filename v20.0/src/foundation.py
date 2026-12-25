"""The part of Auma that stays put. FOUNDATION.md and the canon are both written from this file."""

PROMISES = [
    ('Your words will stay yours to use. This promise has not started yet',
     'Today a word can still change, because nobody has spoken Auma with real people for long enough to hear what is wrong. '
     'The promise starts when real people have used the language and Peter Viviani says so in a numbered edition. '
     'From that day a word keeps its spelling and its meaning. If a word then turns out to hurt people somewhere, '
     'a second word is placed beside it and new lessons use the second one. The first is still understood.'),
    ('Rules can grow. They cannot turn around',
     'Later editions may add a rule where this page says nothing. They may not reverse one of the sixteen rules below.'),
    ('A retired spelling stays retired',
     'Old spellings never come back with a new meaning.'),
    ('Every word has a number for life',
     'The number, such as A0001, never changes and is never given to another word. Apps can store the number and never lose a learner’s progress.'),
    ('What you make in Auma is yours',
     'Speak it, write it, sing it, film it, sell what you made. You need no permission. The CC BY-SA license covers the files in this '
     'project: the course, the dictionary, the app. It claims nothing you say or make in the language.'),
    ('No teacher invents Auma, human or machine',
     'If something is missing here, a teacher says so and helps you say it another way. A guess is not a rule, however often it is repeated.'),
]

# rule = what to do. examples = lines a learner can say. Every line is checked against the dictionary.
RULES = [
    ('F01', 'One letter, one sound',
     'Say every letter, always the same way. There are 23 letters and five vowels: a, e, i, o, u, as in ah, eh, ee, oh, oo. Two vowels together are two sounds. Said fast, one may slide into the other, and OW-mah for auma is an accent, not a mistake. '
     'Names of people and places keep their own spelling and a capital letter. Everything else is small.',
     [('nau', 'now, said NAH-oo'), ('noma di mi esi Nami', 'my name is Nami')]),
    ('F02', 'Lean on the next-to-last vowel',
     'Every word leans on its next-to-last vowel. In a word with a hyphen, each part keeps its own lean. The lean never changes a meaning, so a wrong one is never a mistake. No two words will ever differ only in the lean or in a slide. '
     'A name keeps the sound its owner gives it.',
     [('auma', 'ah-OO-mah'), ('salama', 'sah-LAH-mah'), ('konosia', 'koh-noh-SEE-ah')]),
    ('F03', 'Who, does, what',
     'Say who acts, then the action, then what it touches. The action word never changes. To ask someone to do something, start with the action. '
     'We includes the person you are talking to. Mili leaves them out. In a sign, a letter or a book, use we only when it is true of whoever reads it.',
     [('mi koka sopa', 'I cook soup'), ('we tabera', 'we eat, and you are with us'), ('mili tabera', 'we eat, without you'), ('beni, plisa', 'come, please'), ('no kuri', 'don’t run')]),
    ('F04', 'Count and point before, describe after',
     'Numbers and pointing words come before the thing: un, iti, ita, tota, molta, poka, ambi, prima, fina, un-imo. Describing words come after it.',
     [('du tomo alta', 'two tall houses'), ('iti libro nova', 'this new book'), ('prima paso', 'the first step')]),
    ('F05', 'One or many',
     'A bare word can mean one or many. If it matters, count or say molta. Only these six have their own plural with -li: mili, tuli, tali, itali, akuli, sinali. These, for things close by, is itino. Do not add -li to anything else.',
     [('ami di mi', 'my friend, or my friends'), ('tri ami', 'three friends')]),
    ('F06', 'Di joins an owner',
     'Say the thing, then di, then who or what it belongs to. Chain them as far as you need.',
     [('tomo di ami di mi', 'my friend’s house')]),
    ('F07', 'Ke opens a sentence inside a sentence',
     'After a word like know, say or feel, ke introduces what you know, say or feel. Straight after a thing, ke says which one you mean. '
     'A small word like en or kon stays in front of ke.',
     [('mi sabe ke tu pude koka', 'I know that you can cook'), ('ami ke dona pano', 'the friend who gives bread'),
      ('pano ke ami dona', 'the bread that the friend gives'), ('tomo en ke mi habita', 'the house that I live in')]),
    ('F08', 'Asking',
     'For a yes or a no, put ka in front and change nothing else. For anything else, put the question word in front. A question inside a longer sentence stays exactly as it was. '
     'When you ask where something is, esi may stand before or after it.',
     [('ka tu voli akwa?', 'do you want water?'), ('kemo tu beni?', 'when do you come?'),
      ('mi no sabe kemo tu beni', 'I don’t know when you come'), ('mi no sabe ka ta beni', 'I don’t know whether they are coming')]),
    ('F09', 'No denies what comes right after it',
     'Put no straight in front of the thing you deny, and say it once. Move it and the meaning moves. When safety depends on it, ask the speaker to say it a second way.',
     [('tu no debe anda', 'you don’t have to go'), ('tu debe no anda', 'you must not go'),
      ('mi no pude anda', 'I can’t go'), ('mi pude no anda', 'I am able to stay away'), ('mi pasa no tabera', 'I didn’t eat')]),
    ('F10', 'Time goes before the action',
     'Pasa puts it in the past, fura in the future. Suda says it is already done, abi that it goes on or keeps happening. If you use two, pasa or fura comes first. '
     'Te is a moment ago, ven is about to. Leave them all out when the time is clear.',
     [('mi pasa tabera', 'I ate'), ('mi fura suda tabera', 'I will have eaten'), ('mi no suda tabera', 'I haven’t eaten yet'), ('mi te tabera', 'I just ate')]),
    ('F11', 'Turn it around with -iva',
     'To start with the thing that was acted on, say esi and add -iva to the whole action word. Par names who did it.',
     [('sopa esi koka-iva par ami', 'the soup is cooked by a friend')]),
    ('F12', 'Numbers without an end',
     'A small number in front of a bigger one multiplies it. A small number after a bigger one adds to it. Begin with the biggest part and join everything with hyphens. '
     'Never put un in front of des, sento, mila or milona. Bilona is a thousand million, trilona a thousand of those. For a decimal say pointo, then one digit at a time. '
     'Read phone numbers and codes one digit at a time.',
     [('des-du', '12'), ('du-des', '20'), ('tri-mila-han-sento', '3,500'), ('du-milona', '2,000,000'), ('tri pointo un kuatro', '3.14')]),
    ('F13', 'Clock and calendar',
     'A number after the word names it. A number before the word counts it. This works for days, months, hours and years. Use the 24-hour clock. A date is a day with -imo, then the month.',
     [('dina-un', 'Monday'), ('un dina', 'one day'), ('horono-tri', 'three o’clock'), ('tri horono', 'three hours'),
      ('horono-des-han e tri-des minuta', '15:30'), ('du-des-han-imo dina di mensa-des-du', '25 December'), ('anua-du-mila-du-des-heksa', 'the year 2026')]),
    ('F14', 'More and less',
     'Plu is more, min is less, maks is most, minim is least. They go before the quality. Ke names what you compare with.',
     [('sanita esi plu importa ke moneta', 'health is more important than money'), ('maks alta', 'tallest')]),
    ('F15', 'Say how you know',
     'If you want to, start with your source and pause: nuna I saw it, udito I heard it, padi I worked it out, intu I feel it. In writing the pause is a comma. It covers that one sentence. It tells people what to ask you next. It proves nothing.',
     [('udito, ta esi en tomo', 'I hear they are at home')]),
    ('F16', 'New words come last',
     'First say it with words everyone has. If that keeps failing, propose a word. It must be easy to hear, at least two letters away from every other word, and harmless in the big languages. It becomes Auma only in a numbered edition.',
     [('dolo en kabesa', 'headache')]),
]

# The long way round, for a bad line, a noisy room or a word that is easy to mishear.
CLEAR_FORMS = [
    ('kemo / keno', 'when / why', 'en kosa tempo tu beni? · por kosa tu beni?', 'At what time are you coming? · What are you coming for?'),
    ('nau / no', 'now / not', 'mi tabera nau', 'I eat now (put nau at the end, where no never stands)'),
    ('we / mili', 'we with you / we without you', 'tu e mi · mi e ami di mi, no tu', 'you and me · me and my friend, not you'),
    ('tu / du', 'you / two', 'un, du', 'one, two (count up to it)'),
    ('besa / pesa', 'kiss / fish', 'mi voli pesao', 'I want fish (pesao is fish on a plate)'),
    ('amala / amara', 'unconditional love / romantic love', 'mi ama tu koma ami · mi voli besa tu', 'I love you as a friend · I want to kiss you'),
    ('ami / a mi', 'friend / to me', 'dona iti a mi', 'give this to me (lean on the last word)'),
    ('bilona', 'a thousand million', 'mila milona', 'a thousand million, for people whose billion is bigger'),
    ('any number', '', 'tri-des. tri, nula.', 'Thirty. Three, zero. (say it again digit by digit)'),
]

# Left open on purpose. Each can be added later without breaking a sentence anyone says today.
OPEN = [
    'What exactly solo (only) picks out in a long sentence. Say the other half: “I want water. I don’t want coffee.”',
    'How to say “if I had known”. For now say both halves: “I didn’t know. I didn’t come.”',
    'Names for the letters.',
    'Fractions beyond medi (half) and kuarta (quarter).',
    'More words that can take -iva, -isto, -tano, -ao and -li. Use the ones in the dictionary.',
    'Who decides if Peter Viviani no longer can. This needs his answer. No edition should pretend it is settled.',
]

RETIRED = ('suka ano anoli sega siti tero kalda animao buka suki kibo negra asola '
           'skirvi deja todi pasuna nu na justa agon despues lingua kanita skrivita kokata lavita').split()


def as_data(changes, waiting):
    return dict(
        title='The Auma Foundation', edition='20.0',
        decider='Peter Viviani decides what enters an edition. Every change needs a numbered edition with its reason.',
        promises=[dict(title=a, text=b) for a, b in PROMISES],
        rules=[dict(id=i, title=t, rule=r, examples=[dict(auma=a, english=e) for a, e in ex]) for i, t, r, ex in RULES],
        clearForms=[dict(words=w, meanings=m, sayInstead=a, english=e) for w, m, a, e in CLEAR_FORMS],
        openOnPurpose=OPEN,
        retiredSpellings=RETIRED+[x['old'] for x in changes],
        changedWords=[dict(x) for x in changes],
        waitingForFounder=[dict(x) for x in waiting],
    )


def page(f):
    out = ['# The Auma Foundation', '',
           '*Edition 20.0. This page is the part of Auma that is meant not to move. The words themselves can still change, see the first promise. It fits in ten minutes.*', '',
           'In 1889 a made-up language called Volapük had hundreds of clubs. Then its speakers fell out with its inventor over who could change it, and most of them left. '
           'Esperanto, published in 1887, is still spoken. One reason: in 1905 its speakers agreed on a small book of rules that nobody may change, not even its author. '
           'Everything else was free to grow. This page is that small book for Auma.', '',
           '## Six promises', '']
    for i, p in enumerate(f['promises'], 1):
        out += [f"{i}. **{p['title']}.** {p['text']}"]
    out += ['', '## Sixteen rules', '',
            'If you know these and a few hundred words, you can say almost anything. If another page, app or teacher disagrees with this list, this list wins.', '']
    for i, r in enumerate(f['rules'], 1):
        out += [f"### {i}. {r['title']}", '', r['rule'], '', '| Auma | English |', '| --- | --- |']
        out += [f"| `{x['auma']}` | {x['english']} |" for x in r['examples']]
        out.append('')
    out += ['## When the line is bad', '',
            'Some short words sit one sound apart. They stay because they are everyday words. Use the long way when it matters.', '',
            '| Easy to mishear | They mean | Say this instead | In English |', '| --- | --- | --- | --- |']
    out += [f"| `{x['words']}` | {x['meanings']} | `{x['sayInstead']}` | {x['english']} |" for x in f['clearForms']]
    out += ['', '## Left open on purpose', '',
            'These are holes we know about. Filling them later will not break a sentence anyone says today.', '']
    out += ['- '+x for x in f['openOnPurpose']]
    out += ['', '## Who decides', '', f['decider']+' Anyone can propose. Start in the [Community Garden](../v19.0/GARDEN.md), and run '
            '`python3 v20.0/src/new_word.py yourword` first.', '',
            '## Words changed in this edition', '',
            'Words can still change until the first promise starts. [Why each one moved](WORDS-ABROAD.md).', '']
    for title, milder in [('These insulted or hurt people, or were heard as another word:', False), ('These had a milder problem somewhere and a clean replacement:', True)]:
        out += [title, '', '| Before | Now | Meaning |', '| --- | --- | --- |']
        out += [f"| {x['old']} | **{x['new']}** | {x['meaning']} |" for x in f['changedWords'] if bool(x.get('milder')) == milder]
        out.append('')
    out.pop()
    if f['waitingForFounder']:
        out += ['', 'Waiting for the founder’s word, because it is protected: '
                + ', '.join(f"{x['old']} → {x['new']} ({x['meaning']})" for x in f['waitingForFounder'])+'.']
    out.append('')
    return '\n'.join(out)
