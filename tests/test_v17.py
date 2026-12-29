import collections,copy,hashlib,json,pathlib,subprocess,sys,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from schema_check import validate
C=json.loads((ROOT/'v17.0/auma-canon-v17.json').read_text());B=json.loads((ROOT/'v16.0/auma-canon-v16.json').read_text());R=json.loads((ROOT/'v17.0/auma-readers-v2.json').read_text());V={v['token']:v for v in C['vocab']};L=C['lessons'];G=C['grammarReference_v17']
def load(p):return json.loads((ROOT/p).read_text())
class V17Tests(unittest.TestCase):
 def test_historical_files_byte_preserved(self):
  manifest=load('tests/fixtures/historical-sha256.json');self.assertGreater(len(manifest),20)
  for name,digest in manifest.items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
 def test_lexical_identity_and_lineage(self):
  expected=copy.deepcopy(B['vocab']);next(v for v in expected if v['token']=='-iva')['pronunciation']='ee-vah';self.assertEqual(C['vocab'],expected)
  self.assertEqual(C['grammarFreeze_v15'],B['grammarFreeze_v15']);self.assertEqual(C['trainingFreeze'],B['trainingFreeze'])
 def test_schema_positive(self):
  self.assertEqual(validate(C,load('v17.0/auma-canon-v17.schema.json')),[]);self.assertEqual(validate(R,load('v17.0/auma-readers-v2.schema.json')),[])
 def test_schema_negative_ambiguous_types_and_unknown_fields(self):
  schema=load('v17.0/auma-canon-v17.schema.json')
  for mutate in [lambda c:c['lessons']['1'][0].update(type='unknown'),lambda c:c['vocab'][0].update(introducedDay=True),lambda c:c['lessons']['84'][2].update(correctIndex=1.5),lambda c:c.update(undeclared=True)]:
   c=copy.deepcopy(C);mutate(c);self.assertTrue(validate(c,schema))
 def test_schema_validator_rejects_unknown_assertion(self):
  with self.assertRaises(ValueError):validate('x',{'type':'string','madeUpConstraint':True})
 def test_original_corrections(self):
  self.assertEqual(L['10'][6]['pronunciation'],V['skrivi']['pronunciation']);self.assertEqual(L['54'][8]['pronunciation'],V['ankora']['pronunciation'])
  self.assertEqual(V['-iva']['pronunciation'],'ee-vah');self.assertEqual(V['-iva']['ttsKey'],'-iva')
  s=L['30'][14];self.assertEqual(s['options'][s['correctIndex']],'avi moga lani supra monta');self.assertLessEqual(V['avi']['introducedDay'],30)
  self.assertTrue(all('spirito' not in x for x in s['options']));self.assertIn('avi moga lani',s['explanation'])
  self.assertEqual(L['76'][8]['sentence'],'erosalama — iti no esi bona por sinali');self.assertEqual(L['76'][8]['sentenceTranslation'],'safety violation — this is not good for children')
  self.assertEqual(L['54'][2]['sentenceTranslation'],'I heard that the island is good')
 def test_tense_inventory_contextual_default_and_reference(self):
  s=L['58'][10]['content'];self.assertIn('six overt particles',s);self.assertNotIn('Day 74',s)
  self.assertIn('taught Day 54',s);self.assertEqual(V['pasa']['introducedDay'],54)
  for t in ('pasa','fura','te','ven','abi','suda'):self.assertIn(t+' (',s)
  self.assertIn('contextual',G['unmarkedTense']);self.assertIn('yesta/doma',G['unmarkedTense'])
 def test_comparison_and_negation_pairs(self):
  self.assertEqual(L['47'][10]['sentence'],'malu no esi plu forta ke bona');self.assertLessEqual(V['plu']['introducedDay'],47)
  s=L['47'][5]['content'];self.assertIn('not the result of adding no to komo',s);self.assertNotIn('no memorization needed',s)
 def test_solo_established_meaning_without_new_scope_rule(self):
  s=L['58'][17];self.assertEqual(s['question'],'What does solo mean?');self.assertEqual(s['options'],['always','perhaps / maybe','only / just']);self.assertEqual(s['correctIndex'],2)
  self.assertEqual(s['options'][s['correctIndex']],V['solo']['translation']);self.assertIn('open grammar question',s['explanation'])
  self.assertIn('No new focus convention is adopted',G['scopeStatus']);self.assertFalse(any('solo' in x['pattern'] for x in G['predicatePatterns']));self.assertIn('Total predicate-slot order',str(G['openIssues']))
 def test_temporal_distractors_distinct_meanings(self):
  s=L['81'][23];self.assertEqual(s['options'],['pos arkoiris, pluva beni','pos pluva, arkoiris beni','ante pluva, arkoiris beni']);self.assertEqual(s['correctIndex'],1)
  self.assertIn('equivalent time placements',s['explanation']);self.assertIn('arkoiris beni pos pluva',G['temporalFrames'])
 def test_reader_anke_translation_and_no_late_ankora(self):
  line=R['readers'][0]['lines'][11];self.assertEqual(line['a'],'doma, we anda anke. adio, ami!');self.assertEqual(line['e'],'Tomorrow, we walk too. Goodbye, friend!')
  self.assertGreater(V['ankora']['introducedDay'],R['readers'][0]['maxDay'])
  before=load('v16.0/auma-readers-v1.json')['readers'];after=copy.deepcopy(R['readers']);after[0]['lines'][11]['e']=before[0]['lines'][11]['e'];self.assertEqual(before,after)
 def test_mastery_claims_and_counts(self):
  self.assertNotIn('entire canonical vocabulary lives in you',L['84'][26]['content']);self.assertNotIn('Every remaining canonical word',L['83'][0]['content'])
  self.assertNotIn('you know everything',L['84'][25]['englishText']);self.assertIn('76 recognition',L['84'][26]['content'])
  self.assertEqual(collections.Counter(v['teachingMode'] for v in C['vocab']),{'card':846,'pattern':26,'recognition':76})
  self.assertEqual(C['stats'],B['stats']);self.assertEqual(C['journey'],B['journey'])
 def test_quiz_keys_preserved(self):
  for day in L:
   self.assertEqual([s['correctIndex'] for s in L[day] if s['type']=='quiz'],[s['correctIndex'] for s in B['lessons'][day] if s['type']=='quiz'])
 def test_grammar_reference_does_not_duplicate_wh_subject_or_invent_global_order(self):
  self.assertIn('subject slot',G['questions']['order']);self.assertIn('questioned argument omitted',G['questions']['order']);self.assertIn('sapa esi tu',G['questions']['note'])
  self.assertTrue(any(x['id']=='G17-01' for x in G['openIssues']));self.assertIn('universal final-vowel',G['derivationReference']['open']);self.assertIn('ambi ami',G['numberReference']['plurality'])
 def test_profile_shape_only_and_negative_enums(self):
  schema=load('v17.0/intent-evidence-profile-v0.1.schema.json');f=load('tests/fixtures/intent-evidence.json');self.assertEqual(validate(f,schema),[])
  for path,val in [(('permission','decision'),'moga'),(('evidence',0,'basis'),'nuna'),(('evidence',0,'outcome'),'nevidi'),(('intent','kind'),'execute')]:
   x=copy.deepcopy(f);o=x
   for k in path[:-1]:o=o[k]
   o[path[-1]]=val;self.assertTrue(validate(x,schema))
  x=copy.deepcopy(f);x['authorizationByToken']='moga';self.assertTrue(validate(x,schema))
  # Demonstrate the boundary: schema cannot authenticate a claimed grant/verification.
  x=copy.deepcopy(f);x['permission']['decision']='granted';x['evidence'][0]['verification']='verified';self.assertEqual(validate(x,schema),[])
  doc=(ROOT/'v17.0/intent-evidence-profile-v0.1.md').read_text();self.assertIn('self-asserted values confer nothing',doc);self.assertIn('No operational runtime',doc)
 def test_readme_claim_boundaries(self):
  s=(ROOT/'README.md').read_text();self.assertNotIn('Hallucination becomes a syntax error',s);self.assertNotIn('never invents a word',s);self.assertNotIn('prose can never drift',s);self.assertNotIn('Deployed at auma.one: the v15',s)
  self.assertIn('not verified by this release',s);self.assertIn('publication and site migration are separate',s)
 def test_json_and_historical_jsonl_parse(self):
  def pairs(ps):
   out={}
   for k,v in ps:
    if k in out:raise ValueError('duplicate key '+k)
    out[k]=v
   return out
  for p in ROOT.rglob('*.json'):
   if '.audit-results' not in p.parts:json.loads(p.read_text(),object_pairs_hook=pairs)
  count=0
  for p in ROOT.rglob('*.jsonl'):
   for line in p.read_text().splitlines():
    if line.strip():json.loads(line,object_pairs_hook=pairs);count+=1
  self.assertGreater(count,2000)
 def test_generated_docs_deterministic_and_current(self):
  with tempfile.TemporaryDirectory(prefix='auma-v17-docs-') as tmp:
   outputs=[]
   for i in range(2):
    dest=pathlib.Path(tmp)/str(i);subprocess.run(['bun','tools/renderDocs.ts','v17.0/auma-canon-v17.json',str(dest)],cwd=ROOT,stdout=subprocess.DEVNULL,check=True)
    outputs.append({p.name:p.read_bytes() for p in dest.glob('*.md')})
   self.assertEqual(outputs[0],outputs[1]);self.assertEqual(set(outputs[0]),{"GRAMMAR.md","GOVERNANCE.md","CORPUS.md"})
   for name,blob in outputs[0].items():self.assertEqual((ROOT/'docs'/name).read_bytes(),blob,name)
   self.assertEqual((ROOT/'v17.0/GRAMMAR-v17.md').read_bytes(),outputs[0]['GRAMMAR.md']);self.assertNotIn(b'omitted..',outputs[0]['GRAMMAR.md'])
 def test_release_gate_and_snapshot(self):
  subprocess.run([sys.executable,'tools/releaseCheck.py'],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
if __name__=='__main__':unittest.main(verbosity=2)
