import copy
import itertools
import json
import random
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
import holes  # noqa: E402
import machine as M  # noqa: E402
import passing as P  # noqa: E402
import record  # noqa: E402
import spec as S  # noqa: E402
import strict  # noqa: E402
import twenty  # noqa: E402

DRAFT = json.loads((ROOT/'draft.json').read_bytes())
HEART = json.loads((ROOT/'heart.json').read_bytes())
HARD = H.hard_words(DRAFT, H.lesson_order())


class Heart(unittest.TestCase):
    def broken(self, change, hard=HARD, build=None):
        bad = copy.deepcopy(DRAFT)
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
                    if path == (part,) and part in H.MAY_GROW or path == ('feelings',):
                        path = (part, next(iter(frozen)))
                    for change in ('remove', 'change'):
                        bad = copy.deepcopy(DRAFT)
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
        for piece, item in dict(la='strengths', ra='strengths', na='strengths', ari='builders', ina='builders', tano='builders',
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
                self.assertEqual(H.faults(DRAFT, HEART, HARD, pass_on=bad), ['where-it-came-from'])

    def test_the_lock(self):
        with tempfile.TemporaryDirectory() as d:
            copy_ = Path(d)/'v21-draft'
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
            for quote in ('ok', HEART['approvals'][0]['peter']):
                bad = copy.deepcopy(HEART)
                bad['approvals'].append(dict(date='x', items=[], peter=quote))
                heart.write_text(json.dumps(bad))
                self.assertEqual(run('--lock').returncode, 1)


class Machine(unittest.TestCase):
    def test_january_words_come_out_as_written(self):
        january = {'hapila': ('hapi', '', 'la', ''), 'amana': ('ama', '', 'na', ''), 'musikari': ('musika', '', '', 'ari'), 'bonina': ('bona', '', '', 'ina'),
                   'lerotano': ('lero', '', '', 'tano'), 'malero': ('lero', 'ma', '', ''), 'masereni': ('sereni', 'ma', '', ''), 'orisana': ('sana', 'ori', '', ''), 'nobona': ('bona', 'no', '', '')}
        for word, parts in january.items():
            self.assertEqual(M.build(*parts), word)

    def test_no_feeling_form_is_another_word(self):
        taken = set(count.WORDS)-{'amala', 'amara', 'amana'}
        for w, s in itertools.product([*S.FEEL, *S.KNOW], M.STRENGTH):
            self.assertNotIn(w+s, taken)

    def test_hapina_has_one_reading(self):
        self.assertEqual(M.parse('hapina', S.FEEL), [('', 'hapi', 'na', '')])

    def test_one_word_never_makes_the_same_form_twice(self):
        for w in (w for w in M.load()['words'] if len(w) > 3):
            made = M.forms(w)
            self.assertEqual(len(set(made.values())), len(made), w)

    def test_count_is_current(self):
        for name, text in count.pages().items():
            self.assertEqual((ROOT/name).read_text(), text)


class Counting(unittest.TestCase):
    def test_zero_to_999(self):
        w = DRAFT['counting']['words']
        self.assertEqual('-'.join(H.number(17, w)), 'des-seti')
        self.assertEqual('-'.join(H.number(46, w)), 'kuatro-des-heksa')
        self.assertEqual('-'.join(H.number(999, w)), 'suna-sento-suna-des-suna')


class ClearTalk(unittest.TestCase):
    def test_every_word_is_in_the_draft_and_every_source_is_read(self):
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
            if f == 'no' and base in strict.NO_OPPOSITE or b == 'ina' and not s and base[-1] == 'i':
                continue
            text = strict.join(parts)
            self.assertNotIn(text, seen)
            seen[text] = 1
            self.assertEqual(strict.word(text), parts)
        self.assertGreater(len(seen), 60000)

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
        bases = sorted(b for b in strict.BASES if b[-1] != 'i' and b not in strict.NO_OPPOSITE)
        w = lambda: strict.join({k: v for k, v in dict(front=r.choice(['', '', *M.FRONT]), word=r.choice(bases), strength=r.choice(['', '', *M.STRENGTH]), builder=r.choice(['', '', *M.BUILDER])).items() if v})
        one = lambda: ' '.join([*r.choice([[], [], ['iti'], ['du-des'], ['molta'], ['supero']]), r.choice([w(), 'Nami', 'Jean-Luc']), *([w()] if r.random() < .3 else [])])

        def t():
            j = r.choice([' e ', ' o '])
            return j.join(' di '.join(one() for _ in range(r.choice([1, 1, 2, 3]))) for _ in range(r.choice([1, 1, 2, 3])))
        who = lambda: r.choice(['Nami', 'Jean-Luc', 'persona', 'persona Vera', 'dosio', 'foto di Ravi'])
        seen = {}
        for _ in range(20000):
            ask, modal = r.choice(['', '', '', 'ka', 'keno']), r.choice(['', '', *strict.MODAL])
            time = r.choice([*strict.TIME, 'pasa suda', 'fura abi'])
            s = ' '.join(x for x in [ask, t(), time, r.choice(['', 'no']), modal, r.choice(['', 'no']) if modal else '', w(), r.choice(['', t()]),
                                     *(f'{r.choice(sorted(strict.OPEN))} {t()}' for _ in range(r.randint(0, 2)))] if x)
            head = r.choice(['', 'nuna, ', 'padi-la, ', f'udito de {who()}, ', 'udito de persona Vera, de dosio, ', f'fabulo de {who()}, ', 'no pali, '])
            s = head+s+('?' if ask else '.')
            parts = strict.read(s)
            self.assertEqual(strict.write(parts), s)
            self.assertEqual(seen.setdefault(json.dumps(parts), s), s)

    def test_what_is_not_strict_is_refused(self):
        for s in ('mi ama tu.', 'mi sta hapira tu.', 'nuna ta sta beni.', 'mi sta ama tu', 'tu sta ama mi?', 'mi sta sabe ke tu fura beni.', 'mi sta ama xoxo.', 'mi suda pasa tabera.', 'di mi sta beni.', 'mi sta la-hapi.', 'mi sta hapi-la-la.',
                  'udito-ra, ta sta beni.', 'nuna de Nami, ta sta beni.', 'fabulo-ra, ta sta beni.', 'udito de Ana, de Bo, de Cy, ta sta beni.', 'ka sapa sta beni?', 'sapa sta beni.', 'ami e sina o mama sta beni.', 'kosa tu sta koka?', 'yesta mi pasa beni.',
                  'mi sta sabe tu esi hapi.', 'mi abi esi hapi kwando mi kanta.', 'Mi sta ama tu.', 'mi sta ama sina-li.', 'mi sta teni un-des pesa.', 'udito de sapa, ta sta beni.',
                  'mi sta esi no-ama.', 'mi sta ama hapi-ina.', 'mi sta ama amala.', 'udito-la de Ravi, de Nami, ta sta beni.'):
            with self.subTest(s), self.assertRaises(strict.Unclear):
                strict.read(s)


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
        for name in ('Nuna', 'Nuna-ra', 'Padi-ra', 'Uditola', 'N\u0430mi', '\uff2eami', 'Na\u200bmi', 'Nami2', 'Nami-'):
            with self.subTest(name), self.assertRaises(strict.Unclear):
                strict.read(f'udito-ra de {name}, {self.CLAIM}')

    def test_real_names_work(self):
        for name in ('Ma', 'Ke', 'Tu', 'Ta', 'Sen', 'Abi', 'Suda', 'Doma', 'Kon', 'Anke', 'Nguyễn', 'José', 'O’Brien', 'Jean-Luc', '马', 'नमी', 'Ольга', 'ひろ子'):
            with self.subTest(name):
                s = f'padi, {name} sta ama {name}.'
                self.assertEqual(strict.write(strict.read(s)), s)
                strict.read(f'persona {name} sta ama Nami.')
        self.assertEqual(clear.read('udito de Amara, Nami ama Hana')[0]['from'], 'Amara')
        self.assertNotIn('feeling', clear.read('udito de Nami, ta vela Amara')[0])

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
        self.assertEqual(record.read_record([f'ai Oriel: {did} {proof}'])[0]['shown by'], proof)
        self.assertEqual(record.read_record([f'ai Oriel: {did}'])[0]['shown by'], 'nothing yet')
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


class Sound(unittest.TestCase):
    def test_every_softer_word_is_soft_and_free(self):
        swaps = {**DRAFT['softCore'], **DRAFT['softToday']}
        new = [x['softer'] for x in swaps.values()]
        self.assertEqual(len(DRAFT['softCore']), 60)
        self.assertEqual(len(set(new)), len(new))
        for w in new:
            self.assertTrue(H.soft(w), w)
            self.assertNotIn(w, set(count.WORDS)-{'sanatano'})


if __name__ == '__main__':
    unittest.main()
