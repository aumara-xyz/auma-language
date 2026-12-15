"""Exercise the shipped lesson index and check the release against accidental edits."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
import build
import coach
import lock


class Release(unittest.TestCase):
    def test_day_one_and_course_load(self):
        self.assertLessEqual({'kesi','plisa','ripeta','komprende'},
                             {x['word'] for x in coach.C['lessons']['1'] if x['type']=='word'})
        for day in range(1,85):
            packet=coach.lesson(day,strong=True)
            self.assertEqual(packet['record'],f'day-{day:02d}')
            self.assertEqual(packet['partner']['day'],day)
            self.assertEqual(packet['canonSha256'],coach.SHA)
            self.assertEqual([x['step'] for batch in packet['sets'] for x in batch],coach.C['lessons'][str(day)])
            self.assertTrue(1<=len(packet['sets'])<=2)
            for batch in packet['sets']:
                self.assertLessEqual(sum(x['step']['type']=='word' for x in batch),8)

    def test_sampled_and_scheduled_coverage(self):
        picked=set()
        for d in range(1,85):
            for act,words in coach.P['sample'][str(d)].items():
                self.assertLessEqual(len(words),3)
                for t in words:
                    self.assertIn([t,act],coach.P['reviews'][str(d)])
                    picked.add(t)
        self.assertEqual(len(picked),583)
        self.assertTrue({t for t,v in coach.V.items() if v['v18Status']=='candidate'}<=picked)
        self.assertEqual({t for rows in coach.P['reviews'].values() for t,a in rows},set(coach.P['firstCard']))

    def test_every_v18_step_has_its_own_destination(self):
        mapped=build.read('migration.json')['oldToNew']
        source=build.CANON['lessons']
        self.assertEqual(set(mapped),set(source))
        seen=set()
        for day,old in source.items():
            self.assertEqual(len(mapped[day]),len(old))
            for row,(d,i) in zip(old,mapped[day]):
                self.assertLessEqual(d,int(day))
                self.assertNotIn((d,i),seen)
                seen.add((d,i))
                new=coach.C['lessons'][str(d)][i]
                self.assertEqual((row['type'],row.get('word')),(new['type'],new.get('word')))
        self.assertEqual(len(seen),1602)

    def test_public_packet_limits_and_independent_reads(self):
        for bad in (0,85,True,1.5,'3'):
            with self.assertRaises(ValueError):coach.lesson(bad)
        packet=coach.lesson(82)
        self.assertNotRegex(json.dumps(packet),r'\b(feka|damu|skata|pesta|skota|insult|swear)\b')
        self.assertIn('multa',json.dumps(packet))
        self.assertIn('feka',json.dumps(coach.lesson(82,True)))
        packet['partner']['model']='personal attempt'
        self.assertNotIn('personal attempt',json.dumps(coach.lesson(82)))
        self.assertEqual(coach.lookup('english','we')['status'],'clarify')
        with patch.object(coach,'SHA','0'*64):
            with self.assertRaisesRegex(ValueError,'mismatch'):coach.lesson(1)

    def test_changed_reading_fails_verification(self):
        lock.verify()
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'v19.0'
            shutil.copytree(lock.ROOT,root,ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copy2(lock.ROOT.parent/'CURRENT.json',root.parent/'CURRENT.json')
            lock.verify(root)
            with (root/'READERS.md').open('ab') as handle:handle.write(b' ')
            with self.assertRaisesRegex(ValueError,'LOCK.json'):lock.verify(root)
