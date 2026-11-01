#!/usr/bin/env python3
"""Portable offline v18 candidate gate; bounded structure/compatibility, not language proof."""
import hashlib,json,pathlib,re
from schema_check import validate
ROOT=pathlib.Path(__file__).resolve().parents[1]
def ed1(a,b):
 if abs(len(a)-len(b))>1:return False
 if len(a)==len(b):return sum(x!=y for x,y in zip(a,b))<=1
 if len(a)>len(b):a,b=b,a
 return any(b[:i]+b[i+1:]==a for i in range(len(b)))
def decode(p):
 s=p.replace('-','').replace('gh','g')
 for a,b in [('ee','i'),('oo','u'),('ah','a'),('eh','e'),('oh','o')]:s=s.replace(a,b)
 return s
FORBIDDEN={'deja','todi','pasuna','agon','na','nu','justa','despues','siti','sega','skirvi','lingua','vola','kanita','skrivita','kokata','lavita'}
def check():
 b=json.loads((ROOT/'v17.0/auma-canon-v17.json').read_text());p=ROOT/'v18.0/auma-canon-v18.json';c=json.loads(p.read_text());v={x['token']:x for x in c['vocab']};new=c['vocab'][len(b['vocab']):]
 assert not validate(c,json.loads((ROOT/'v18.0/auma-canon-v18.schema.json').read_text()))
 assert c['vocab'][:len(b['vocab'])]==b['vocab'];assert len(v)==len(c['vocab'])
 for k in ['grammarFreeze_v15','grammarReference_v17','languageConstitution','communityEvolutionPolicy','pronunciationPolicy','canonPolicyForAumaModel','trainingFreeze','deprecatedForms','curriculumPolicy']:assert c[k]==b[k],k
 for x in new:
  t=x['token'];assert re.fullmatch('[abdefghijklmnoprstuvwyz]+',t);assert not re.search('[aeiou]{3}|sh|ch',t);assert decode(x['pronunciation'])==t,t
  assert x['ttsKey']==t;assert type(x['introducedDay'])==int and 1<=x['introducedDay']<=84;assert not x['sacredCore'] and not x['protectedCore'];assert x['canonStatus']=='candidate';assert x['teachingMode']=='card'
  assert not [y for y in FORBIDDEN if ed1(t,y)],t
  assert not [y for y in v if y!=t and ed1(t,y)],t
  cards=[s for s in c['lessons'][str(x['introducedDay'])] if s.get('word')==t];assert len(cards)==1;card=cards[0];assert card['translation']==x['translation'] and card['pronunciation']==x['pronunciation']
  for w in re.findall('[a-z]+',card['sentence']):assert w in v and v[w].get('introducedDay') is not None and v[w]['introducedDay']<=x['introducedDay'],(t,w)
 for day,steps in b['lessons'].items():assert c['lessons'][day][:len(steps)]==steps
 for d in c['journey']:
  day=str(d['dayNumber']);old=sum(s['type']=='word' for s in b['lessons'][day]);now=sum(s['type']=='word' for s in c['lessons'][day]);assert d['wordCount']==now and now-old<=6 and now<=max(20,old)
 for derived,base in [('laboristo','labori'),('gidisto','gida'),('triangulo','angulo')]:
  if derived in v:assert v[base]['introducedDay']<v[derived]['introducedDay']
 assert c['stats']['totalVocabEntries']==len(v);assert c['stats']['totalSteps']==sum(len(x) for x in c['lessons'].values());assert c['stats']['totalWordCards']==sum(s['type']=='word' for x in c['lessons'].values() for s in x)
 manifest_path=ROOT/'v18.0/historical-sha256.json'
 if manifest_path.exists():
  for name,digest in json.loads(manifest_path.read_text()).items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
 return {'version':c['version'],'baseEntries':len(b['vocab']),'candidateAdditions':len(new),'totalEntries':len(v),'canonSha256':hashlib.sha256(p.read_bytes()).hexdigest(),'grammarAndOldEntries':'unchanged','unrelatedNewEdit1':'none','deprecatedNearCollisions':'none','respellingLetterSequence':'all match','maxAddedCardsPerDay':6,'status':c['releaseMetadata']['status'],'limits':'Bounded checks only. No TTS, native-speaker/universal safety, complete grammar/translation or operational authorization guarantee.'}
if __name__=='__main__':print(json.dumps(check(),ensure_ascii=False,indent=2))
