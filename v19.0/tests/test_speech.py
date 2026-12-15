import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
import speech


class SpeechTests(unittest.TestCase):
    def test_sidecar_covers_every_entry_once(self):
        d = json.loads((ROOT / 'speech.json').read_text(encoding='utf-8'))
        self.assertEqual(d, speech.build())
        self.assertEqual(len(d['entries']), 1086)
        for token, entry in d['entries'].items():
            self.assertEqual(speech.decode(entry['aid']), token.replace('-', ''))
            self.assertEqual(speech.VOCAB[token]['ttsKey'], token)
        self.assertEqual(len(d['adjacentVowels']), 101)

    def test_repairs_are_exhaustive_and_bounded(self):
        repairs = speech.build()['repairs']
        self.assertEqual({r['token'] for r in repairs},
                         {'hambre', 'honesta', 'herba', 'tempsigno',
                          'flugi', 'gida', 'legi', 'logio', 'vigilo'})
        self.assertEqual(sum(r['day'] is not None for r in repairs), 7)
        self.assertEqual({r['token'] for r in repairs if speech.decode(r['before']) != r['token']},
                         {'hambre', 'honesta', 'herba', 'tempsigno'})
        self.assertEqual(speech.aid('tempsigno'), 'tehmp-seeg-noh')
        self.assertEqual(speech.aid('legi'), 'leh-ghee')
        self.assertEqual(speech.aid('honesta'), 'hoh-nehs-tah')

    def test_no_stress_or_diphthong_inferred(self):
        self.assertEqual(speech.segments('auma'), 'a u m a')
        self.assertEqual(speech.segments('nau'), 'n a u')
        self.assertEqual(speech.segments('audio'), 'a u d i o')
        self.assertEqual(speech.segments('dina-un'), 'd i n a u n')
        self.assertEqual(speech.segments('roja'), 'ɾ o dʒ a')
        self.assertEqual(speech.segments('gelo'), 'g e l o')
        self.assertEqual(speech.segments('yei'), 'j e i')
        self.assertEqual(speech.segments('alohi'), 'a l o h i')
        for bad in ('now', 'ah-oo-mah-', 'gh', 'yah-ah-ow', 'nahoo'):
            with self.assertRaises(ValueError):
                speech.decode(bad)
        with self.assertRaises(KeyError):
            speech.aid('lingua')

    def test_gestures_are_closed_exceptions(self):
        self.assertEqual({k for k in speech.VOCAB if speech.segments(k) is None}, {'hm','sh'})
        self.assertEqual(speech.aid('hm'), 'hmm')
        self.assertEqual(speech.aid('sh'), 'shh')
        self.assertEqual(speech.segments('he'), 'h e')
        with self.assertRaises(ValueError):
            speech.segments('sh mi')

    def test_boundary_audit_does_not_conflate_near_pairs(self):
        size, splits = speech.boundaries()
        self.assertEqual((size, len(splits), sum(map(len, splits.values()))), (1026, 95, 96))
        for token, cuts in splits.items():
            for cut in cuts:
                self.assertEqual(speech.segments(token), speech.segments(cut))
        self.assertEqual(splits['konsento'], ['kon sento'])
        self.assertNotEqual(speech.segments('konsento'), speech.segments('kontanto'))
        self.assertNotEqual(speech.segments('hodi'), speech.segments('odi'))

    def test_written_options_do_not_need_tts_to_flag(self):
        ties = speech.quiz_pairs(speech.CANON['lessons'])
        self.assertEqual([(x['day'], x['index']) for x in ties], [(47,6), (52,5), (53,12)])
        self.assertFalse(speech.quiz_pairs({'1': [dict(type='quiz', options=['16','60','6'])]}))

    def test_pilot_blind_order_and_day_gates(self):
        a, b = speech.pilot('A'), speech.pilot('B')
        self.assertNotEqual(a, b)
        self.assertCountEqual(a, b)
        self.assertEqual(a, speech.pilot('A'))
        self.assertEqual(len(a), 27)
        self.assertEqual(len(speech.pilot('A', first=True)), 16)
        for day in range(1,85):
            rows = speech.pilot('A', day)
            self.assertEqual(len(rows), len({(k,t) for k,t,g in rows}))
            for mode, word, _ in rows:
                self.assertLessEqual(speech.first_day(word), day)
                if mode == 'boundary':
                    self.assertLessEqual(speech.first_day(dict(speech.TIES)[word]), day)
        self.assertFalse(speech.pilot('A', 1))

    def test_integrated_cues_and_spoken_choices(self):
        candidate = ROOT / 'auma-canon-v19.json'
        if not candidate.exists():
            self.skipTest('Build the integrated candidate to check its cards.')
        data = json.loads(candidate.read_text(encoding='utf-8'))
        for item in data['vocab']:
            self.assertEqual(item['pronunciation'], speech.aid(item['token']))
            self.assertEqual(item['ttsKey'], item['token'])
        for steps in data['lessons'].values():
            for item in steps:
                if item.get('type') == 'word':
                    self.assertEqual(item['pronunciation'], speech.aid(item['word']))
        self.assertEqual(speech.quiz_pairs(data['lessons']), [])


if __name__ == '__main__':
    unittest.main()
