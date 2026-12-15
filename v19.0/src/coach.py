"""Offline reference for human and Auma teachers. Exact lookup, no model or external calls."""
import argparse
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parents[1]
C=json.loads((HERE/'auma-canon-v19.json').read_bytes())
P=C['practice_v19']
V={x['token']:x for x in C['vocab']}
CASES={g['id']:g for g in C['grammarReference_v19']['cases']}
REVERSE={a['key']:a for a in P['senses']['reverseLookup']}

def info(t):
    x=V[t]
    return dict(token=t,gloss=x['translation'],cue=x['pronunciation'],
                sourceStatus=x['canonStatus'],protected=x['protectedCore'] or x['sacredCore'],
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

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--english')
    group.add_argument('--auma')
    group.add_argument('--review',type=int,help='1–105. Press Return to check each model.')
    parser.add_argument('--include-strong-language',action='store_true')
    args=parser.parse_args()
    if args.review is not None:
        print('Auma v19 candidate. Try a response aloud. A model is one possible answer. Type q to finish.')
        for item in review(args.review,args.include_strong_language):
            if input(item['task']+' · '+item['prompt']+'  ').strip().lower()=='q':break
            x=item['entry']
            print(x['token'],x['cue'],'·',x['gloss'],'·',item['example'],'·',item['meaning'],'·',x['sourceStatus'])
    else:
        mode='english' if args.english is not None else 'auma'
        print(json.dumps(lookup(mode,getattr(args,mode)),indent=2,ensure_ascii=False))
