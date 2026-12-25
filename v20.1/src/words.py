"""Every spelling this edition changes. One table feeds the build, the app and the docs."""
import re

# Every reason here is explained with sources in WORDS-ABROAD.md.
CHANGES = [
    dict(old='nasi', new='naska', meaning='be born',
         why='In much of Latin America “nazi” is said exactly like nasi. “I am born” came out as “I Nazi”.'),
    dict(old='suko', new='juisi', meaning='juice',
         why='To a Polish listener suko is a curse shouted at a woman. Auma had already removed suka and suki for the same reason.'),
    dict(old='sura', new='furiosa', meaning='furious',
         why='A sura is a chapter of the Quran. It should not mean rage.'),
    dict(old='pika', new='mikro', meaning='small',
         why='Said aloud in Brazil it is a vulgar word for penis.'),
    dict(old='linga', new='lisana', meaning='tongue',
         why='In Hindi it is a word for penis, and it names the sacred form of Shiva.'),
    # The last three came from the second review. They are sound-alikes, not insults.
    dict(old='odi', new='udito', meaning='I know by hearing',
         why='Only an h kept it apart from hodi, today. French, Italian, Spanish and Portuguese speakers often drop an h, '
             'so “I only heard this” turned into a plain claim about today.'),
    dict(old='veka', new='ansiano', meaning='ancient / elderly',
         why='German, Dutch and Arabic speakers may say v as f. That turns a word for grandparents into feka, a strong swear word.'),
    dict(old='bano', new='toaleta', meaning='bathroom',
         why='Arabic has no p, so bano and pano, bread, can come out the same. Toaleta is recognized in far more places.'),
    # The third review, 25 December 2026. Three of these were protected and moved on the founder's word.
    dict(old='sisa', new='heksa', meaning='six',
         why='In Serbian, Croatian and Bosnian it is a vulgar word for breast. It is one of the first ten words anyone learns.'),
    dict(old='fo', new='kuatro', meaning='four',
         why='Fo-des, forty, was spelled and said like a Portuguese swear word.'),
    dict(old='kona', new='konviva', meaning='know through experience',
         why='In Portugal it is a vulgar word for vagina. Hyundai renamed its Kona car there for that reason.'),
    dict(old='kani', new='tabera', meaning='eat',
         why='Kani nau, eat now, sounds like the strongest insult in Hokkien. Nearly everyone in Singapore and Malaysia knows it.'),
    dict(old='kapo', new='kabesa', meaning='head',
         why='A kapo was a prisoner made to guard others in Nazi camps. The word is still a grave insult to Jewish people.'),
    dict(old='kura', new='kuidao', meaning='care',
         why='In Bulgarian it is a vulgar word for penis.'),
    dict(old='mui', new='supero', meaning='very',
         why='In Romanian it is a vulgar word for oral sex.'),
    dict(old='itili', new='itino', meaning='these',
         why='It held the word itil, which is clitoris in Indonesian and Javanese.'),
    dict(old='hori', new='horono', meaning='hour',
         why='In New Zealand it is a slur for Maori people.'),
    dict(old='nudi', new='makarona', meaning='noodles',
         why='To an English speaker it is nudie. In Italian it is naked.'),
    dict(old='peli', new='kapelo', meaning='hair',
         why='In Javanese it is a word for penis.'),
    dict(old='seki', new='kortea', meaning='cut',
         why='It is close to a very common Korean insult.'),
    # Milder finds from the same review. Each has a clean replacement, so it is cheaper to move it now than to explain it later.
    dict(old='peto', new='torako', meaning='chest', milder=True,
         why='In Italian it is a fart.'),
    dict(old='peda', new='podia', meaning='foot', milder=True,
         why='It sits close to pedo in English and to slurs for gay men in French and Polish.'),
    dict(old='komputa', new='ordenato', meaning='computer', milder=True,
         why='In Spanish and Portuguese it can be heard as “with a whore”.'),
    dict(old='pajina', new='foliano', meaning='page / webpage', milder=True,
         why='With the beat on ji it rhymes with vagina as Italians say it.'),
    dict(old='nusi', new='nosela', meaning='nuts', milder=True,
         why='In Finnish it is close to a vulgar verb for sex.'),
    dict(old='kolo', new='kuelo', meaning='neck', milder=True,
         why='In Greek it is a rude word for backside.'),
    dict(old='koli', new='monteto', meaning='hill', milder=True,
         why='In Greek it is a rude word for backside, in the plural.'),
    dict(old='salo', new='salero', meaning='salt', milder=True,
         why='It sounds like French salaud, bastard.'),
    dict(old='fasa', new='visajo', meaning='face', milder=True,
         why='In Hungarian it is close to a vulgar word for penis.'),
    dict(old='kara', new='presioso', meaning='dear / expensive / precious', milder=True,
         why='In Serbian and Croatian it is a form of a vulgar verb for sex.'),
    dict(old='mota', new='movila', meaning='move', milder=True,
         why='In Hindi it is a taunt, fat. In much of Latin America it is marijuana.'),
    dict(old='buta', new='mantega', meaning='butter', milder=True,
         why='In Japanese it is pig, used as an insult. In Indonesian it is blind.'),
    dict(old='transo', new='hipnoso', meaning='trance', milder=True,
         why='In Brazil it means “I have sex”.'),
    dict(old='sala', new='salono', meaning='living room / hall', milder=True,
         why='In Hindi, Urdu and Bengali it is a common insult.'),
    dict(old='punta', new='pointo', meaning='point / dot / decimal', milder=True,
         why='It is close to a very vulgar word in Tamil.'),
    dict(old='lanza', new='jetao', meaning='throw', milder=True,
         why='It is close to a Telugu word for whore.'),
    dict(old='dura', new='rigida', meaning='hard / tough', milder=True,
         why='In Russian it calls a woman or girl stupid.'),
    dict(old='sita', new='urbano', meaning='city', milder=True,
         why='Sita is a Hindu goddess. In Estonian it is close to a word for excrement.'),
    dict(old='mesia', new='mediao', meaning='media', milder=True,
         why='It sounds like Messiah in several languages.'),
    dict(old='aya', new='autsi', meaning='ouch / pain', milder=True,
         why='An aya is a verse of the Quran. It also ended in ya, yes, so a cry of pain could be heard as yes.'),
]

# Protected words move only on the founder's own word. These are the ones he released.
FOUNDER = {'sisa', 'fo', 'kona'}
WAITING = []

_base = {row['old']: row['new'] for row in CHANGES}
# Names built on a changed word move with it.
_built = ('dina-fo dina-sisa mensa-fo mensa-sisa fo-des sisa-des').split()
NEW = {**_base, **{t: '-'.join(_base.get(p, p) for p in t.split('-')) for t in _built}}
OLD = {new: old for old, new in NEW.items()}
_whole = re.compile(r'(?<![A-Za-z])(%s)(?![A-Za-z])' % '|'.join(_base), re.I)


def _swap(match):
    old = match.group(0)
    new = _base[old.lower()]
    return new.capitalize() if old[0].isupper() else new


def rename(value):
    """Swap changed words in every string and key of a JSON value."""
    if isinstance(value, str):
        return _whole.sub(_swap, value)
    if isinstance(value, list):
        return [rename(x) for x in value]
    if isinstance(value, dict):
        return {NEW.get(k, k): rename(x) for k, x in value.items()}
    return value
