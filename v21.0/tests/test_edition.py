import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT/'src'))
import build  # noqa: E402
import clear  # noqa: E402
import machine as M  # noqa: E402
import page  # noqa: E402
import twenty  # noqa: E402
import week  # noqa: E402
import word  # noqa: E402

ED = json.loads((ROOT/'auma-canon-v21.0.json').read_bytes())
V20 = json.loads((REPO/'v20.0/auma-canon-v20.0.json').read_bytes())
BY = {x['word']: x for x in ED['words']}
OLDER = {x['word'] for x in ED['words'] if x['kind'] == 'older'}
DAYS = ['DAY-ONE.md', 'DAY-TWO.md', 'DAY-THREE.md', 'DAY-FOUR.md', 'DAY-FIVE.md', 'DAY-SIX.md', 'DAY-SEVEN.md']
LEARN = [REPO/'README.md', REPO/'AUMA.md', *(ROOT/f for f in (*DAYS, 'WEEK-ONE.md', 'FOUNDATION.md', 'QUESTIONS.md', 'READERS.md', 'LOOKING-FOR-SPEAKERS.md', 'GROW.md', 'BACK.md', 'FEELINGS.md'))]
FRONT = [REPO/'README.md', REPO/'AUMA.md', REPO/'CONTRIBUTING.md', REPO/'VISION.md', REPO/'docs/README.md', REPO/'app/README.md', *sorted(p for p in ROOT.rglob('*.md') if 'src' not in p.parts), *sorted((REPO/'v21-draft').rglob('*.md'))]


def rows(text):
    """The lines of a page's tables that teach a phrase: what to say, how it sounds."""
    return [(a, s) for a, s in re.findall(r'^\| \*\*([^*|]+)\*\* \| ([^|]+) \|', text, re.M) if a[0] != '-' and re.fullmatch(r"[A-Za-z-]+(?: [A-Za-z-]+)*", s) and re.search('[aeou]h|ee|oo', s)]


class Data(unittest.TestCase):
    def test_everything_written_comes_from_the_data(self):
        for name, text in build.pages().items():
            self.assertEqual((ROOT/name).read_text(), text, name)

    def test_every_word_of_version_20_is_accounted_for(self):
        gone = {x['word']: x for x in ED['retired']}
        for x in V20['vocab']:
            with self.subTest(x['token']):
                self.assertTrue((x['token'] in BY) != (x['token'] in gone))
                self.assertEqual((BY.get(x['token']) or gone[x['token']])['id'], x['id'])
        listed = json.loads((ROOT/'changes.json').read_bytes())
        self.assertEqual({x['old'] for x in listed['spelling']+listed['merged']}, set(gone))
        self.assertEqual({x['old'] for x in listed['older']}, OLDER)

    def test_every_change_of_meaning_is_listed(self):
        listed = {x['word'] for x in json.loads((ROOT/'changes.json').read_bytes())['meaning']}
        self.assertEqual(listed, {'kori', 'suba', 'amala', 'amara', 'amana', 'sanatano', 'tano', 'timi', 'sorta', 'susa', 'sana'})
        for w in listed:
            self.assertIn(build.INSTEAD[w].split(',')[0].split(' ')[0], {**BY, 'say': 0, 'nomoda': 0, 'masana': 0})

    def test_a_dropped_spelling_does_not_come_back(self):
        gone = {x['word']: x['now'] for x in ED['retired']} | ED['retiredEarlier']
        self.assertGreater(len(gone), 55)
        self.assertFalse(set(gone) & set(BY))
        for old, new in gone.items():
            self.assertNotEqual(BY[new]['kind'], 'older', old)
            self.assertEqual(word.look(old), [f'{old} was dropped. Now say {new}.'])

    def test_no_word_carries_an_age(self):
        self.assertNotIn('adult', (ROOT/'auma-canon-v21.0.json').read_text())
        self.assertEqual({x['word'] for x in ED['words'] if x.get('swearWord')}, {'tazga', 'damu', 'skata', 'skota'})
        for p in (*LEARN, REPO/'CONTRIBUTING.md', *(ROOT/f for f in ('README.md', 'RELEASE-NOTES.md', 'MIGRATION.md', 'OPEN.md'))):
            self.assertFalse(re.search(r'\badults?\b|year-old|for kids', p.read_text()), p)

    def test_every_word_is_on_the_one_page_with_its_meaning(self):
        text = (REPO/'AUMA.md').read_text()
        words, older = text.split('\n## The words\n')[1].split('\n## Older words\n')
        older, gone = older.split('\n## Dropped spellings\n')
        row = r'^\| \*\*([^*|]+)\*\* \| ([^|]+) \| (.*) \|$'
        found = re.findall(row, words, re.M)+re.findall(row, older, re.M)+re.findall(row, text.split('\n### Three more endings\n')[1].split('\n### ')[0], re.M)
        self.assertEqual(sorted(w for w, _, _ in found), sorted(BY))
        for w, sound, meaning in found:
            with self.subTest(w):
                self.assertEqual(sound, BY[w]['say'])
                plain = meaning.removeprefix('**Swear word.** ')
                self.assertTrue(plain == BY[w]['meaning'] or plain.startswith(BY[w]['meaning'].rstrip('.')+'. '), meaning)
        self.assertEqual({w for w, _, _ in re.findall(row, older, re.M)}, OLDER)
        self.assertEqual(dict(re.findall(r'^\| ([^*|]+) \| \*\*(.+)\*\* \|$', gone, re.M)), {x['word']: x['now'] for x in ED['retired']} | ED['retiredEarlier'])

    def test_there_is_no_second_word_page(self):
        self.assertFalse((ROOT/'DICTIONARY.md').exists() or (REPO/'docs/DICTIONARY.md').exists())
        self.assertNotRegex((REPO/'README.md').read_text()+(REPO/'AUMA.md').read_text(), '(?i)dictionary')
        self.assertIn('](AUMA.md)', (REPO/'README.md').read_text().split('\n## ')[1])

    def test_a_word_can_be_looked_up_built_or_checked(self):
        self.assertIn('hello', word.look('salama')[0])
        self.assertIn('you can build it', word.look('librotano')[0])
        self.assertIn('Now say ikari', word.look('ira')[0])
        self.assertIn('is free', word.look('suteki')[0])
        self.assertIn('older', word.look('fortao')[1])
        self.assertIn('can’t be', word.look('xoca')[0])
        self.assertEqual(len(word.look('librari')), 5)
        for w in ('koka-iva', 'tri-sento-heksa-des-han', 'un-imo'):
            self.assertNotIn('can’t', word.look(w)[0])
        self.assertIn('Type a word', word.look('')[0])


class Pages(unittest.TestCase):
    def test_a_day_uses_only_words_from_that_day_or_before(self):
        have, pieces = set(), set()
        for page, (_, new, more, _) in zip(DAYS, week.DAYS):
            have |= set(new.split())
            pieces |= set(more.split())
            text = (ROOT/page).read_text()
            bases = {w: 1 for w in have}
            said = re.findall('`([^`]+)`', text)+[a for a, _ in rows(text)]+re.findall(r'^\| [AB] \| \*\*([^*]+)\*\*', text, re.M)
            if page == 'DAY-THREE.md':
                said += re.search(r'Look</summary>\n\n(.*)\n', text)[1].split(' · ')
            self.assertGreater(len(said), 8, page)
            for s in said:
                for w in re.findall(r'(?<![\w-])[a-z]+(?:-[a-z]+)*(?![\w-])', s):
                    if w in have or all(p in have for p in w.split('-')) or s.strip('-') in pieces:
                        continue
                    made = [p for p in M.parse(w, bases) if {x for x in (p[0], *p[2:]) if x} <= pieces]
                    with self.subTest(page=page, word=w, line=s):
                        self.assertTrue(made)

    def test_the_sound_beside_a_line_is_right(self):
        seen = 0
        for p in LEARN[:1]+LEARN[2:]:  # AUMA.md has its own test, for every word.
            for auma, sound in rows(p.read_text()):
                with self.subTest(page=p.name, line=auma):
                    self.assertEqual(sound, ' '.join(build.say(w) for w in re.findall('[a-z]+(?:-[a-z]+)*', auma.lower())))
                    seen += 1
        self.assertGreater(seen, 60)

    def test_learning_pages_use_words_that_are_there_and_not_older_ones(self):
        for p in LEARN:
            text = p.read_text()
            said = [s for s in re.findall('`([^`\n]+)`', text) if not re.search(r'python3|\.py|[A-Z]\w*[^\w\s]*\d|yourword', s)]
            if p.name == 'READERS.md':
                said += [a for a, _ in re.findall(r'^\| ([^|]+) \| ([^|]+) \|$', text, re.M) if a not in ('Auma', '---')]
            for s in said:
                s = re.sub(r'\b[A-Z][a-z]+', '', s).replace('uno-uno', '')
                if s.strip().strip('-') in {*M.STRENGTH, *M.BUILDER, *M.FRONT, 'iva', 'imo', 'li'} or p.name == 'LOOKING-FOR-SPEAKERS.md' and s == 'por':
                    continue
                with self.subTest(page=p.name, line=s):
                    self.assertEqual([w for w in twenty.unknown(s) if w not in ALLOWED], [])
                    self.assertFalse(OLDER & set(re.findall('[a-z]+', s)) - ALLOWED)

    def test_the_rules_and_answers_can_be_read(self):
        for name in ('FOUNDATION.md', 'QUESTIONS.md', *DAYS):
            for s in re.findall('`([^`\n]+)`', (ROOT/name).read_text()):
                if ' ' in s and '-,' not in s and s not in ('udito de', 'no ka?'):
                    with self.subTest(page=name, line=s):
                        self.assertEqual([r['unclear'] for r in clear.read(s) if 'unclear' in r], [])

    def test_day_seven_brings_nothing_new(self):
        self.assertEqual(week.DAYS[6][1:3], ('', ''))
        have = {w for d in week.DAYS for w in d[1].split()}
        self.assertLessEqual({'nuna', 'udito', 'padi', 'intu'}, have)
        self.assertIn(f'You have {len(have)} words', (ROOT/'DAY-SEVEN.md').read_text())

    def test_links_lead_somewhere(self):
        for p in FRONT:
            for to in re.findall(r'\]\(([^)#\s]+)(?:#[^)]*)?\)', p.read_text()):
                if '://' not in to:
                    self.assertTrue((p.parent/to).exists(), f'{p.relative_to(REPO)} -> {to}')
        forms = {f.name for f in (REPO/'.github/ISSUE_TEMPLATE').iterdir()}
        for p in FRONT:
            for name in re.findall(r'template=([\w.-]+)', p.read_text()):
                self.assertIn(name, forms, p)

    def test_links_inside_the_one_page_lead_somewhere(self):
        text = (REPO/'AUMA.md').read_text()
        there = [page.anchor(h) for h in re.findall(r'^#+ (.*)$', text, re.M)]
        self.assertEqual(len(there), len(set(there)))
        self.assertLessEqual(set(re.findall(r'\]\((#[^)]+)\)', text)), set(there))
        for p in FRONT:
            for to in re.findall(r'\]\((?:\.\./)*AUMA\.md(#[^)]+)\)', p.read_text()):
                self.assertIn(to, there, p)

    def test_the_front_page_and_the_edition_say_nobody_tried_it(self):
        for p in (REPO/'README.md', ROOT/'README.md', ROOT/'RELEASE-NOTES.md', ROOT/'FOUNDATION.md', ROOT/'WEEK-ONE.md'):
            self.assertRegex(p.read_text(), r'[Nn]obody has tried (it|them) yet', p)
        self.assertIn('Not to be taught yet', (ROOT/'README.md').read_text())

    def test_no_claim_we_can_not_back(self):
        for p in FRONT:
            self.assertNotRegex(p.read_text().lower(), r'stops? (people )?lying|perfectly neutral|fluent in \d|prevents? lying|speakers love|users love', p)

    def test_the_forms_ask_for_nothing_private(self):
        for name in ('word-i-made.yml', 'went-wrong.yml'):
            text = (REPO/'.github/ISSUE_TEMPLATE'/name).read_text()
            self.assertIn('Everything here is public', text)
            self.assertNotRegex(text, r'(?i)label: .*\b(name|age|mail|phone|city|country|school)\b')

    def test_every_old_draft_page_points_here(self):
        for p in (REPO/'v21-draft').rglob('*.md'):
            self.assertRegex(p.read_text(), r'\]\((\.\./)+v21\.0/', p)
        for name in ('README', 'ONE-PROMPT-FOR-EVERYONE', 'GROW', 'DAY-ONE', 'WEEK-ONE', 'LOCK', 'REVIEWS', 'MACHINE'):
            self.assertTrue((REPO/f'v21-draft/{name}.md').exists(), name)


ALLOWED = {'todi'}  # BACK.md says why January's word did not come back.

if __name__ == '__main__':
    unittest.main()
