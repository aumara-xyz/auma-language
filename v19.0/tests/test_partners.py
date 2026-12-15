"""Checks for the end-of-day partner exercises, independent of the chat transport."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import build
from partners import partners


class PartnerPractice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = partners()
        cls.course = build.read('auma-canon-v19.json')
        cls.vocab = {entry['token']: entry for entry in cls.course['vocab']}

    def test_one_distinct_task_per_day(self):
        self.assertEqual([p['day'] for p in self.rows], list(range(1, 85)))
        fields = {'title', 'task', 'model', 'english', 'swap', 'listenFor'}
        for p in self.rows:
            self.assertEqual(set(p), fields | {'day'})
            for key in fields:
                self.assertTrue(p[key].strip())
        for key in fields:
            self.assertEqual(len({p[key] for p in self.rows}), 84, key)
        self.assertEqual([p['day'] for p in self.rows if p['title'].startswith('Checkpoint · ')],
                         list(range(7, 85, 7)))

    def test_speakers_only_need_available_words(self):
        cards = set()
        for p in self.rows:
            with self.subTest(day=p['day']):
                steps = self.course['lessons'][str(p['day'])]
                cards.update(s['word'] for s in steps if s['type'] == 'word')
                used = build.eligible(p['model'], self.vocab, p['day'])
                self.assertTrue(used)
                self.assertLessEqual({t for t in used if self.vocab[t]['teachingMode'] == 'card'}, cards)
                self.assertFalse({t for t in used if self.vocab[t]['teachingMode'] == 'recognition'})
                self.assertFalse(used & {'damu', 'feka', 'skata', 'pesta', 'skota', 'pasvordo'})

    def test_spoken_repairs_and_role_changes(self):
        self.assertIn('mi no voli pano', self.rows[4]['model'])
        self.assertIn('mi no komprende', self.rows[10]['model'])
        self.assertIn('mili', self.rows[20]['model'].split())
        self.assertIn('nuna,', self.rows[55]['model'])
        self.assertIn('odi,', self.rows[55]['model'])
        self.assertIn('kesi!', self.rows[63]['model'])
        self.assertIn('mi no teni permisa', self.rows[75]['model'])
        self.assertIn('ka preka esi nula?', self.rows[77]['model'])
        self.assertIn('ka we pude', self.rows[83]['model'])

    def test_reuse_keeps_private_choices_separate(self):
        first = partners()
        second = partners()
        first[0]['model'] = 'imagined reply'
        self.assertNotEqual(first[0], second[0])
        self.assertEqual(second, partners())


if __name__ == '__main__':
    unittest.main()
