"""Regression tests for bilingual and structural errors found while comparing against v18."""
import copy
from collections import Counter
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import build
import coach

class Course(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c,cls.m=build.produce()
        cls.p=cls.c['practice_v19']

    def step(self,d,i):
        day,index=self.m['oldToNew'][str(d)][i]
        return self.c['lessons'][str(day)][index]

    def test_repeatable_outputs(self):
        for k,v in build.outputs().items():
            self.assertEqual((build.HERE/k).read_bytes(),v.encode(),k)

    def test_old_grammar_and_all_lexemes_retained(self):
        self.assertEqual(len(self.c['vocab']),1086)
        self.assertEqual(sum(a['pronunciation']!=b['pronunciation'] for a,b in zip(build.CANON['vocab'],self.c['vocab'])),9)
        self.assertEqual(sum(x['v18Status']=='candidate' for x in self.c['vocab']),138)
        self.assertTrue(all(x['canonStatus']=='canon' for x in self.c['vocab']))
        damaged=copy.deepcopy(self.c)
        next(x for x in damaged['vocab'] if x['token']=='kira')['translation']='want'
        with self.assertRaisesRegex(ValueError,'Lexical drift'):
            build.check(damaged,self.m)

    def test_all_numbers_have_unique_spellings(self):
        self.assertEqual(len(build.NUMBERS),101)
        for n in range(101): self.assertEqual(build.NUMBERS[build.count_form(n)],n)
        for n in (True,1.5,-1,101):
            with self.assertRaises(ValueError): build.count_form(n)
        for invalid in ['nula-des','des-nula','un-des','un-fo','sento-un','du-mila']:
            self.assertNotIn(invalid,build.NUMBERS)

    def test_old_arithmetic_fails_and_new_math_balances(self):
        with self.assertRaisesRegex(ValueError,'Arithmetic'):
            build.equation(build.CANON['lessons']['82'][13])
        for i in range(11,16): build.equation(self.step(82,i))
        self.assertEqual(self.step(82,13)['sentence'],'multa tri kon fo — des-du')

    def test_before_and_after_meanings(self):
        self.assertIn('phone',self.step(64,11)['sentenceTranslation'].lower())
        self.assertIn('kemo',self.step(72,14)['sentence'])
        self.assertIn('when',self.step(72,14)['sentenceTranslation'].lower())
        self.assertNotIn('cut',self.step(53,10)['englishText'])
        self.assertEqual(self.step(56,3)['aumaText'].count('nuna,'),2)
        self.assertIn('mili kani fruta',self.step(28,9)['aumaText'])
        self.assertNotIn('no exceptions',self.step(1,0)['content'])

    def test_quiz_keys(self):
        exam=[s['correctIndex'] for s in self.c['lessons']['84'] if s['type']=='quiz']
        self.assertEqual(sorted(Counter(exam).values()),[7,7,8])
        self.assertEqual(len(build.quiz_pairs(build.CANON['lessons'])),3)
        self.assertFalse(build.quiz_pairs(self.c['lessons']))
        patches={(r['day'],r['index']):r['after'] for r in build.read('src/lesson_repairs.json')}
        for d,steps in build.CANON['lessons'].items():
            for i,s in enumerate(steps):
                if s['type']!='quiz' or (int(d),i) in [(47,12),(44,5)]: continue
                key=patches.get((int(d),i),s)
                new=self.step(int(d),i)
                self.assertEqual(key['options'][key['correctIndex']],new['options'][new['correctIndex']],(d,i))

    def test_timing_and_review_tail(self):
        all_reviews=[r for d in range(1,106) for r in coach.review(d,True)]
        self.assertEqual(len(all_reviews),2952)
        uses=Counter(r['entry']['token'] for r in all_reviews)
        self.assertTrue(all(uses[t]==3 for t,x in coach.V.items() if x['v18Status']=='candidate'))
        self.assertTrue(all(uses[t]==0 for t,x in coach.V.items() if x['teachingMode']!='card'))
        self.assertNotIn('feka',[i['entry']['token'] for i in coach.review(83)])
        self.assertIn('adita',[i['entry']['token'] for i in coach.review(83)])
        self.assertIn('feka',[i['entry']['token'] for i in coach.review(83,True)])
        self.assertTrue(coach.review(104))
        self.assertEqual(coach.review(105),[]) # No new word cards on day 84.

    def test_damaged_future_words_rejected(self):
        self.assertIn('fura',build.eligible('mi fura kani',coach.V,9))
        with self.assertRaisesRegex(ValueError,'Too early'):
            build.eligible('mi fura kani',coach.V,8)
        with self.assertRaisesRegex(ValueError,'Too early'):
            build.eligible('a mi',coach.V,1)
        with self.assertRaisesRegex(ValueError,'Unregistered'):
            build.eligible('mi skirvi',coach.V,84)
        with self.assertRaisesRegex(ValueError,'Unregistered'):
            build.eligible('mi inventa-iva',coach.V,84)

    def test_lookups_are_not_promotions(self):
        for term,choices in [('we',{'we','mili'}),('book',{'libro','rezerva'}),('water',{'akwa','wata'}),('when',{'kemo','kwando'})]:
            x=coach.lookup('english',term)
            self.assertEqual(x['status'],'clarify')
            self.assertEqual(set(a['token'] for a in x['choices']),choices)
        for w,meaning in [('amili','family'),('korali','coral'),('risao','rice')]:
            self.assertEqual(coach.lookup('auma',w)['entry']['gloss'],meaning)
        self.assertEqual(coach.lookup('auma','ripeta')['entry']['sourceStatus'],'candidate')
        self.assertEqual(coach.lookup('auma','ami-li')['status'],'unresolved')
        self.assertEqual(coach.lookup('auma','skirvi')['status'],'unresolved')
        self.assertTrue(coach.lookup('auma','kira')['entry']['protected'])

    def test_grammar_alternatives_and_unknowns(self):
        for row in self.c['grammarReference_v19']['cases']:
            got=coach.lookup('auma',row['auma'])
            self.assertEqual(got['status'],row['verdict'],row)
        self.assertEqual(coach.lookup('auma','tu no debe anda')['status'],'ask')
        self.assertEqual(coach.lookup('auma','mi no suda kani')['status'],'hold')
        self.assertEqual(coach.lookup('auma','ka sapa koka sopa?')['models'][0]['auma'],'sapa koka sopa?')

    def test_graded_readers_and_reference_links(self):
        old={r['id']:r for r in build.read('../v17.0/auma-readers-v2.json')['readers']}
        refs={x['id'] for x in self.c['grammarReference_v19']['rules']+self.p['senses']['groups']}
        for r in build.read('readers-v3.json')['readers']:
            self.assertTrue(set(r['references'])<=refs)
            if r['id'] not in old: continue
            original=old[r['id']]
            self.assertEqual(r['maxDay'],original['maxDay'])
            changed=[i for i,(a,b) in enumerate(zip(original['lines'],r['lines']),1) if a!=b]
            self.assertEqual(changed,[a['line'] for a in r['changes']])
        for g in self.p['senses']['groups']:
            for ref in g['evidence']:
                f,pointer=ref.split('#/')
                obj=build.read('../'+f)
                for bit in pointer.split('/'):
                    obj=obj[int(bit)] if isinstance(obj,list) else obj[bit]
                self.assertTrue(obj,ref)

if __name__=='__main__':unittest.main()
