import json
from pathlib import Path
import random
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
import build
import coach
from new_word import check, load
from numbers_auma import LIMIT, date, read, say, say_decimal
from words import CHANGES, FOUNDER, NEW, rename

C = coach.base.C
OLD = json.loads((ROOT.parent/'v19.0'/'auma-canon-v19.json').read_bytes())


class Numbers(unittest.TestCase):
    def test_every_number_has_one_name_and_reads_back(self):
        names = {say(n) for n in range(20000)}
        self.assertEqual(len(names), 20000)
        pick = random.Random(19)
        for n in [10**k for k in range(15)]+[LIMIT-1]+[pick.randrange(10**pick.randrange(1, 16)) for _ in range(20000)]:
            self.assertEqual(read(say(n)), n)

    def test_known_values(self):
        for n, text in [(0, 'nula'), (12, 'des-du'), (100, 'sento'), (1200, 'mila-du-sento'), (3500, 'tri-mila-han-sento'),
                        (200000, 'du-sento-mila'), (2026, 'du-mila-du-des-heksa'), (10**9, 'bilona')]:
            self.assertEqual(say(n), text)
        self.assertEqual(say_decimal('3.14'), 'tri pointo un kuatro')
        self.assertEqual(date(25, 12), 'du-des-han-imo dina di mensa-des-du')

    def test_nothing_else_is_a_number(self):
        for bad in ('un-des', 'des-sento', 'mila-mila', 'des-des', 'nula-un', 'du-tri', 'foo', '', 'sento-nula', 'mila-milona'):
            with self.assertRaises(ValueError):
                read(bad)
        with self.assertRaises(ValueError):
            date(31, 2)


class Words(unittest.TestCase):
    def test_only_the_listed_spellings_moved(self):
        moved = {a['token']: b['token'] for a, b in zip(OLD['vocab'], C['vocab']) if a['token'] != b['token']}
        self.assertEqual(moved, NEW)
        self.assertEqual([x['id'] for x in C['vocab']][:2]+[C['vocab'][-1]['id']], ['A0001', 'A0002', 'A1086'])

    def test_only_the_protected_words_the_founder_released_moved(self):
        guarded = {x['token'] for x in OLD['vocab'] if x['protectedCore'] or x['sacredCore']}
        self.assertEqual(guarded & set(NEW), FOUNDER)
        self.assertEqual(FOUNDER, {'sisa', 'fo', 'kona'})

    def test_new_spellings_pass_the_gate_they_introduce(self):
        taken, retired = load()
        for row in CHANGES:
            self.assertEqual(check(row['new'], taken-{row['new']}, retired), [], row['new'])

    def test_gate_refuses_what_caused_trouble(self):
        taken, retired = load()
        for bad in ('pika', 'kona', 'sisa', 'nasi', 'strento', 'Çava', 'bona'):
            self.assertTrue(check(bad, taken, retired), bad)
        self.assertIn('Only a glide', ' '.join(check('kwarta', taken, retired)))
        self.assertEqual(check('lanterna', taken, retired), [])

    def test_rename_leaves_other_words_alone(self):
        self.assertEqual(rename('Pika, nasita, vesura. pika-iva'), 'Mikro, nasita, vesura. mikro-iva')
        self.assertEqual(rename('fo-des-sisa forta dina-fo kanita'), 'kuatro-des-heksa forta dina-kuatro kanita')

    def test_beat(self):
        said = {x['token']: x['say'] for x in C['vocab']}
        self.assertEqual([said[t] for t in ('auma', 'salama', 'nau', 'dina-un', 'konosia', 'mi')],
                         ['ah-OO-mah', 'sah-LAH-mah', 'NAH-oo', 'DEE-nah oon', 'koh-noh-SEE-ah', 'mee'])


class Course(unittest.TestCase):
    def test_old_steps_keep_their_address(self):
        for day, steps in OLD['lessons'].items():
            now = C['lessons'][day]
            for a, b in zip(steps, now):
                self.assertEqual((a['type'], rename(a.get('word'))), (b['type'], b.get('word')))
                self.assertEqual(a.get('correctIndex'), b.get('correctIndex'))
        for token, place in OLD['practice_v19']['firstCard'].items():
            self.assertEqual(C['practice_v19']['firstCard'][NEW.get(token, token)], place)

    def test_every_new_step_is_in_a_set(self):
        for day, steps in C['lessons'].items():
            packet = coach.lesson(int(day), strong=True)
            self.assertEqual([x['step'] for s in packet['sets'] for x in s], steps)

    def test_the_wrong_answers_really_are_wrong(self):
        # Day 30 is about safety. The forbidding line must be the only one with no after debe.
        quiz = next(s for s in C['lessons']['30'] if 'must not swim' in s.get('question', ''))
        self.assertEqual([bool(re.search('debe no', o)) for o in quiz['options']].index(True), quiz['correctIndex'])


class Tutor(unittest.TestCase):
    def test_settled_and_changed(self):
        self.assertEqual(coach.lookup('auma', 'tu no debe anda')['status'], 'model')
        self.assertEqual(coach.lookup('auma', 'tu debe no anda')['cases'][0]['english'], 'You must not go.')
        self.assertEqual(coach.lookup('auma', 'pika')['entry']['token'], 'mikro')
        self.assertEqual(coach.lookup('english', 'we')['status'], 'clarify')
        self.assertIn('Never make one up', coach.lookup('auma', 'gibberish')['action'])


class Garden(unittest.TestCase):
    def test_examples_pass_and_retired_words_do_not(self):
        import garden
        drafts = [garden.read(p) for p in sorted((ROOT/'garden'/'examples').glob('*.json'))]
        self.assertEqual(len(garden.check(drafts)), 3)
        head = next(d for d in drafts if d['kind'] == 'phrase')
        self.assertEqual(head['proposedToken'], 'dolo en kabesa')
        with self.assertRaises(ValueError):
            garden.check([dict(head, proposedToken='dolo en kapo')])


class NoOldWords(unittest.TestCase):
    def test_pages_use_current_spellings(self):
        history = ('WORDS-ABROAD.md', 'RELEASE-NOTES.md', 'WHAT-COULD-BREAK.md', 'MIGRATION.md', 'README.md', 'FOUNDATION.md')
        old = re.compile(r'(?<![A-Za-z])(%s)(?![A-Za-z])' % '|'.join(r['old'] for r in CHANGES), re.I)
        for page in [*ROOT.rglob('*.md'), *(ROOT/'garden').rglob('*.json')]:
            if page.name not in history:
                self.assertIsNone(old.search(page.read_text(encoding='utf-8')), page.name)


class Pages(unittest.TestCase):
    def test_links_resolve(self):
        for page in ROOT.rglob('*.md'):
            for link in re.findall(r'\]\((?!https?:|#)([^)#]+)', page.read_text()):
                self.assertTrue((page.parent/link).exists(), f'{page.name}: {link}')


if __name__ == '__main__':
    unittest.main()
