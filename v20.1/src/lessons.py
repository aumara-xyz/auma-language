"""What changes in the 84 days. New steps go at the end of a day, so every older step keeps its address."""

# (day, step) → fields to replace
EDITS = {
    (1, 1): dict(content='Say the five vowels slowly, and say every vowel you see. Now lean a little on the next-to-last one. Auma is ah-OO-mah. Bona is BOH-nah. '
                         'Every word works this way. The lean never changes a meaning, so nobody marks you down for it.'),
    (2, 16): dict(content='Say sento for 100. Now distinguish 36 from 63. On Day 52 the same idea takes you into the millions.'),
    (52, 7): dict(explanation='Mila is one thousand, sento is one hundred and des is ten.'),
    (75, 5): dict(sentence='prima paso sempre esi difisa'),
    (75, 10): dict(content='mala is evil/wicked, peno is sorrow/grief, riska is risky/daring, santa is sacred/holy, tirsta is thirsty, furiosa is furious, viva is alive/vibrant, debi is weak (emotionally).'),
    (77, 7): dict(options=['prima paso rara esi difisa', 'prima paso sempre esi fasila', 'prima paso sempre esi difisa']),
    (83, 4): dict(content='Use un before a counted noun. Uno stands alone. Milona is a million, bilona is a thousand million and trilona is a thousand of those. '
                          'Medi is half and kuarta is a quarter. Pointo is the decimal point. Compare the listed ordinals below.'),
}


def explain(title, content, auma, english):
    return dict(type='explain', title=title, content=content, aumaText=auma, englishText=english)


def quiz(question, answer, wrong, explanation):
    return dict(type='quiz', question=question, options=[answer, *wrong], correctIndex=0, explanation=explanation)


ADDED = {
    11: [
        explain('Which one do you mean?',
                'Put ke straight after a thing to say which one you mean. In the first line the friend does the giving. In the second the bread is what gets given.',
                'ami ke dona pano · pano ke ami dona', 'the friend who gives bread · the bread that the friend gives'),
        quiz('Which one points to “the bread that you eat”?', 'pano ke tu tabera', ['tu tabera pano', 'tu ke tabera pano'],
             'Start with the bread, add ke, then say what happens to it. Tu ke tabera pano is “you, who eat bread”.'),
    ],
    30: [
        explain('Free, or forbidden?',
                'No denies what comes right after it. In the first two lines it denies the need, so you are free to stay. In the last line it denies the going, so you are told to stay. '
                'If safety depends on it, ask the speaker to say it a second way.',
                'tu no neda anda · tu no debe anda · tu debe no anda', 'you don’t need to go · you don’t have to go · you must not go'),
        quiz('The river is dangerous. Which line tells a friend “you must not swim”?', 'tu debe no nada', ['tu no debe nada', 'tu no neda nada'],
             'Here no stands in front of nada, so the swimming is ruled out. The other two only say that swimming is not required.'),
    ],
    32: [
        explain('What time is it?',
                'Dina-un is the day called one, Monday. Hours work the same way. A number after horono names the hour. A number before it counts hours. Use the 24-hour clock.',
                'kosa horono esi nau? · nau esi horono-tri · mi beni en horono-des-han · mi kuri durante tri horono',
                'What time is it now? · It is three o’clock now. · I come at 15:00. · I run for three hours.'),
        quiz('How do you say “I come at three o’clock”?', 'mi beni en horono-tri', ['mi beni en tri horono', 'mi beni durante tri horono'],
             'Horono-tri is the hour called three. En tri horono means three hours from now.'),
    ],
    34: [
        explain('A question inside a sentence',
                'A question keeps its shape when it sits inside a longer sentence. Nothing moves. Ka stays too.',
                'kemo tu beni? → mi no sabe kemo tu beni · ka ta beni? → mi no sabe ka ta beni',
                'When do you come? → I don’t know when you come. · Are they coming? → I don’t know whether they are coming.'),
        quiz('How do you say “I don’t know why you are sad”?', 'mi no sabe keno tu esi trisa', ['mi no sabe tu esi trisa keno', 'keno mi no sabe tu esi trisa'],
             'Take the question keno tu esi trisa and put it, unchanged, after mi no sabe.'),
    ],
    45: [
        explain('When the line is bad',
                'Kemo asks when and keno asks why. They are one sound apart. If your friend might mishear, take the long way round.',
                'kemo tu beni? → en kosa tempo tu beni? · keno tu beni? → por kosa tu beni?',
                'When are you coming? → At what time are you coming? · Why are you coming? → What are you coming for?'),
        quiz('The line is bad. Which question asks for the reason and cannot be mistaken for “when”?', 'por kosa tu anda?', ['en kosa tempo tu anda?', 'kon kosa tu anda?'],
             'Por kosa means for what. En kosa tempo asks for the time. Kon kosa asks what you take with you.'),
    ],
    48: [
        explain('Read the dot', 'Say pointo for the decimal point. Then say each digit by itself.',
                'tri pointo un kuatro · nula pointo han', '3.14 · 0.5'),
        quiz('Read 2.5 aloud. Which one is it?', 'du pointo han', ['han pointo du', 'du-des-han'],
             'Two, point, five. Du-des-han has no pointo. It is 25.'),
    ],
    52: [
        explain('As high as you like',
                'A small number in front of a bigger one multiplies it. A small number after a bigger one adds to it. Start with the biggest part and join everything with hyphens. '
                'That is the whole system.',
                'du-mila · mila-du · mila-du-sento · tri-milona', '2,000 · 1,002 · 1,200 · 3,000,000'),
        quiz('Which one is 3,500?', 'tri-mila-han-sento', ['han-mila-tri-sento', 'tri-sento-han-mila'],
             'Three thousands, then five hundreds. Han-mila-tri-sento is 5,300. Tri-sento-han-mila is 305,000.'),
    ],
    54: [
        explain('Leave a little pause',
                'Say your source first, then pause. The pause tells your friend that the source covers the whole sentence. In writing it is a comma. If the line is bad, say mi rongo ke instead.',
                'udito, ta esi en tomo · nuna, ta esi en tomo · mi rongo ke ta esi en tomo',
                'I hear they are at home. · I saw that they are at home. · I hear that they are at home.'),
        quiz('A neighbor told you, and you did not see it yourself. Which line is honest about that?', 'udito, ta esi en tomo', ['nuna, ta esi en tomo', 'padi, ta esi en tomo'],
             'Udito passes on what you heard. Nuna would claim you saw it. Padi would claim you worked it out.'),
    ],
    83: [
        explain('Say the date',
                'Name the day with -imo, then the month. A number after anua names the year. Try your own birthday.',
                'du-des-han-imo dina di mensa-des-du · anua-du-mila-du-des-heksa', '25 December · the year 2026'),
        quiz('Which one is the first of January?', 'un-imo dina di mensa-un', ['dina-un di mensa-un', 'un dina di mensa-un'],
             'Un-imo dina is the first day. Dina-un is Monday. Un dina is one day.'),
    ],
    84: [
        explain('What you take with you',
                'Auma is young and a few words may still change. If one does, your old word is still understood and your progress stays. '
                'What you say, write, sing or film in Auma belongs to you. Teach one line to one person today.',
                'auma esi dona-iva a tuli', 'Auma is given to you all.'),
    ],
}

# Titles for the day pages stay as they were. Only these partner and sense notes needed new wording.
SENSE_SCALE = dict(
    title='Large numbers',
    guide='Mila is a thousand, milona a million, bilona a thousand million and trilona a thousand of those. In some languages “billion” is a million million, '
          'so when money or safety depends on it, say mila milona or write the digits. Pointo is the decimal point.',
    examples=[dict(auma='mila', english='One thousand.'), dict(auma='milona', english='One million.'),
              dict(auma='bilona', english='One thousand million.'), dict(auma='pointo', english='Point or dot.')],
    check=dict(mode='select', prompt='Which word means 1,000,000,000?', answers=['bilona'],
               feedback='Nine zeros. For a listener whose “billion” has twelve, say mila milona as well.'))
