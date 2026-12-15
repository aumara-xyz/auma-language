#!/usr/bin/env python3
"""Reproduce the preserved v17 release audit/lint/schema gates. No network or application runtime."""
import argparse,collections,json,pathlib,re,subprocess,sys,tempfile
from schema_check import validate
ROOT=pathlib.Path(__file__).resolve().parents[1]
def load(name):return json.loads((ROOT/name).read_text())
def snapshot(audit,lint):
 result=re.search(r'errors (\d+) · warnings (\d+)',lint)
 assert result and result[1]=='0',lint
 c=load('v17.0/auma-canon-v17.json');r=load('v17.0/auma-readers-v2.json')
 return {'version':'canon-v17','date':'2026-10-27','status':'release','baseGitSha':c['releaseMetadata']['baseGitSha'],'lint':{'errors':int(result[1]),'warnings':int(result[2])},'expandedAudit':{'errors':audit['summary'].get('error',0),'reviewObservations':audit['summary'].get('review',0),'sourceDistributionObservations':audit['summary'].get('quality',0)},'summary':{**audit['checks']['actualCounts'],'totalExplains':audit['checks']['lessonStepTypes']['explain'],'teachingModes':dict(collections.Counter(v['teachingMode'] for v in c['vocab'])),'gradedReaders':len(r['readers']),'readerLines':sum(len(x['lines']) for x in r['readers']),'deprecationRecords':len(c['deprecatedForms'])},'limits':['Bounded structural/schema and targeted regression checks; not complete language or translation validation.','Source/provenance/permission declarations are not authenticated by schemas.','No site deployment, model training or operational enforcement is included.','Historical training/eval freeze remains v13.1.']}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--write-validation',action='store_true');ap.add_argument('--out');args=ap.parse_args()
 for data,sch in [('auma-canon-v17.json','auma-canon-v17.schema.json'),('auma-readers-v2.json','auma-readers-v2.schema.json')]:
  errors=validate(load('v17.0/'+data),load('v17.0/'+sch));assert not errors,errors
 with tempfile.TemporaryDirectory(prefix='auma-v17-check-') as tmp:
  out=pathlib.Path(args.out or tmp);out.mkdir(parents=True,exist_ok=True)
  subprocess.run([sys.executable,str(ROOT/'tools/extendedAudit.py'),'--out',str(out)],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
  audit=json.loads((out/'audit.json').read_text());assert audit['summary'].get('error',0)==0,audit['findings']
  lint=subprocess.run(['bun','tools/aumaCanonLint.ts','v17.0/auma-canon-v17.json','--verbose'],cwd=ROOT,check=True,capture_output=True,text=True).stdout
  historical=subprocess.run(['bun','tools/aumaCanonLint.ts','v16.0/auma-canon-v16.json','--verbose'],cwd=ROOT,check=True,capture_output=True,text=True).stdout
  current=snapshot(audit,lint);p=ROOT/'v17.0/auma-v17-validation.json'
  if args.write_validation:p.write_text(json.dumps(current,ensure_ascii=False,indent=2)+'\n')
  else:assert load('v17.0/auma-v17-validation.json')==current,'Validation snapshot stale; run --write-validation'
  if args.out:
   (out/'upstream-v17-lint.txt').write_text(lint);(out/'upstream-v16-lint.txt').write_text(historical)
  print(json.dumps(current,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
