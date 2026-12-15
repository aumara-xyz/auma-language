"""Offline reference for human and Auma teachers. Exact lookup, no model or external calls."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parents[1]
RAW=(HERE/'auma-canon-v19.json').read_bytes()
SHA=hashlib.sha256(RAW).hexdigest()
C=json.loads(RAW)
P=C['practice_v19']
V={x['token']:x for x in C['vocab']}
CASES={g['id']:g for g in C['grammarReference_v19']['cases']}
REVERSE={a['key']:a for a in P['senses']['reverseLookup']}

def info(t):
    x=V[t]
    return dict(token=t,gloss=x['translation'],cue=x['pronunciation'],
                sourceStatus=x['v18Status'],canonStatus=x['canonStatus'],protected=x['protectedCore'] or x['sacredCore'],
                lesson=x['introducedDay'],mode=x['teachingMode'])

def lookup(direction, query):
    # Deliberately do not strip punctuation, hyphens, accents or spaces inside a token.
    q=' '.join(query.strip().lower().split())
    result={'edition':C['version'],'status':'unresolved','action':'Ask for the complete sentence. Do not invent or automatically accept a new form.'}
    if direction=='english':
        if q in REVERSE:
            x=REVERSE[q]
            result.update(status='clarify',action=x['prompt'],choices=[info(t) for t in x['tokens']])
        else:
            hits=[info(t) for t,x in V.items() if q and q in [part.split(' (',1)[0].strip() for part in x['translation'].lower().split(' / ')]]
            if hits:
                result.update(status='gloss-match',action='Check the sense and context before translating.',choices=hits)
    elif direction=='auma':
        if q in V:
            result.update(status='entry',action='Use the whole registered form first.',entry=info(q))
        hits=[g for g in CASES.values() if g['auma'].lower()==q]
        if hits:
            result.update(status=hits[0]['verdict'],action=hits[0]['reason'],cases=hits)
            result['models']=[CASES[k] for g in hits for k in g.get('use',[])]
        if q in V:
            result['guidance']=[x['guide'] for x in P['senses']['groups'] if q in x['tokens']]
    else: raise ValueError('Choose auma or english')
    return result

def review(day, strong=False):
    if not 1<=day<=105: raise ValueError('Use days 1 through 105')
    out=[]
    for t,act in P['reviews'][str(day)]:
        d,i=P['firstCard'][t]
        if d==82 and i<10 and not strong: continue
        s=C['lessons'][str(d)][i]
        prompt=s['translation'] if act=='recall' else t
        if act=='transfer':
            prompt='Use '+t+' in a different situation.'
        out.append(dict(task=act,dayLearned=d,prompt=prompt,entry=info(t),example=s['sentence'],meaning=s['sentenceTranslation']))
    return out

def lesson(day, strong=False):
    """Return public teaching material. Preserve source indices across optional sections."""
    if type(day) is not int or not 1<=day<=84:
        raise ValueError("Use a lesson day from 1 through 84")
    manifest=json.loads((HERE.parent/'CURRENT.json').read_bytes())
    if manifest['canonVersion']!=C['version'] or manifest['canonSha256']!=SHA:
        raise ValueError("Edition mismatch. Check the selected canon before teaching.")
    key=str(day)
    optional=set(range(10))|{16,19,20} if day==82 and not strong else set()
    sets=[]
    for start,end in P['batches'][key]:
        steps=[{'source':f'/lessons/{key}/{i}', 'step':C['lessons'][key][i]}
               for i in range(start,end) if i not in optional]
        if steps: sets.append(steps)
    packet=dict(edition=C['version'],canonSha256=SHA,record=f'day-{day:02d}',
        day=day,title='Mathematics' if optional else C['journey'][day-1]['title'],
        sets=sets,previews=[x for x in P['previews'] if x['day']==day and x['index'] not in optional],
        partner=P['partnerDays'][day-1],partnerSource=f'/practice_v19/partnerDays/{day-1}',
        scenes=[s for s in P['dialogues']['scenes'] if s['day']==day],
        review=P['sample'][key],guidance={k:P['instructions'][k] for k in
            ('recognize','recall','transfer','assessment')},
        scope='Public teaching reference. Offer the prompt first. Wait for an attempt before showing a model. Ask about unclear meaning. This record grants no authority to act.')
    return deepcopy(packet)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--english')
    group.add_argument('--auma')
    group.add_argument('--lesson',type=int,choices=range(1,85),metavar='DAY',help='Export one public teaching record (1–84).')
    group.add_argument('--review',type=int,help='1–105. Press Return to check each model.')
    parser.add_argument('--include-strong-language',action='store_true')
    args=parser.parse_args()
    if args.lesson is not None:
        print(json.dumps(lesson(args.lesson,args.include_strong_language),indent=2,ensure_ascii=False))
    elif args.review is not None:
        print('Auma v19. Try a response aloud. A model is one possible answer. Type q to finish.')
        for item in review(args.review,args.include_strong_language):
            if input(item['task']+' · '+item['prompt']+'  ').strip().lower()=='q':break
            x=item['entry']
            print(x['token'],x['cue'],'·',x['gloss'],'·',item['example'],'·',item['meaning'],'·',x['canonStatus'])
    else:
        mode='english' if args.english is not None else 'auma'
        print(json.dumps(lookup(mode,getattr(args,mode)),indent=2,ensure_ascii=False))
