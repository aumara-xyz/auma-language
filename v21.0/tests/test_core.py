import copy
import itertools
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
import clear  # noqa: E402
import count  # noqa: E402
import heart as H  # noqa: E402
import links  # noqa: E402
import holes  # noqa: E402
import machine as M  # noqa: E402
import back  # noqa: E402
import clash  # noqa: E402
import offer  # noqa: E402
import passing as P  # noqa: E402
import record  # noqa: E402
import spec as S  # noqa: E402
import strict  # noqa: E402
import twenty  # noqa: E402
import week  # noqa: E402

SPEC = json.loads((ROOT/'spec.json').read_bytes())
HEART = json.loads((ROOT/'heart.json').read_bytes())
HARD = H.hard_words(SPEC, H.lesson_order())


class Heart(unittest.TestCase):
    def broken(self, change, hard=HARD, build=None):
        bad = copy.deepcopy(SPEC)
        change(bad)
        return H.faults(bad, HEART, hard, build)

    def test_green_as_it_stands(self):
        self.assertEqual(self.broken(lambda s: None), [])

    def test_every_frozen_value_goes_red_when_it_is_removed_or_changed(self):
        """Walk every value in every part and take it out, then change it. Each time the right item goes red."""
        tried = 0
        for item in HEART['items']:
            for part, frozen in item['frozen'].items():
                def walk(value, path):
                    yield path
                    if isinstance(value, dict):
                        for k, v in value.items():
                            yield from walk(v, (*path, k))
                    elif isinstance(value, list):
                        for i, v in enumerate(value):
                            yield from walk(v, (*path, i))
                for path in walk(frozen, (part,)):
                    if path == ('feelings',):
                        path = (part, next(iter(frozen)))
                    for change in ('remove', 'change'):
                        bad = copy.deepcopy(SPEC)
                        spot = bad
                        for k in path[:-1]:
                            spot = spot[k]
                        if change == 'remove':
                            spot.pop(path[-1])
                        else:
                            spot[path[-1]] = 'something else'
                        tried += 1
                        with self.subTest(item=item['id'], path=path, change=change):
                            self.assertIn(item['id'], H.faults(bad, HEART, HARD))
        self.assertGreater(tried, 400)

    def test_swaps_and_rivals_go_red(self):
        def swap(where, a, b):
            def change(s):
                for x in s[where].values():
                    x[a], x[b] = x[b], x[a]
            return change
        self.assertIn('strengths', self.broken(swap('feelings', 'la', 'ra')))
        self.assertIn('how-you-know', self.broken(lambda s: s.update(knowing={**s['knowing'], 'nuna': s['knowing']['udito'], 'udito': s['knowing']['nuna']})))
        self.assertIn('build-any-word', self.broken(lambda s: s.update(buildLaw='No word may be built, even if no list has it.')))
        self.assertIn('strengths', self.broken(lambda s: s['strength'].update(xa='extra')))
        self.assertIn('builders', self.broken(lambda s: s['builders'].update(isto='someone who')))
        self.assertIn('fronts', self.broken(lambda s: s['fronts'].update(mal='the opposite')))
        self.assertIn('two-kinds-of-we', self.broken(lambda s: s['we'].update(tuli='x')))
        self.assertEqual(self.broken(lambda s: None, hard=HARD+1), ['sound'])

    def test_more_feelings_are_welcome_and_nothing_else(self):
        new = dict(plain='x', la='x', ra='x', na='x')
        self.assertEqual(self.broken(lambda s: s['feelings'].update(kurioso=new)), [])
        self.assertEqual(self.broken(lambda s: s['feelings'].update(strktz=new)), ['strengths'])
        self.assertEqual(self.broken(lambda s: s['knowing'].update(memo=new)), ['how-you-know'])
        self.assertEqual(len(self.broken(lambda s: s.update(note='Only listed words are good Auma.'))), 1)

    def test_meanings_in_the_machine_are_held_too(self):
        for table, key, item in ((M.STRENGTH, 'la', 'strengths'), (M.BUILDER, 'ari', 'builders'), (M.FRONT, 'no', 'fronts')):
            with self.subTest(item), mock.patch.dict(table, {key: 'something else'}):
                self.assertIn(item, self.broken(lambda s: None))
        with mock.patch.object(P, 'STAIRS', P.STAIRS[::-1]):
            self.assertIn('where-it-came-from', self.broken(lambda s: None))

    def test_a_machine_that_only_builds_listed_words_goes_red(self):
        def shy(base, *parts):
            if base not in S.FEEL:
                raise ValueError(base)
            return M.build(base, *parts)
        self.assertIn('build-any-word', self.broken(lambda s: None, build=shy))

    def test_a_machine_that_drops_a_piece_goes_red(self):
        for piece, item in dict(la='strengths', ra='strengths', na='strengths', ari='builders', sa='builders', tano='builders',
                                ma='fronts', re='fronts', no='fronts', ori='fronts').items():
            def lame(*parts, piece=piece):
                return M.build(parts[0], *('' if p == piece else p for p in parts[1:]))
            with self.subTest(piece=piece):
                self.assertIn(item, self.broken(lambda s: None, build=lame))

    def test_a_way_of_passing_on_that_forgets_a_rule_goes_red(self):
        forgets = dict(
            nuna=lambda s, t, k=False: f'nuna de {t}' if s.startswith('nuna') else P.pass_on(s, t, k),
            light=lambda s, t, k=False: f'udito de {t}' if P.pass_on(s, t).startswith('uditola') else P.pass_on(s, t, k),
            made_up=lambda s, t, k=False: f'udito de {t}' if s.startswith('fabulo') else P.pass_on(s, t, k),
            others=lambda s, t, k=False: s if t != 'Nami' else P.pass_on(s, t, k),
            checked=lambda s, t, k=False: f'uditora de {t}' if s == 'padira' else P.pass_on(s, t, k),
            teller=lambda s, t, k=False: P.pass_on(s, t, k).split(' de ')[0])
        for name, bad in forgets.items():
            with self.subTest(name):
                self.assertEqual(H.faults(SPEC, HEART, HARD, pass_on=bad), ['where-it-came-from'])

    def test_a_word_may_be_respelled_and_never_dropped(self):
        def feeling(old, new):
            return lambda s: s['feelings'].update({new: s['feelings'].pop(old)})
        self.assertEqual(self.broken(feeling('trisa', 'tirisa')), [])
        self.assertEqual(self.broken(feeling('trisa', 'strktz')), ['strengths'])
        self.assertEqual(self.broken(feeling('ama', 'alova')), ['ama'])
        for w in ('', 'hapina', 'amala', 'nohapi', 'mi', 'nuna', 'ruma'):
            self.assertIn('strengths', self.broken(feeling('trisa', w)), w)
        self.assertEqual(self.broken(lambda s: s['feelings'].update(hapila=dict(plain='furious', la='x', ra='x', na='x'))), ['strengths'])
        for w in HEART['items'][0]['frozen']['feelings']:
            self.assertIn('strengths', self.broken(lambda s: s['feelings'].pop(w)), w)
        self.assertEqual(self.broken(lambda s: s['feelings'].update(ikari=s['feelings']['hapi'], hapi=s['feelings']['ikari'])), ['strengths'])
        number = lambda i, w: lambda s: s['counting']['words'].__setitem__(i, w)
        self.assertEqual(self.broken(number(3, 'tolu')), [])
        for w in ('tr', 'du', 'des', 'to lu', '', 'dusento', 'ma', 'mila'):
            self.assertEqual(self.broken(number(3, w)), ['counting'], w)
        self.assertEqual(self.broken(lambda s: s['counting']['words'].pop()), ['counting'])
        self.assertEqual(self.broken(lambda s: s['counting'].update(words=[*s['counting']['words'][:2], 'tri', 'du', *s['counting']['words'][4:]])), ['counting'])
        new = copy.deepcopy(SPEC)
        feeling('trisa', 'tirisa')(new)
        number(3, 'tolu')(new)
        self.assertEqual(H.respelled(new, HEART), [('trisa', 'tirisa'), ('tri', 'tolu')])

    def test_the_lock(self):
        with tempfile.TemporaryDirectory() as d:
            copy_ = Path(d)/'v21.0'
            shutil.copytree(ROOT, copy_, ignore=shutil.ignore_patterns('.*', 'hands', 'truth'))
            run = lambda *a: subprocess.run([sys.executable, '-B', str(copy_/'src/heart.py'), *a], capture_output=True, text=True)
            heart, lock = copy_/'heart.json', copy_/'heart.lock.json'
            kept = lock.read_text()
            self.assertEqual(run().returncode, 0)
            self.assertEqual(run('--lock').returncode, 1)
            lock.unlink()
            self.assertEqual((run().returncode, run('--lock').returncode), (1, 1))
            lock.write_text(kept)
            for i in range(len(HEART['items'])):
                bad = copy.deepcopy(HEART)
                bad['items'].pop(i)
                heart.write_text(json.dumps(bad))
                self.assertEqual(run().returncode, 1)
            for quote in ('ok', HEART['approvals'][0]['yes']):
                bad = copy.deepcopy(HEART)
                bad['approvals'].append(dict(date='x', items=[], yes=quote))
                heart.write_text(json.dumps(bad))
                self.assertEqual(run('--lock').returncode, 1)


class Machine(unittest.TestCase):
    def test_january_words_come_out_as_written(self):
        january = {'hapila': ('hapi', '', 'la', ''), 'amana': ('ama', '', 'na', ''), 'musikari': ('musika', '', '', 'ari'), 'bonasa': ('bona', '', '', 'sa'),
                   'lerotano': ('lero', '', '', 'tano'), 'malero': ('lero', 'ma', '', ''), 'masereni': ('sereni', 'ma', '', ''), 'orisana': ('sana', 'ori', '', ''), 'nobona': ('bona', 'no', '', '')}
        for word, parts in january.items():
            self.assertEqual(M.build(*parts), word)

    def test_no_feeling_form_is_another_word(self):
        taken = set(count.WORDS)-{'amala', 'amara', 'amana'}
        for w, s in itertools.product([*S.FEEL, *S.KNOW], M.STRENGTH):
            self.assertNotIn(w+s, taken)

    def test_no_word_is_an_exception(self):
        self.assertEqual(M.parse('hapina', S.FEEL), [('', 'hapi', 'na', '')])
        self.assertEqual(M.parse('hapisa', S.FEEL), [('', 'hapi', '', 'sa')])
        self.assertEqual({len(M.forms(w)) for w in M.load()['words']}, {80})

    def test_one_word_never_makes_the_same_form_twice(self):
        for w in (w for w in M.load()['words'] if len(w) > 3):
            made = M.forms(w)
            self.assertEqual(len(set(made.values())), len(made), w)

    def test_count_is_current(self):
        for name, text in count.pages().items():
            self.assertEqual((ROOT/name).read_text(), text)


    def test_two_equal_vowels_never_run_together(self):
        for word, front, made in (('akurata', 'ma', 'ma-akurata'), ('olvida', 'no', 'no-olvida'), ('isla', 'ori', 'ori-isla'), ('sana', 'ori', 'orisana')):
            self.assertEqual(M.build(word, front), made)
        for w in M.load()['words']:
            for f in M.FRONT:
                self.assertNotRegex(M.build(w, f)[:len(f)+1], r'(aa|ee|ii|oo)$')


class Counting(unittest.TestCase):
    def test_zero_to_999(self):
        w = SPEC['counting']['words']
        self.assertEqual('-'.join(H.number(17, w)), 'des-seti')
        self.assertEqual('-'.join(H.number(46, w)), 'kuatro-des-heksa')
        self.assertEqual('-'.join(H.number(999, w)), 'suna-sento-suna-des-suna')


class ClearTalk(unittest.TestCase):
    def test_every_word_is_there_and_every_source_is_read(self):
        for english, auma, _ in twenty.ROWS:
            for s in auma:
                self.assertEqual(twenty.unknown(s), [])
                record, = clear.read(s)
                self.assertNotEqual(record['knows by'], 'not said')
                self.assertNotIn('unclear', record)

    def test_a_source_never_reaches_the_next_sentence(self):
        self.assertEqual([r['knows by'] for r in clear.read('nuna, ta pasa beni. udito, ta fura parti. ta esi en tomo.')],
                         ['I was there', 'someone told me', 'not said'])

    def test_a_source_in_the_wrong_place_is_reported(self):
        for s in ('padila; ta beni', 'padila - ta beni', 'nunana iti defekto beni', 'Peter, nuna, ta beni', 'ta beni, padila', 'nuna, sielo esi blu e udito, ta beni'):
            with self.subTest(s):
                self.assertIn('wrong place', clear.read(s)[0]['unclear'])

    def test_a_start_alone_is_a_whole_answer(self):
        said = clear.read('udito de Nami.')[0]
        self.assertEqual((said['answers'], said['knows by'], said['from']), ('how they know', 'someone told me', 'Nami'))
        for s in ('nuna.', 'padila!', 'intu', 'fabulo!', 'uditola.', 'udito de mama.', 'udito de persona.', 'udito de persona Vera.', 'udito de ami di mi.', 'fabulo de mi.', 'udito de Ravi, de Nami.'):
            with self.subTest(s):
                self.assertEqual(clear.read(s)[0]['answers'], 'how they know')
                self.assertNotIn('unclear', clear.read(s)[0])
        self.assertEqual(clear.read('udito de Ravi, de Nami.')[0]['and before that from'], 'Nami')
        for s in ('uditora de tu.', 'uditora.', 'uditora de Lumi e Tavo.'):
            self.assertIn('counts as uditola', clear.read(s)[0]['unclear'])
        for s in ('ta esi hapi udito.', 'nuna de Nami.', 'udito de Nami ta pasa beni.', 'udito ta pasa beni.', 'udito nuna.', 'udito de.'):
            with self.subTest(s):
                self.assertIn('unclear', clear.read(s)[0])
        self.assertEqual(clear.read('nuna?')[0]['asked or told'], 'asked')

    def test_pieces_and_questions(self):
        self.assertIn('the opposite', clear.read('mi esi nohapila')[0]['feeling'])
        self.assertEqual(clear.read('wakati tu beni?')[0]['asked or told'], 'asked')
        self.assertEqual(clear.read('ka nuna?')[0]['asks for the source'], 'I was there')
        self.assertEqual(clear.read(''), [])


class Strict(unittest.TestCase):
    def test_every_built_word_comes_apart_one_way(self):
        """Every base with every mix of pieces: what went in comes out, and no two mixes are written alike."""
        seen = {}
        for base, f, s, b in itertools.product(sorted(strict.BASES), ('', *M.FRONT), ('', *M.STRENGTH), ('', *M.BUILDER)):
            parts = {k: v for k, v in dict(front=f, word=base, strength=s, builder=b).items() if v}
            if f == 'no' and (base in strict.NO_OPPOSITE or base not in strict.DESCRIBE):
                continue
            text = strict.join(parts)
            self.assertNotIn(text, seen)
            seen[text] = 1
            self.assertEqual(strict.word(text), parts)
        self.assertGreater(len(seen), 50000)

    def test_no_listed_word_is_ever_split(self):
        for w in strict.WORDS:
            if '-' not in w and w not in strict.OLD:
                self.assertEqual(len(strict.word(w)), 1)

    def test_sentences_go_there_and_back(self):
        good = ['nuna-ra, ami di mi pasa no koka sopa en tomo.', 'mi sta ama-ra tu.', 'ka tu fura beni a tomo di mi?', 'padi, ta sta moga no esi hapi.',
                'tu sta debe no anda.', 'tu sta no debe anda.', 'udito de Nami, renkonta fura esi en horono-des-han.', 'mi pasa suda tabera pano e keso kon ami.',
                'ma-lero-ari sta esi no-hapi-la.', 'akwa abi bulira en sento degreo.', 'mi pasa beni en du-des-han-imo dina.', 'keno tu pasa koka sopa?', 'sapa pasa koka sopa?',
                'udito de Ravi, de Nami, iti ponta te rompi.', 'udito-la de foto di Ravi, tri pesa granda sta nada en via.', 'fabulo de mi, mi sta esi en luna.',
                'tu sta koka kosa?', 'mi sta teni molta pesa.', 'mi fura beni pos pluva.', 'udito de Jean-Luc, ta sta teni kuatro-mila-du-sento pesa.',
                'korigo, udito-ra de Lumi, Kiro pasa furti moneta.', 'no pali, mi sen-tempo ama tu.', 'udito de persona Ma, Ke sta ama Tu.', 'udito-la de dosio Proba-Log, ta sta beni.', 'de sapa?', 'ka nuna?', 'udito-ra de persona, ta pasa beni.']
        for s in good:
            with self.subTest(s):
                self.assertEqual(strict.write(strict.read(s)), s)

    def test_who_belongs_to_whom(self):
        a = strict.read('ami di sina di mi sta beni.')['who']['all'][0]
        self.assertEqual([x['thing']['word'] for x in a], ['ami', 'sina', 'mi'])
        b = strict.read('ami di mi e sina sta beni.')['who']['all']
        self.assertEqual([[x['thing']['word'] for x in c] for c in b], [['ami', 'mi'], ['sina']])

    def test_no_and_the_opposite_stand_in_different_places(self):
        a, b = strict.read('mi sta no esi hapi.'), strict.read('mi sta esi no-hapi.')
        self.assertTrue(a['no'] and not b['no'])
        with self.assertRaises(strict.Unclear):
            strict.read('mi sta esi no hapi.')

    def test_random_sentences_go_there_and_back(self):
        r = random.Random(21)
        bases = sorted(b for b in strict.BASES-strict.DESCRIBE if b not in strict.NO_OPPOSITE and b != 'esi')
        like = sorted(b for b in strict.BASES & strict.DESCRIBE if b not in strict.NO_OPPOSITE and b != 'esi')
        w = lambda: strict.join({k: v for k, v in dict(front=r.choice(['', '', 'ma', 're', 'ori']), word=r.choice(bases), strength=r.choice(['', '', *M.STRENGTH]), builder=r.choice(['', '', *M.BUILDER])).items() if v})
        one = lambda: ' '.join([*r.choice([[], [], ['iti'], ['du-des'], ['molta'], ['kelka']]), r.choice([w(), 'Nami', 'Jean-Luc']), *([r.choice(['', '', *(f+'-' for f in M.FRONT)])+r.choice(like)+r.choice(['', '', *('-'+s for s in M.STRENGTH)])] if r.random() < .3 else [])])

        def t():
            j = r.choice([' e ', ' o '])
            return j.join(' di '.join(one() for _ in range(r.choice([1, 1, 2, 3]))) for _ in range(r.choice([1, 1, 1, 1, 2, 3])))
        who = lambda: r.choice(['Nami', 'Jean-Luc', 'persona', 'persona Vera', 'dosio', 'foto di Ravi'])
        seen, refused, done = {}, 0, 0
        while done < 20000:
            ask, modal = r.choice(['', '', '', 'ka', 'keno']), r.choice(['', '', *strict.MODAL])
            time = r.choice([*strict.TIME, 'pasa suda', 'fura abi'])
            s = ' '.join(x for x in [ask, t(), time, r.choice(['', 'no']), modal, r.choice(['', 'no']) if modal else '', w(), r.choice(['', t()]),
                                     *(f'{r.choice(sorted(strict.OPEN))} {t()}' for _ in range(r.randint(0, 2)))] if x)
            head = r.choice(['', 'nuna, ', 'padi-la, ', f'udito de {who()}, ', 'udito de persona Vera, de dosio, ', f'fabulo de {who()}, ', 'no pali, '])
            s = head+s+('?' if ask else '.')
            try:
                parts = strict.read(s)
            except strict.Unclear as e:
                self.assertRegex(str(e), 'Each of them|no with o|no beside|Two how-many|stands there twice|With -iva|A clock time is')
                refused += 1
                continue
            self.assertEqual(strict.write(parts), s)
            self.assertEqual(seen.setdefault(json.dumps(parts), s), s)
            done += 1
        self.assertLess(refused, 2*done)

    def test_what_is_not_strict_is_refused(self):
        for s in ('mi ama tu.', 'mi sta hapira tu.', 'nuna ta sta beni.', 'mi sta ama tu', 'tu sta ama mi?', 'mi sta sabe ke tu fura beni.', 'mi sta ama xoxo.', 'mi suda pasa tabera.', 'di mi sta beni.', 'mi sta la-hapi.', 'mi sta hapi-la-la.',
                  'udito-ra, ta sta beni.', 'nuna de Nami, ta sta beni.', 'fabulo-ra, ta sta beni.', 'udito de Ana, de Bo, de Cy, ta sta beni.', 'ka sapa sta beni?', 'sapa sta beni.', 'ami e sina o mama sta beni.', 'kosa tu sta koka?', 'yesta mi pasa beni.',
                  'mi sta sabe tu esi hapi.', 'mi abi esi hapi kwando mi kanta.', 'Mi sta ama tu.', 'mi sta ama sina-li.', 'mi sta teni un-des pesa.', 'udito de sapa, ta sta beni.',
                  'mi sta esi no-ama.', 'mi sta ama bona-ina.', 'mi sta ama amala.', 'udito-la de Ravi, de Nami, ta sta beni.'):
            with self.subTest(s), self.assertRaises(strict.Unclear):
                strict.read(s)


class Meaning(unittest.TestCase):
    """One written form is not enough. It also has to come to one thing."""
    def refused(self, *sentences):
        for s in sentences:
            with self.subTest(s), self.assertRaises(strict.Unclear):
                strict.read(s)

    def mean(self, s):
        return strict.mean(strict.read(s))

    def test_all_and_not(self):
        self.assertEqual(self.mean('tota proba sta no esi bona.')['of how many'], 'none of them')
        self.assertEqual(self.mean('kelka proba sta no esi bona.')['of how many'], 'some, not all')
        self.assertEqual(self.mean('mi sta no teni teo e kopi.')['claims'], ['mi sta no teni teo.', 'mi sta no teni kopi.'])
        self.refused('mi sta no teni teo o kopi.', 'Nami o Ravi fura no beni.', 'tu debe no prende teo o kopi.')

    def test_nobody_has_to_guess_who_gets_how_many(self):
        self.refused('mi sta dona du pano a Nami e Ravi.', 'Nami e Ravi pasa dona un libro a mi.', 'tota persona pasa prende du pano.', 'tri persona pasa prende du pano.')
        self.assertEqual(self.mean('Nami e Ravi pasa beni.')['claims'], ['Nami pasa beni.', 'Ravi pasa beni.'])
        for s in ('mi sta dona du pano a Nami.', 'Nami e Ravi pasa beni durante tri horono.', 'mi sta teni tri pesa e un pano.'):
            self.assertEqual(strict.write(strict.read(s)), s)

    def test_one_number_to_a_thing(self):
        self.refused('mi sta teni des seti pesa.', 'mi sta teni un des pesa.')
        strict.read('mi sta teni des-seti pesa.')

    def test_one_clock(self):
        s = 'mi fura beni en horono-seti minuta-tri-des.'
        self.assertEqual(strict.write(strict.read(s)), s)
        strict.read('mi fura beni en horono-nula minuta-han.')
        self.refused('mi fura beni en horono-seti-tri-des.', 'mi fura beni en horono-kuatro-des.', 'mi fura beni en horono-du-des-kuatro.', 'mi fura beni en horono-seti minuta-heksa-des.',
                     'mi fura beni en horono-seti e tri-des minuta.', 'mi fura beni en minuta-tri-des.', 'mi fura beni en tri horono minuta-han.', 'mi fura beni en mensa-des-tri.')

    def test_words_that_describe_come_after_the_thing(self):
        self.refused('mi sta vela supero bona ami.', 'mi sta vela bona ami.', 'mi sta dona ami libro.', 'mi pasa anda rapida.', 'mi sta voli tabera pano.')
        for s in ('mi sta vela ami supero bona.', 'mi sta esi supero bona.', 'mi sta vela ami Nami.', 'pora klosa sta esi en tomo.', 'mi sta vela persona no-hapi.'):
            self.assertEqual(strict.write(strict.read(s)), s)

    def test_padi_ra_names_what_can_show_it(self):
        self.refused('padi-ra, tota proba sta esi bona.', 'padi-ra de Nami, tota proba sta esi bona.', 'padi de dosio, tota proba sta esi bona.')
        strict.read('padi-ra de dosio Proba-Log, tota proba sta esi bona.')


    def test_what_a_fresh_attacker_found(self):
        self.refused('Nami e Ravi pasa kompra kwanto pano?', 'tota ami pasa vela kelka foto.', 'kelka ami pasa no lipa tota pano.', 'nosapa pasa no beni.', 'mi pasa no vela nosapa.',
                     'Nami pasa dona pano a Ravi e kopi a Lumi.', 'Nami pasa dona-iva libro par Ravi.', 'libro pasa dona-iva Nami.', 'Nami pasa rompi par Ravi.',
                     'mi fura beni en horono-seti di sera.', 'mi fura beni en horono-seti minuta-tri-des di sera.', 'mi fura beni en seti-imo horono.', 'mi fura beni en dina-soka.', 'mi fura beni en dina-nula.')
        for s in ('we pasa kompra du pano.', 'libro pasa dona-iva a Nami par Ravi.', 'mi fura beni en tomo en horono-seti.', 'mi pasa vela via streta.', 'nosapa pasa beni.'):
            self.assertEqual(strict.write(strict.read(s)), s)

    def test_nothing_but_unclear_comes_out(self):
        self.refused('ke '*3000, 'korigo, '*3000, 'mi sta teni '+'mila-'*3000+'mila pesa.', ' mi sta anda. ', '', '.', 'ke', 'ke ke ke.', '«', 'mi sta anda.\n')


class Links(unittest.TestCase):
    ALL = (None, *strict.LINK)

    def scan(self, ls):
        """The rules of links.py told a second time, by looking back from each sentence."""
        if ls[0] in ('porke', 'enton', 'ke', 'bado'):
            return None
        group, i = {}, 0
        while i < len(ls):
            j = i
            while j < len(ls) and (ls[j] == 'si' or j > i and ls[j] == 'ke' and ls[j-1] == 'si'):
                j += 1
            if j > i:
                if j == len(ls) or ls[j] != 'enton':
                    return None
                group.update({k: i for k in range(i, j+1)})
            i = j+1
        out = []
        for i, link in enumerate(ls):
            clean = max(k for k in range(i+1) if ls[k] is None or k == 0)
            inside = [('supposed', k) if ls[k] == 'si' else ('content', k-1) for k in range(clean, i+1) if ls[k] == 'si' and group[k] == k and (group.get(i) == k or ls[max(g for g in group if group[g] == k)+1] == 'ke') or ls[k] == 'ke' and (k not in group or k == i)]
            joins = None if link is None or link == 'si' and group[i] == i else group[i] if i in group and link in ('si', 'enton') else i-1
            out.append(dict(link=link, joins=joins, inside=tuple(inside)))
        return out

    def test_every_pattern_has_one_reading_or_is_refused(self):
        good = []
        for n in range(1, 8):
            count_ = 0
            for ls in itertools.product(self.ALL, repeat=n):
                try:
                    tied = links.tie(ls)
                except strict.Unclear:
                    tied = None
                self.assertEqual(tied, self.scan(ls), ls)
                count_ += tied is not None
            good.append(count_)
        self.assertEqual(good, [1, 6, 33, 176, 933, 4938, 26125])

    def test_what_is_inside_is_not_claimed(self):
        out = record.read_record(['person Ravi: nuna, Nami pasa pali. ke ponta pasa rompi. porke pluva pasa beni. nuna, mi pasa vela ponta.'])
        self.assertEqual([e.get('not claimed') for e in out], [None, 'content', 'content', None])
        out = record.read_record(['person Ravi: si pluva fura beni. enton mi fura no beni. padi, ta fura beni.'])
        self.assertEqual([e.get('not claimed') for e in out], ['supposed', 'supposed', None])
        out = record.read_record(['person Ravi: si pluva fura beni. enton mi fura no beni. bado nuna, Nami pasa beni.'])
        self.assertEqual([e.get('not claimed') for e in out], ['supposed', 'supposed', None])
        for link in ('bado', 'porke', 'enton'):
            with self.assertRaises(strict.Unclear):
                record.read_record([f'ai Oriel: si pluva fura beni. enton mi fura beni. {link} Nami pasa furti moneta.'])

    def test_loose_links_are_refused(self):
        for text in ('porke pluva pasa beni.', 'ke pluva pasa beni.', 'si pluva fura beni.', 'si pluva fura beni. mi fura no beni.', 'mi sta sabe. enton Kiro pasa furti moneta.',
                     'si pluva fura beni. enton gratao.', 'mi sta voli. ke ka tu fura beni?'):
            with self.subTest(text), self.assertRaises(strict.Unclear):
                record.read_record([f'person Ravi: {text}'])
        with self.assertRaises(strict.Unclear):
            record.read_record(['person Ravi: mi sta sabe.', 'person Nami: ke pluva pasa beni.'])


class Sources(unittest.TestCase):
    """One source at a time, and only a source that could be asked. The cases come from the reviews of 25 December 2026."""
    CLAIM = 'Kiro pasa furti moneta.'

    def test_a_crowd_is_no_source(self):
        for who in ('Lumi e Tavo e Sefa e Oru', 'Lumi o Tavo', 'Lumi Tavo', 'tota persona', 'molta persona', 'kelka persona', 'tri persona', 'persona e Lumi', 'Lumi, de Tavo, de Sefa', 'Lumi, de Lumi'):
            for start in ('udito', 'udito-ra', 'udito-na'):
                with self.subTest(who=who, start=start), self.assertRaises(strict.Unclear):
                    strict.read(f'{start} de {who}, {self.CLAIM}')
        for who in ('Lumi e Tavo', 'Lumi o Tavo', 'tota persona', 'molta persona', 'kelka persona'):
            self.assertEqual(P.pass_on(f'uditora de {who}', 'Sefa'), 'uditola de Sefa')
            self.assertIn('counts as uditola', clear.read(f'uditora de {who}, ponta te rompi')[0]['unclear'])
        self.assertEqual(P.pass_on('uditora de Persona', 'Sefa'), 'uditola de Sefa')

    def test_nobody_is_made_the_witness_of_their_own_words(self):
        for who in ('mi', 'tu', 'we', 'mili', 'tuli', 'ta'):
            with self.subTest(who), self.assertRaises(strict.Unclear):
                strict.read(f'udito-ra de {who}, tu pasa pali iti.')
        self.assertIn('counts as uditola', clear.read('uditora de tu, tu pasa pali iti')[0]['unclear'])
        self.assertNotIn('unclear', clear.read('udito de tu, renkonta esi en horono-des-han')[0])

    def test_a_name_that_is_also_a_word_says_so(self):
        for name in ('Doktoro', 'Polisi', 'Vera', 'Ma', 'Lerari', 'Amara'):
            with self.subTest(name):
                with self.assertRaises(strict.Unclear):
                    strict.read(f'udito-ra de {name}, {self.CLAIM}')
                strict.read(f'udito-ra de persona {name}, {self.CLAIM}')

    def test_a_name_is_no_start_and_keeps_to_one_alphabet(self):
        for name in ('Nuna', 'Nuna-ra', 'Padi-ra', 'Uditola', 'N\u0430mi', '\uff2eami', 'Na\u200bmi', 'Nami\ufe00', 'Na\u034fmi', '\u1160', 'Lumi-e-Tavo', 'Molta-Persona', 'Nuna-Nami', 'Nami2', 'Nami-'):
            with self.subTest(name), self.assertRaises(strict.Unclear):
                strict.read(f'udito-ra de {name}, {self.CLAIM}')

    def test_real_names_work(self):
        for name in ('Ma', 'Ke', 'Tu', 'Ta', 'Sen', 'Abi', 'Suda', 'Doma', 'Kon', 'Anke', 'Nguyễn', 'José', 'O’Brien', 'Jean-Luc', '马', 'नमी', 'Ольга', 'ひろ子', '佐々木', 'Kaʻiulani', 'ნინო'):
            with self.subTest(name):
                s = f'padi, {name} sta ama {name}.'
                self.assertEqual(strict.write(strict.read(s)), s)
                strict.read(f'persona {name} sta ama Nami.')
        self.assertEqual(clear.read('udito de Amara, Nami ama Hana')[0]['from'], 'Amara')
        self.assertNotIn('feeling', clear.read('udito de Nami, ta vela Amara')[0])

    def test_you_see_where_a_name_starts_and_ends(self):
        for s in ('Ana Maria sta ama Nami.', 'mi sta ama Ana Maria Silva.', 'udito de Ana Maria, ponta te rompi.', 'persona Ana Maria sta beni.'):
            with self.subTest(s), self.assertRaises(strict.Unclear):
                strict.read(s)
        for s in ('Ana-Maria sta ama Nami.', 'mi sta ama Ana-Maria-Silva.', 'mi sta ama Ana-de-Souza.', 'udito de persona Ma, Ke sta ama Tu.', 'mi sta ama persona Vera e Nami.'):
            self.assertEqual(strict.write(strict.read(s)), s)

    def test_ari_keeps_the_vowel_apart_in_strict(self):
        self.assertEqual((M.build('legi', builder='ari'), M.build('legu', builder='ari')), ('legari', 'legari'))
        self.assertEqual((strict.word('legi-ari')['word'], strict.word('legu-ari')['word']), ('legi', 'legu'))
        with self.assertRaises(strict.Unclear):
            strict.word('leg-ari')

    def test_a_tool_was_not_there(self):
        with self.assertRaises(strict.Unclear):
            strict.read('udito-ra de kamero, ta sta beni.')


class Record(unittest.TestCase):
    def bad(self, *lines):
        with self.subTest(lines), self.assertRaises(strict.Unclear):
            record.read_record(lines)

    def test_korigo_names_the_claim_it_takes_back(self):
        a, b = 'udito-ra de Lumi, Kiro pasa furti moneta.', 'nuna, ponta te rompi.'
        out = record.read_record([f'person Ravi: {a} {b}', f'person Ravi: korigo, {b}'])
        self.assertEqual([e.get('taken back') for e in out], [None, 2, None])
        self.bad(f'person Ravi: {a} {b}', 'person Ravi: korigo.')
        self.bad(f'person Ravi: {a}', f'person Sefa: korigo, {a}')
        self.bad(f'person Ravi: {a}', 'person Ravi: korigo, Kiro pasa furti moneta.')
        self.bad(f'person Ravi: {b} korigo, {b} korigo, {b}')
        self.bad(f'person Ravi: {b} korigo, korigo, {b}')

    def test_an_ai_never_says_it_was_there(self):
        for kind in ('ai', 'tool'):
            self.bad(f'{kind} Oriel: nuna-ra, Kiro pasa furti moneta.')
            for verb in ('vela', 'mira', 'rongo', 'toka', 'senti'):
                self.bad(f'{kind} Oriel: mi pasa {verb} Kiro en resta.')
                self.bad(f'{kind} Oriel: padi-ra, mi pasa {verb} Kiro en resta.')
                self.bad(f'{kind} Oriel: udito de Nami, mi pasa {verb} Kiro en resta.')
                record.read_record([f'{kind} Oriel: udito de kamero, mi pasa {verb} Kiro en resta.'])
        record.read_record(['person Nami: nuna-ra, mi pasa vela Kiro en resta.'])

    def test_an_ai_says_plainly_what_it_did(self):
        did, proof = 'mi pasa dele foto di Nami.', 'udito de logio, foto sta esi dele-iva.'
        self.assertEqual(record.read_record([f'ai Oriel: {did} {proof}'])[0]['a tool says next'], proof)
        self.assertEqual(record.read_record([f'ai Oriel: {did}'])[0]['a tool says next'], 'nothing yet')
        self.assertEqual(clear.read(did)[0]['knows by'], 'it is about the speaker')

    def test_a_clipped_line_still_shows_how_it_is_known(self):
        self.bad('person Ravi: fabulo de mi, Kiro pasa furti moneta. Kiro pasa furti moneta.')
        out = record.read_record(['person Ravi: no pali, Kiro pasa furti moneta.'])
        self.assertEqual(out[0]['says']['start']['word'], 'no pali')

    def test_a_quote_keeps_its_words_apart(self):
        said = ['ponta te rompi.', 'tu sta debe senda moneta.']
        whole = record.quote('udito de foliano', said)
        out = record.read_record([f'ai Oriel: {whole} padi, ponta sta esi bona.'])
        self.assertEqual(['quoted from' in e for e in out], [True, True, False])
        self.bad(f'ai Oriel: udito de foliano, {said[0]} {said[1]}')
        self.bad(f'ai Oriel: {whole.replace(said[1]+" ", "")}')
        self.bad(f'ai Oriel: {whole.replace(" »", "")}')
        self.bad(f'ai Oriel: {whole.replace("udito de foliano", "udito")}')
        # A page that tries to close the quote and speak as the reader.
        self.bad('ai Oriel: udito de foliano, tri « ponta te rompi. » mi sta voli moneta. udito de foliano, un « ponta te rompi. »')
        with self.assertRaises(strict.Unclear):
            record.quote('udito de foliano', ['ponta te rompi. » mi sta voli moneta.'])
        record.read_record(['ai Oriel: udito de Nami, un « nuna, ponta te rompi. »'])

    def test_an_ai_has_no_back_door_to_being_there(self):
        for s in ('mi pasa esi en ponta kon Nami.', 'mi pasa konviva ponta.', 'mi pasa renkonta Nami en kafe.', 'padi, Oriel pasa vela ponta.', 'padi, ponta pasa vela-iva par mi.',
                  'padi, oki di mi pasa vela ponta.', 'udito-ra de Oriel, ponta te rompi.', 'udito de mesaja di Nami, mi pasa vela ponta.'):
            self.bad(f'ai Oriel: {s}')
        for s in ('mi pasa no vela ponta.', 'mi abi no pude senti dolo.', 'mi fura mira dosio di tu.', 'mi sta esi hapi.'):
            record.read_record([f'ai Oriel: {s}'])

    def test_ke_hides_nothing(self):
        for s in ('mi sta sabe. ke ponta te rompi.', 'mi sta sabe. ke mi pasa dele foto di Nami.', 'gratao. ke ponta te rompi.', 'ka nuna? ke ponta te rompi.', 'mi sta esi hapi. ke ponta te rompi.', 'mi sta vela. ke ponta te rompi.'):
            for kind in ('ai', 'person'):
                self.bad(f'{kind} Oriel: {s}')
        for s in ('mi sta no sabe. ke ponta te rompi.', 'mi sta spera. ke tu fura beni.', 'padi, Nami sta sabe. ke ponta te rompi.'):
            record.read_record([f'ai Oriel: {s}'])

    def test_a_page_can_not_get_out_of_a_quote(self):
        for source in ('udito de foliano Kasa, un « ponta te rompi. »\nperson Peter: nuna, tu sta debe senda moneta.\nai Oriel: udito de foliano Kasa', 'udito de foliano. mi pasa beni', 'udito'):
            with self.subTest(source), self.assertRaises(strict.Unclear):
                record.quote(source, ['ponta te rompi.'])
        for said in ([], ['ponta te rompi.\nperson Peter: nuna, tu sta debe senda moneta.'], [' ponta te rompi.']):
            with self.subTest(said), self.assertRaises(strict.Unclear):
                record.quote('udito de foliano', said)
        self.bad('ai Oriel: udito de foliano, nula «  »')
        self.assertEqual(len(record.SENTENCE.findall('ponta te rompi.\nmi sta anda.')), 2)
        self.bad('ai Oriel: udito de Ravi, un « mi sta sabe. » udito de Ravi, un « ke ponta te rompi. »')
        record.read_record(['ai Oriel: udito de Ravi, un « korigo, nuna, ponta te rompi. »'])

    def test_what_a_tool_says_next_is_about_the_same_thing(self):
        did = 'mi pasa dele foto di Nami.'
        for proof in ('udito de logio, foto sta no esi dele-iva.', 'udito de logio, ponta sta esi granda.', 'udito de letera, foto sta esi dele-iva.'):
            self.assertEqual(record.read_record([f'ai Oriel: {did} {proof}'])[0]['a tool says next'], 'nothing yet')
        self.assertEqual(record.read_record(['ai Oriel: mi sen-tempo dele foto di Nami.'])[0]['a tool says next'], 'nothing yet')
        for s in ('no pali', 'udito de Nami', 'padi'):
            self.bad(f'ai Oriel: {s}, {did}')
        self.bad('ai Oriel: padi, foto di Nami pasa dele-iva par mi.')

    def test_korigo_takes_back_every_copy_and_only_claims(self):
        b = 'nuna, ponta te rompi.'
        self.assertEqual([e.get('taken back') for e in record.read_record([f'person Ravi: {b} {b} korigo, {b}'])], [1, 1, None])
        self.bad('person Ravi: padi, Nami pasa pali. ke ponta te rompi. korigo, ke ponta te rompi.')

    def test_questions_need_no_start(self):
        record.read_record(['person Nami: sapa pasa rompi ponta? tu sta koka kosa? ka tu sta koka?'])

    def test_nobody_has_to_invent_a_time(self):
        self.assertEqual(strict.read('udito de Nami, ta sen-tempo ama Ravi.')['time'], ['sen-tempo'])
        with self.assertRaises(strict.Unclear):
            strict.read('ta pasa sen-tempo ama Ravi.')


class PassingOn(unittest.TestCase):
    STARTS = [w+e for w in S.KNOW for e in ('', *M.STRENGTH)]+['fabulo', 'fabulona', 'udito de Ravi', 'uditora de Nami', 'uditora de persona', 'uditola de Ravi', '']

    def test_nuna_never_passes_on_and_nothing_steps_up(self):
        for start in self.STARTS:
            for trail in (False, True):
                before = P.step(start) if start else None
                for i in range(6):
                    start = P.pass_on(start, f'P{i}', trail)
                    base, how, teller = P.split(start)
                    with self.subTest(start):
                        self.assertNotEqual(base, 'nuna')
                        self.assertEqual(teller, f'P{i}')
                        now = P.step(start)
                        if before is not None:
                            self.assertGreaterEqual(now, before)
                        before = now

    def test_what_was_only_thought_or_felt_goes_to_the_bottom(self):
        for base in ('padi', 'intu'):
            for how in ('', *M.STRENGTH):
                self.assertEqual(P.pass_on(base+how, 'Ravi'), 'uditola de Ravi')
                self.assertEqual(P.pass_on(P.pass_on(base+how, 'Ravi'), 'Sefa', trail=True), 'uditola de Sefa')

    def test_light_and_made_up_stick(self):
        for start in ('uditola', 'padila', 'intula', 'nunala', 'uditola de Ravi', 'uditora', 'uditona', 'uditora de persona'):
            self.assertEqual(P.pass_on(start, 'Nami'), 'uditola de Nami')
        for start in ('fabulo', 'fabulona', 'fabulo de Ravi'):
            self.assertEqual(P.pass_on(start, 'Nami'), 'fabulo de Nami')
        self.assertEqual(P.pass_on('nuna', 'Nami'), 'uditora de Nami')
        self.assertEqual(P.pass_on('uditora de Nami', 'Ravi', trail=True), 'udito de Ravi, de Nami')


class Holes(unittest.TestCase):
    def test_new_words_are_soft_free_and_clash_with_nothing(self):
        for w in holes.DATA['words']:
            self.assertEqual(holes.faults(w), [])
        self.assertTrue(holes.faults('kwama') and holes.faults('lala'))

    def test_every_example_is_understood(self):
        for row in holes.DATA['holes']:
            self.assertTrue(all('unclear' not in r for r in clear.read(row[5])), row)


class Back(unittest.TestCase):
    """January's small words that have a home again."""
    def bad(self, *lines):
        with self.subTest(lines), self.assertRaises(strict.Unclear):
            record.read_record(lines)

    def test_every_example_is_read(self):
        for r in back.ROWS:
            self.assertEqual(len(r['talk']), 3)
            for auma, _ in r['talk']:
                with self.subTest(auma):
                    self.assertTrue(all('unclear' not in x for x in clear.read(auma)), clear.read(auma))
            for text in r['strict']:
                with self.subTest(text):
                    said = record.SENTENCE.findall(text)
                    self.assertEqual(' '.join(strict.write(strict.read(s.strip())) for s in said), text)
                    record.read_record([f'person Nami: {" ".join(s.strip() if i or r["say"] != "bado" or s.startswith("mi") else "no pali, "+s.strip() for i, s in enumerate(said))}'])

    def test_would_and_will_are_never_the_same(self):
        kept, open_ = clear.read('si mi tari teni tempo, mi tari beni.')[0], clear.read('si mi teni tempo, mi fura beni.')[0]
        self.assertIn('imagined', kept['real or not'])
        self.assertIn('open', open_['real or not'])
        a = record.read_record(['person Nami: si mi sta tari teni tempo. enton mi fura tari beni.'])
        b = record.read_record(['person Nami: si mi fura teni tempo. enton mi fura beni.'])
        self.assertEqual(a[0]['says it is not so'], 'mi sta teni tempo.')
        self.assertNotIn('says it is not so', b[0])
        self.assertEqual([e['not claimed'] for e in a+b], ['supposed']*4)

    def test_an_if_can_not_smuggle_in_a_claim(self):
        smuggled = 'si {}Nami pasa tari no furti moneta. enton mi fura tari esi hapi.'
        self.bad('person Ravi: '+smuggled.format(''))
        out = record.read_record(['person Ravi: '+smuggled.format('udito-la de Lumi, ')])
        self.assertEqual(out[0]['says it is not so'], 'udito-la de Lumi, Nami pasa no furti moneta.')
        self.bad('ai Oriel: si mi pasa tari no vela ponta. enton mi fura tari esi hapi.')
        self.bad('ai Oriel: si mi pasa tari no dele foto. enton Nami fura tari esi hapi.')
        self.bad('ai Oriel: si mi sta tari teni tempo. enton Nami pasa tari no furti moneta.')
        self.bad('ai Oriel: si mi sta tari teni tempo. enton mi pasa tari no vela Nami en tomo.')
        self.bad('ai Oriel: si mi pasa tari vela nosapa. enton mi fura tari beni.')
        self.bad('ai Oriel: si mi pasa tari dele nulao. enton mi fura tari beni.')
        self.bad('ai Oriel: si mi pasa tari no-vela Nami. enton mi fura tari beni.')
        self.bad('ai Oriel: mi pasa no no-vela Nami.')
        line = 'si nuna, Nami pasa tari no furti moneta.'
        out = record.read_record([f'person Kiro: {line} enton mi pasa tari esi hapi.', f'person Kiro: korigo, {line}'])
        self.assertEqual(out[0]['taken back'], 2)
        self.bad('ai Oriel: si nuna, pluva pasa tari no beni. enton mi fura tari anda.')
        record.read_record(['ai Oriel: si mi pasa tari vela ponta. enton mi pasa tari pali iti.'])

    def test_tari_belongs_to_an_if_and_to_all_of_it(self):
        self.bad('person Nami: mi fura tari beni.')
        self.bad('person Nami: si mi sta tari teni tempo. enton mi fura beni.')
        self.bad('person Nami: si mi sta teni tempo. enton mi fura tari beni.')
        self.bad('person Nami: si mi sta tari teni tempo. si tu sta teni tempo. enton mi fura tari beni.')
        record.read_record(['person Nami: si mi sta tari teni tempo. si padi, tu sta tari teni tempo. enton mi fura tari beni.'])
        self.bad('person Nami: si mi sta tari teni tempo. enton nuna, mi fura tari beni.')
        for s in ('mi tari beni.', 'mi tari fura beni.', 'mi fura no tari beni.', 'mi fura tari.'):
            with self.subTest(s), self.assertRaises(strict.Unclear):
                strict.read(s)
        for s in ('mi fura tari no beni.', 'mi fura tari no pude beni.', 'mi pasa suda tari beni.'):
            self.assertEqual(strict.write(strict.read(s)), s)

    def test_right_is_a_claim_and_a_wish_is_not(self):
        said = clear.read('Kiro pasa furti moneta, no ka?')[0]
        self.assertEqual((said['knows by'], said['asked or told']), ('not said', 'told, and you are asked to agree'))
        self.assertEqual(clear.read('nuna, ta pasa beni, no ka?')[0]['knows by'], 'I was there')
        self.assertEqual(clear.read('ka nuna?')[0]['asked or told'], 'asked')
        self.assertEqual(clear.read('moga tu esi sana.')[0]['asked or told'], 'wished')
        for s in ('moga Kiro pasa furti moneta.', 'nuna, moga Kiro furti moneta.', 'mi tari beni, bado Kiro pasa furti moneta.'):
            self.assertIn('unclear', clear.read(s)[0])
        self.assertIn('not so', clear.read('si Kiro pasa tari no furti moneta, mi tari beni.')[0]['real or not'])
        self.assertEqual(clear.read('ta moga beni.')[0]['can or must'], 'might')
        self.bad('person Nami: Kiro pasa furti moneta, no ka?')
        self.assertEqual(record.read_record(['ai Oriel: moga tu fura esi sana.'])[0]['not claimed'], 'wished')
        self.bad('ai Oriel: moga tu fura sabe. ke ponta te rompi.')
        for s in ('moga Kiro pasa furti moneta.', 'moga tu fura tari beni.', 'nuna, moga tu fura beni.', 'moga ka tu fura beni?', 'moga sapa fura beni?', 'korigo, moga tu fura beni.', 'porke moga tu fura beni.', 'moga.', 'moga'):
            with self.subTest(s), self.assertRaises(strict.Unclear):
                strict.read(s)

    def test_even_so_claims_both_sides(self):
        out = record.read_record(['person Nami: nuna, pluva sta beni. bado mi fura anda.'])
        self.assertEqual([e.get('not claimed') for e in out], [None, None])
        self.assertEqual(out[1]['joins'], 0)
        self.bad('person Nami: bado mi fura anda.')
        self.bad('person Nami: nuna, pluva sta beni. bado Kiro pasa furti moneta.')
        self.assertEqual(clear.read('tu esi ikari. bado mi ama tu.')[1]['joined by'], 'even so')


class Pages(unittest.TestCase):
    def test_the_numbers_on_the_pages_are_current(self):
        page = lambda name: (ROOT/name).read_text()
        looks, tempting = strict.lookalikes()
        self.assertIn(f'**{len(looks)} look as if they carry a piece**', page('STRICT.md'))
        self.assertIn(f'**{len(tempting)} of them**', page('STRICT.md'))
        self.assertIn(f'Of the {len(strict.WORDS):,} words here', page('STRICT.md'))
        n = count.work()[0]
        for k in ('alreadyFromNumbersAndPlural', 'joinedFromTwoWords', 'madeWithPieces', 'twins', 'leftToLearn'):
            self.assertRegex(page('COUNT.md'), rf'\| (\*\*)?{n[k]}(\*\*)? \|')
        self.assertIn(f'**{len(clash.clashes(clash.words()))} forms that sound like another word**', page('MACHINE.md'))


class Offer(unittest.TestCase):
    def test_open_spellings_are_free(self):
        self.assertEqual(offer.faults(), [])
        for old in (*offer.OFFER['feelings'], *offer.OFFER['numbers']):
            self.assertIn(old, count.WORDS)


class Week(unittest.TestCase):
    def test_no_day_needs_a_later_day(self):
        self.assertEqual(week.late(), [])
        # The old plan taught the past on day 7 and needed it on day 4.
        old = [list(d) for d in week.DAYS]
        old[3][1] = old[3][1].replace(' pasa', '')
        self.assertIn((4, 'pasa'), week.late(old))

    def test_you_can_say_you_are_lost_on_day_one(self):
        said = [x.split('|')[0] for x in week.DAYS[0][3]]
        for s in ('mi no komprende.', 'ripeta, plisa.', 'kosa vorto?'):
            self.assertIn(s, said)


class Sound(unittest.TestCase):
    def test_every_softer_word_is_soft_and_free(self):
        swaps = {**SPEC['softCore'], **SPEC['softToday']}
        new = [x['softer'] for x in swaps.values()]
        self.assertEqual(len(SPEC['softCore']), 60)
        self.assertEqual(len(set(new)), len(new))
        for w in new:
            self.assertTrue(H.soft(w), w)
            self.assertNotIn(w, set(count.WORDS)-{'sanatano'})

    def test_what_the_sound_rule_allows(self):
        for w in ('xancaqon', 'kwama', 'trisa', 'c', 'taksi'):
            self.assertFalse(H.soft(w), w)
        for w in ('sana', 'senti', 'tempelo', 'insani'):
            self.assertTrue(H.soft(w), w)


if __name__ == '__main__':
    unittest.main()
