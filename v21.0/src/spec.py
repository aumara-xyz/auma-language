"""Version 21 as data. Writes ../spec.json, the feelings table in ../FEELINGS.md and ../SOUND.md's table."""
from pathlib import Path
import json
import machine as M

OUT = Path(__file__).resolve().parents[1]
F = '''ama|love, care|love ya, I like|I love you deeply|I am devoted to you
hapi|happy|pleased|overjoyed|content for good
trisa|sad|a bit down|grieving|a sadness that stays
sereni|at peace|settling down|deep peace|unshakeable peace
ikari|angry|annoyed|furious|holding a grudge
timio|fear|nervous|terrified|always on edge
lasa|tired|a bit tired|exhausted|burnt out
grata|grateful|thankful|moved|grateful for life
sori|sorry|my bad|deeply sorry|I will always regret it
kalma|calm|calming down|completely calm|never shaken
konfu|confused|puzzled|totally lost|never quite getting it
enti|excited|keen|thrilled|always full of energy
spera|hope|a small hope|a burning hope|never giving up hope
sola|alone, lonely|a bit lonely|painfully lonely|a loneliness that stays
kontenta|satisfied|fine with it|fully satisfied|satisfied with life
frustra|frustrated|a bit stuck|at the end of my rope|worn down by it
honta|shame|embarrassed|deeply ashamed|living with shame
kulpa|guilt|a bit guilty|heavy guilt|guilt that stays
huga|cosy together|snug|the warmest evening|a home that is always warm
kori|kind|friendly|kind when it costs you|kind to everyone, always
brani|brave|daring to try|fearless|brave every day
konfida|trust|giving it a chance|trusting you with everything|trust that has held
kompato|compassion|feeling for you|aching for you|kind by nature
respeta|respect|polite respect|deep respect|lasting respect
kuidao|care|looking out for|caring deeply|always there for
tensa|stressed|a bit tense|stressed out|always under stress
libre|free|loosened up|truly free|free for good
fiero|proud|a bit proud|very proud|quietly proud for good
bosani|bored|a bit bored|bored stiff|a boredom that stays
foka|focused|half focused|locked in|focused by habit
inspira|inspired|a spark|on fire|always inspired'''
FEEL = {a[0]: dict(plain=a[1], la=a[2], ra=a[3], na=a[4]) for a in (x.split('|') for x in F.splitlines())}
KNOW = {
    'nuna': dict(plain='I was there', la='I caught a little of it', ra='I caught all of it', na='I was there again and again'),
    'udito': dict(plain='someone told me', la='it is going around', ra='someone who was there told me', na='I keep hearing it'),
    'padi': dict(plain='I worked it out', la='it is a rough guess', ra='I checked each step and can show you', na='I get the same answer every time'),
    'intu': dict(plain='I feel it', la='a faint feeling', ra='a strong feeling', na='a feeling that will not go away'),
}
FABULO = dict(plain='it never happened: a story, a joke, a staged clip, an invented picture', na='a make-believe that goes on')
SOFT = '''plisa pilisa stretched|komprende pahami Indonesian|tri tolu Tongan and Samoan|kuatro kuato one letter out|heksa hekesa stretched|des deso stretched|persona insani Indonesian and Arabic|trisa tirisa stretched|kalma tenanga Indonesian|forta foruta stretched|granda garanda stretched|mikro kesili Indonesian|kulpa kulupa stretched|akwa awai from Hawaiian wai|gratao makasi Indonesian|tirsta tisita softened|pasporto pasepo softened|taksi takisi stretched|parla bisara Indonesian|respeta hesima from Swahili heshima|promeso janji Indonesian|espaso ruanga Indonesian|merkato bazara Persian, and many languages|parko tamani Indonesian|urbano kotana Indonesian|templo tempelo stretched|adreso alamati Indonesian|pos poso stretched|yesta yeseta stretched|sempre selalu Indonesian|treno kereta Indonesian|skrivi tulisi Indonesian|emerjensa darura from Swahili dharura|derma kulita from Indonesian kulit|bisiklo sepeda Indonesian|porke kerana Malay|objeto barangi Indonesian|klefa kunsi Indonesian|blanketo selimu Indonesian|stela setela stretched|arbo pohona Indonesian|gravida hamila Indonesian and Arabic|korpo badana Indonesian and Arabic|lakto maziwa Swahili|fruta matunda Swahili, fruits|karni niama from Swahili nyama|febro demama Indonesian|bruluro unguza Swahili to burn, not a wound|tablo meja Indonesian|alkolo alakola stretched|blu biru Indonesian|verda hijao Indonesian|blanka keoke cut short from Hawaiian keʻokeʻo|purpura ungu Indonesian|doktoro masanari ma + sana + ari|hospitalo sanatano sana + tano|vulnera lukai Indonesian|nursa muguzi from Swahili muuguzi|enferma nosana no + sana|farmasia medikatano medika + tano'''
TODAY = 'ordenato tarakili cut short from Swahili tarakilishi|autsi aduhi Indonesian|naska lahiri from Indonesian lahir|kortea potongo Indonesian|presioso mahali Indonesian|hipnoso somoni from Latin somnus, sleep'
soft = lambda text: {a: dict(softer=b, how=c) for a, b, c in (x.split(' ', 2) for x in text.split('|'))}

SPEC = dict(
    version='21.0', status='Open edition. The pattern holds, the words are free to change with use. Nobody has tried it yet.',
    strength=M.STRENGTH, builders=M.BUILDER, fronts=M.FRONT,
    order=['front', 'word', 'strength', 'builder'],
    noGoesOn='words that describe, never actions, and never a feeling that is also an action: ama, konfida, respeta, spera',
    oriGoesOn='only where there is a natural state to go back to',
    buildLaw='Learn the piece once, use it on every word where it makes sense. A built word is good Auma even if no list has it.',
    feelings=FEEL, knowing=KNOW,
    knowingPlace='First in the sentence, then a pause. It is optional. To ask: nuna? and de sapa? A whole answer is: mi no voli pali.',
    knowingWeek=1,
    fabulo=FABULO,
    teller=dict(rule='de after udito or fabulo names who it came from: udito de Nami. One more name may follow: udito de Ravi, de Nami. One name each time, never two or a crowd.', always='uditora always names someone, or says de persona to protect them. Without that it counts as uditola.'),
    passingOn=dict(nuna='Your nuna stays with you. Whoever repeats it says udito, never nuna.', sticks='-la and fabulo stay on when a claim is passed on.', thought='What somebody worked out or felt goes to the bottom step when you repeat it: uditola de and their name. To say more, look at their steps yourself.', stairs=['nuna', 'uditora', 'udito', 'uditola'], direction='A claim that is passed on steps down or stays. It never steps up.', often='uditona says how often, not how sure. It stands on the bottom step with uditola.'),
    unmarked='A sentence without a start says nothing about how you know. On your own words a start is free. When you pass on what somebody told you, say so.',
    passingOnThinking='If what you worked out rests on something you were told, say that first, as a sentence of its own.',
    we=dict(we='we, and you are with us', mili='we, without you'),
    auma=dict(au='spirit, breath', ma='together', auma='souls together'),
    sound=dict(rule='At most one consonant, then a vowel. A syllable may close with n, m or ng.', mayBreak=['tazga']),
    counting=dict(words=['nula', 'un', 'du', 'tri', 'kuatro', 'han', 'heksa', 'seti', 'soka', 'suna', 'des', 'sento'], rule='Small before big multiplies. Small after big adds.', upTo=999, week=1),
    softCore=soft(SOFT), softToday=soft(TODAY),
)

if __name__ == '__main__':
    M.save(OUT/'spec.json', json.dumps(SPEC, ensure_ascii=False, indent=1)+'\n')
    rows = [f"| **{w}** {x['plain']} | {M.build(w, strength='la')} · {x['la']} | {M.build(w, strength='ra')} · {x['ra']} | {M.build(w, strength='na')} · {x['na']} |" for w, x in FEEL.items()]
    know = [f"| **{w}** {x['plain']} | {w}la · {x['la']} | {w}ra · {x['ra']} | {w}na · {x['na']} |" for w, x in KNOW.items()]
    head = ['| Word | -la light | -ra deep | -na lasting |', '| --- | --- | --- | --- |']
    M.save(OUT/'FEELINGS.md', '\n'.join([
        '# One feeling, four strengths', '', '**-la light, -ra deep, -na lasting.** Put it on the end. Nothing else changes.', '', *head, *rows, '',
        '## The same three on how you know', '', 'New in version 21. Here -la means little behind it, -ra a lot behind it, -na again and again. They show how much stands behind a claim, never that it is true.', '', *head, *know, '', '**fabulo**, the fifth start: '+FABULO['plain']+'. Its only ending is -na: fabulona, '+FABULO['na']+'.', ''])+'\n')
    table = lambda d: ['| Now | Softer | From |', '| --- | --- | --- |', *[f"| {a} | **{x['softer']}** | {x['how']} |" for a, x in d.items()]]
    text = (OUT/'SOUND.md').read_text() if (OUT/'SOUND.md').exists() else ''
    if '<!-- tables -->' in text:
        text = text.split('<!-- tables -->')[0]+'<!-- tables -->\n'+'\n'.join(['## The 60 hard words in a learner’s first 200', '', *table(SPEC['softCore']), '', '## Today’s other new words', '', *table(SPEC['softToday']), ''])
        M.save(OUT/'SOUND.md', text)
