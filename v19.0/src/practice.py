"""Early support and retrieval practice. No new lexemes or acceptance by exact string."""
import re

# Freely available from the first meeting. Never inferred to have been learned.
HELP = [
    ('Greet someone', 'salama!', 'Hello!', 'Leave a moment for the greeting to come back.'),
    ('Give a real answer', 'mi no esi bona.', 'I am not doing well.', 'Answer in a full sentence, especially if a question already contained a negative.'),
    ('Decline an offer', 'mi no voli iti.', 'I do not want this.', 'Point to the specific thing if there might be a misunderstanding.'),
    ('Stop an interaction', 'kesi!', 'Stop!', 'Stop first. Do not require an explanation.'),
    ('Ask for a pause', 'plisa, tu atenda.', 'Please wait.', 'Allow silence. A pause is not a yes.'),
    ('Get help', 'mi neda aida.', 'I need help.', 'Switch to a shared language or gesture if that is clearer.'),
    ('Admit a gap', 'mi no komprende.', 'I do not understand.', 'Do not reward a guessed yes.'),
    ('Get another hearing', 'plisa, tu ripeta.', 'Please repeat.', 'Repeat the same phrase before changing the words.'),
    ('Get it in writing', 'plisa, tu skrivi iti.', 'Please write this.', 'Useful when two words sound like one.'),
    ('Ask what a word means', 'kosa esi signifa di iti vorto?', 'What does this word mean?', 'Point to the word. Ask for an example as well.'),
    ('Check your interpretation', 'ka tu voli akwa?', 'Do you want water?', 'Ask about one thing. Let the other speaker correct the guess.'),
    ('Leave a question open', 'mi no sabe.', 'I do not know.', 'Use this when you understood the question but lack an answer.'),
    ('Disagree', 'mi no akorda kon tu.', 'I do not agree with you.', 'Understanding and agreeing are different answers.'),
    ('End the exchange', 'gratao. adio!', 'Thank you. Goodbye!', 'No explanation is required to end a conversation.'),
]

def support(v):
    out = []
    for goal, au, en, note in HELP:
        words = list(dict.fromkeys(re.findall('[a-z]+',au)))
        out.append(dict(goal=goal,auma=au,english=en,note=note,
                        gloss=[dict(token=t,meaning=v[t]['translation'],sound=v[t]['pronunciation'],
                                    day=v[t]['introducedDay'],candidate=v[t]['canonStatus']=='candidate') for t in words],
                        independentAfterDay=max(v[t]['introducedDay'] for t in words)))
    return out

def quick_sheet(rows):
    out = ['# Auma • A first conversation', '',
           'V19 candidate · AUMA Language · CC BY-SA 4.0', '',
           'Choose one line. Cover its English. Say it to a partner. Give them time to reply in any language or by pointing. Swap roles.', '',
           'You can borrow a whole phrase before learning its parts. Day numbers show where to find the parts later. The sounds are reading aids. A small ° marks a v18 candidate word.', '',
           'Try `mi no komprende` when the question itself is unclear. Try `mi no sabe` when you understood but do not know the answer. Your partner should respond differently.', '']
    for item in rows:
        out.extend(['## '+item['goal'],'','**'+item['auma']+'**  '+item['english'],'',
                    ' · '.join(g['sound'] for g in item['gloss']),'',
                    ' · '.join('`'+g['token']+'`'+('°' if g['candidate'] else '')+' '+g['meaning']+' (D'+str(g['day'])+')' for g in item['gloss']),'',
                    item['note'],''])
    out += ['---','','Adapted from [AUMA Language](https://github.com/aumara-xyz/auma-language), v18 candidate, with new practice for v19. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).','']
    return '\n'.join(out)

def practice(c, scenes, grammar, senses):
    v = {x['token']:x for x in c['vocab']}
    # Refer to lexical entries instead of copying glosses into distractor lists.
    first = {}
    reviews = {str(d):[] for d in range(1,106)}
    for d, steps in c['lessons'].items():
        for i,s in enumerate(steps):
            if s['type']!='word' or s['word'] in first:
                continue
            t=s['word']
            first[t]=[int(d),i]
            for delta,action in ((1,'recognize'),(7,'recall'),(21,'transfer')):
                reviews[str(int(d)+delta)].append([t,action])
    return {
        'status':'v19 candidate · optional practice',
        'instructions':{
            'start':'Keep the conversation sheet available. Only the main sequence assumes prior cards.',
            'recognize':'Read the word without the gloss. Give one registered sense, then check the entry.',
            'recall':'Use the gloss and its card context to retrieve the form. If another word fits, contrast them without penalizing a valid reading.',
            'transfer':'Cover the example. Use the word for a different person, time or object. For a fixed expression, name a new situation where it fits. Compare with a partner.',
            'assessment':'Self-check as “used independently”, “needed a cue” or “meaning unresolved”. Repeat the last two in a later session. Never award mastery for opening a card.',
            'pacing':'Offsets of 1, 7 and 21 days are a starting schedule. Work in small batches, carry unfinished reviews forward and use days 85–105 for the tail. Participation is optional.',
            'content':'Day 82 contains strong language. Keep that day and its later reviews optional. Never assign an insult to another learner.',
        },
        'support':support(v),'firstCard':first,'reviews':reviews,
        'dialogues':scenes,'grammarCases':grammar,'senses':senses
    }
