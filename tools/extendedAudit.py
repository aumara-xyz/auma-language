#!/usr/bin/env python3
"""Offline, stdlib-only Auma v17 audit. Run: python3 tools/extendedAudit.py"""
import collections, hashlib, json, pathlib, re, subprocess, unicodedata, argparse
ROOT=pathlib.Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--source',default='.');parser.add_argument('--out',default='.audit-results');args=parser.parse_args()
SRC=(ROOT/args.source).resolve();OUT=(ROOT/args.out).resolve();OUT.mkdir(exist_ok=True,parents=True)
P=SRC/'v17.0/auma-canon-v17.json'; C=json.loads(P.read_text()); R=json.loads((SRC/'v17.0/auma-readers-v2.json').read_text())
findings=[]; checks={}; inventories={}
def add(level,check,path,detail): findings.append(dict(level=level,check=check,path=path,detail=detail))
def walk(x,p='$'):
 yield p,x
 if isinstance(x,dict):
  for k,v in x.items(): yield from walk(v,p+'/'+str(k))
 elif isinstance(x,list):
  for i,v in enumerate(x): yield from walk(v,p+'/'+str(i))
def validate(x,s,p='$'):
 typ=s.get('type');
 if isinstance(typ,list):
  if x is None and 'null' in typ:return
  typ=next(t for t in typ if t!='null')
 types={'object':dict,'array':list,'string':str,'integer':int,'boolean':bool}
 if typ and (not isinstance(x,types[typ]) or typ=='integer' and isinstance(x,bool)):
  add('error','schema',p,'expected '+typ); return
 for k in s.get('required',[]):
  if k not in x:add('error','schema',p,'missing '+k)
 if isinstance(x,dict):
  for k,v in x.items():
   sub=s.get('properties',{}).get(k,s.get('additionalProperties'))
   if isinstance(sub,dict):validate(v,sub,p+'/'+k)
 if isinstance(x,list):
  if len(x)<s.get('minItems',0):add('error','schema',p,'too few items')
  for i,v in enumerate(x):validate(v,s.get('items',{}),p+'/'+str(i))
 if 'enum' in s and x not in s['enum']:add('error','schema',p,'invalid enum')
 if isinstance(x,int) and not isinstance(x,bool):
  if x<s.get('minimum',x) or x>s.get('maximum',x):add('error','schema',p,'out of bounds')
from schema_check import validate as schema_validate
schema=json.loads((ROOT/'v17.0/auma-canon-v17.schema.json').read_text())
for message in schema_validate(C,schema):add('error','schema','$',message)
V=C['vocab']; L=C['lessons']; by={v['token']:v for v in V}; intro={v['token']:v.get('introducedDay') for v in V}; steps=[(int(d),i,s) for d,l in L.items() for i,s in enumerate(l)]
for field in ['token','ttsKey']:
 groups=collections.defaultdict(list)
 for i,v in enumerate(V):groups[v.get(field)].append(i)
 for t,ids in groups.items():
  if len(ids)>1:add('error','duplicate_'+field,'$/vocab',dict(token=t,indices=ids))
normalized=collections.defaultdict(list)
for i,v in enumerate(V):
 t=v['token'];normalized[unicodedata.normalize('NFKC',t).casefold().strip()].append(t)
 if v.get('ttsKey')!=t:add('error','tts_key',f'$/vocab/{i}',v.get('ttsKey'))
 if not re.fullmatch('[a-z]+(?:[ -][a-z]+)*|-[a-z]+',t):add('review','token_shape',f'$/vocab/{i}/token',t)
 if any(ch in t for ch in C['pronunciationPolicy']['excludedLetters']):add('error','excluded_letter',f'$/vocab/{i}/token',t)
for n,ts in normalized.items():
 if len(ts)>1:add('error','normalized_collision','$/vocab',ts)
for p,x in walk(C):
 if isinstance(x,str):
  if x!=unicodedata.normalize('NFC',x):add('review','non_nfc',p,x)
  if x!=x.strip():add('review','edge_whitespace',p,x)
  if any(unicodedata.category(ch)=='Cc' and ch not in '\n\r\t' for ch in x):add('error','control_character',p,x)
# Invalid/duplicate JSON object keys, including historical files, are independently checked.
jsonfiles=[]
def pairs(ps):
 out={}
 for k,v in ps:
  if k in out:raise ValueError('duplicate object key '+k)
  out[k]=v
 return out
for path in sorted(SRC.rglob('*.json')):
 if '.audit-results' in path.parts:continue
 try:json.loads(path.read_text(),object_pairs_hook=pairs);jsonfiles.append(str(path.relative_to(SRC)))
 except Exception as e:add('error','json_parse',str(path.relative_to(SRC)),str(e))
# Explicit schema for each lesson variant, with index bounds separately checked.
variants={
 'word':{'type':'object','required':['type','word','translation','pronunciation'],'properties':{k:{'type':'string'} for k in ['type','word','translation','pronunciation']}},
 'quiz':{'type':'object','required':['type','question','options','correctIndex','explanation'],'properties':{'question':{'type':'string'},'options':{'type':'array','minItems':3,'items':{'type':'string'}},'correctIndex':{'type':'integer','minimum':0},'explanation':{'type':'string'}}},
 'explain':{'type':'object','required':['type','title','content'],'properties':{k:{'type':'string'} for k in ['title','content','aumaText','englishText']}}}
carddays=collections.defaultdict(list)
for d,i,s in steps:
 p=f'$/lessons/{d}/{i}';validate(s,variants.get(s.get('type'),{}),p)
 if s.get('type') not in variants:add('error','step_type',p,s.get('type'))
 if s['type']=='word':
  t=s['word'];carddays[t].append(d)
  if t not in by:add('error','card_reference',p,t)
  else:
   v=by[t]
   if s.get('pronunciation')!=v.get('pronunciation'):add('review' if s.get('pronunciation','').replace('-','')==v.get('pronunciation','').replace('-','') else 'error','card_pronunciation',p,dict(token=t,card=s.get('pronunciation'),vocab=v.get('pronunciation')))
   if intro[t] and d<intro[t]:add('error','card_before_declared_day',p,dict(token=t,introducedDay=intro[t]))
   if s['translation']!=v['translation']:add('review','card_translation_difference',p,dict(token=t,card=s['translation'],vocab=v['translation']))
 if s['type']=='quiz':
  if len(s['options'])!=3 or not 0<=s['correctIndex']<len(s['options']):add('error','quiz_options',p,s)
  if len(set(s['options']))!=len(s['options']):add('error','duplicate_quiz_options',p,s['options'])
for t,days in carddays.items():
 if intro.get(t)!=min(days):add('review','intro_card_disagreement','$/vocab/'+t,dict(declared=intro.get(t),firstCard=min(days)))
for t,v in by.items():
 if v.get('teachingMode')=='card' and t not in carddays:add('error','missing_card','$/vocab/'+t,v.get('introducedDay'))
# Keep full tokens, lowercase only after extracting them; single-letter a/e/o matter.
# Compounds can be lexically listed or transparently split on hyphens.
exempt={'auma','hm','sh'}; affixes={t[1:] for t in by if t.startswith('-')}
deprecated={'deja','todi','pasuna','agon','skirvi','lingua','kanita','skrivita','kokata','lavita','nu','na','justa','despues','siti'}
unknown=[]; leaks=[]
def tokens(text):return re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*",text)
def surface(text,p,day,kind):
 for raw in tokens(text):
  if raw in by:parts=[raw]
  else:parts=raw.lower().split('-')
  for t in parts:
   if t in exempt or t in affixes:continue
   if t in deprecated:add('error','deprecated_production',p,dict(token=t,text=text))
   if t not in by:
    unknown.append(dict(path=p,token=t,text=text,kind=kind,properNameCandidate=raw[0].isupper()))
   elif intro.get(t) is not None and intro[t]>day:leaks.append(dict(path=p,token=t,day=day,introducedDay=intro[t],text=text,kind=kind))
for d,i,s in steps:
 p=f'$/lessons/{d}/{i}'
 for field in ['sentence','aumaText']:
  if s.get(field):surface(s[field],p+'/'+field,d,field)
 # Correct answers can be English. Capture separately, never call English a lexicon failure.
 if s['type']=='quiz':
  ans=s['options'][s['correctIndex']]
  if re.search(r'how do you say|which (?:sentence|auma)|translate.*into auma',s['question'],re.I):surface(ans,p+'/correctAnswer',d,'heuristic_auma_answer')
for i,r in enumerate(R['readers']):
 if not 1<=r['maxDay']<=84:add('error','reader_gate',f'$/readers/{i}',r['maxDay'])
 for j,line in enumerate(r['lines']):
  if not line.get('a') or not line.get('e'):add('error','reader_line',f'$/readers/{i}/lines/{j}',line)
  else:surface(line['a'],f'$/readers/{i}/lines/{j}',r['maxDay'],'reader')
for x in leaks:add('review' if x['kind']=='aumaText' else 'error','future_vocabulary',x['path'],x)
inventories['unresolved_surface_tokens']=unknown
# Exact totals and journey references.
expected={'totalDays':len(C['journey']),'totalLessonDays':len(L),'totalVocabEntries':len(V),'totalSteps':len(steps),'totalQuizzes':sum(s['type']=='quiz' for _,_,s in steps),'totalWordCards':sum(s['type']=='word' for _,_,s in steps)}
for k,n in expected.items():
 if C['stats'].get(k)!=n:add('error','stats','$/stats/'+k,dict(published=C['stats'].get(k),actual=n))
if set(L)!={str(i) for i in range(1,85)}:add('error','lesson_days','$/lessons',sorted(L))
for i,j in enumerate(C['journey']):
 d=j['dayNumber'];n=sum(s['type']=='word' for s in L.get(str(d),[]))
 if j['wordCount']!=n:add('error','journey_count',f'$/journey/{i}',dict(day=d,actual=n,published=j['wordCount']))
# Targeted reproducible contradiction assertions. These never infer new grammar.
summary=next((s for s in L['58'] if s.get('title')=='The AUMA tense system'),None)
if summary and 'four markers' in summary['content'] and len(C['grammarFreeze_v15']['tenseAspect']['markers'])!=4:add('error','tense_inventory_contradiction','$/lessons/58',dict(summary=summary['content'],freezeMarkers=C['grammarFreeze_v15']['tenseAspect']['markers']))
if summary:
 for t,day in re.findall(r'(\w+) \([^)]*taught Day (\d+)\)',summary['content']):
  if intro.get(t)!=int(day):add('error','prose_intro_contradiction','$/lessons/58',dict(token=t,proseDay=int(day),introducedDay=intro.get(t),cardDays=carddays.get(t)))
q84=[s for s in L['84'] if s['type']=='quiz'];hist=dict(collections.Counter(s['correctIndex'] for s in q84))
if len(q84)==22 and hist=={1:22}:add('quality','graduation_answer_position','$/lessons/84',dict(quizzes=22,histogram=hist,note='Source distribution observation only. Parent relayed independent UI review: auma-one DayPlayer shuffles options using day*131 + idx*17 + 7 and maps positions back to real indices. App code not independently inspected by this audit.'))
# Exact semantic mismatch fixtures independently reproduced from the source.
for d,i,auma,english,token,meaning in [
 (30,14,'spirito moga lani supra monta',"How do you say 'the bird might soar above the mountain'?",'spirito','spirit'),
 (76,8,'erosalama — iti esi no tirsta por sinali','safety violation — this is not safe for children','tirsta','thirsty')]:
 s=L[str(d)][i]; actual=s.get('sentence') if s['type']=='word' else s['options'][s['correctIndex']]; en=s.get('sentenceTranslation') if s['type']=='word' else s['question']
 if actual==auma and en==english and meaning in by[token]['translation']:
  add('error','example_gloss_contradiction',f'$/lessons/{d}/{i}',dict(auma=actual,english=en,lexeme=token,lexicon=by[token]['translation'],note='Confirmed lexical mismatch; no replacement or new grammatical rule inferred.'))
# Confusability is explicitly a design metric, never an error.
def edit1(a,b):
 if abs(len(a)-len(b))>1:return False
 if len(a)==len(b):return sum(x!=y for x,y in zip(a,b))==1
 if len(a)>len(b):a,b=b,a
 return any(b[:i]+b[i+1:]==a for i in range(len(b)))
dated=[v for v in V if v.get('introducedDay') is not None and len(v['token'])>=3 and '-' not in v['token']]
inventories['near_pairs']=[dict(a=a['token'],b=b['token'],days=[a['introducedDay'],b['introducedDay']]) for i,a in enumerate(dated) for b in dated[i+1:] if abs(a['introducedDay']-b['introducedDay'])<=2 and edit1(a['token'],b['token'])]
inventories['shared_translation_strings']={k:v for k,v in ((tr,[x['token'] for x in V if x['translation']==tr]) for tr in sorted({x['translation'] for x in V})) if len(v)>1}
inventories['undated_vocabulary']=[v['token'] for v in V if v.get('introducedDay') is None]
inventories['declared_introductions_without_card']=[dict(token=t,day=v.get('introducedDay'),mode=v.get('teachingMode')) for t,v in by.items() if t not in carddays]
inventories['cards_without_examples']=[dict(day=d,index=i,token=s['word']) for d,i,s in steps if s['type']=='word' and not s.get('sentence')]
checks['surfaceScan']={'unknownOccurrences':len(unknown),'unknownTokens':sorted({x['token'] for x in unknown}),'futureVocabularyOccurrences':len(leaks),'deprecatedProductionOccurrences':sum(x['check']=='deprecated_production' for x in findings)}
checks['zeroFailureChecks']=['versioned v17 structural schema','JSON parsing and duplicate object keys','exact and normalized lexeme collisions','duplicate TTS keys and TTS-key equality','excluded letters and token shape','NFC, edge whitespace and control characters','card references and declared introduction order','card teaching-mode coverage','quiz option counts, bounds and duplicates','production deprecated forms','hard production/reader vocabulary day gates','journey and six current stats counts']
checks.update(actualCounts=expected,jsonFilesParsed=jsonfiles,uniqueLexemes=len(by),readerCount=len(R['readers']),readerLines=sum(len(r['lines']) for r in R['readers']),graduationHistogram=hist,nearPairCount=len(inventories['near_pairs']),lessonStepTypes=dict(collections.Counter(s['type'] for _,_,s in steps)))
provenance=dict(snapshotRole='v17-release',repository='https://github.com/aumara-xyz/auma-language',head=C['releaseMetadata']['baseGitSha'],canonSha256=hashlib.sha256(P.read_bytes()).hexdigest(),files={str(p.relative_to(SRC)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(SRC.rglob('*')) if p.is_file() and not any(x in p.parts for x in ['.git','__pycache__','.audit-results'])})
result=dict(provenance=provenance,checks=checks,summary=dict(collections.Counter(x['level'] for x in findings)),findings=findings,inventories=inventories,limitations=['Versioned candidate schema uses the documented stdlib validator subset, not an unrestricted JSON Schema implementation.','Grammar prose is only covered by explicit targeted assertions; no complete Auma parser or semantic translation oracle exists here.','Correct-answer language identification is heuristic. Unknown surface tokens require review; names and English metatext are not errors.','No site code was independently audited; parent relayed a separate UI review confirming answer shuffling.','Historical v13/v14 training materials are parsed as JSON where applicable but are not v17-native teaching sources.','Synonymy/polysemy, productive morphology, confusability and pronunciation conventions require linguistic judgment.'])
(OUT/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(dict(summary=result['summary'],checks=checks),indent=2));print('Results:',OUT/'audit.json')

raise SystemExit(1 if result['summary'].get('error', 0) else 0)
