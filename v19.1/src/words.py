"""The last spelling changes before the vocabulary freezes. One table feeds the build, the app and the docs."""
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
]

# Protected words move only on the founder's own word. Add an entry to CHANGES once it is given.
WAITING = [
    dict(old='kona', new='konviva', meaning='know through experience',
         why='In Portugal it is a vulgar word for vagina. Hyundai renamed its Kona car there for that reason. '
             'The word is in the protected core, so only the founder can change it.'),
]

NEW = {row['old']: row['new'] for row in CHANGES}
OLD = {row['new']: row['old'] for row in CHANGES}
_whole = re.compile(r'(?<![A-Za-z-])(%s)(?![A-Za-z-])' % '|'.join(NEW), re.I)


def _swap(match):
    old = match.group(0)
    new = NEW[old.lower()]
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
