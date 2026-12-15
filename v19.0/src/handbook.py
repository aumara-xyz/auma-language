"""Readable editions from the canonical edition. No extra dependencies, tracking or runtime."""
from html import escape


def field(s):
    return escape(str(s),quote=False).replace('|','&#124;').replace('\n','<br>')

def book(c,readers):
    p=c['practice_v19']
    v={x['token']:x for x in c['vocab']}
    pages={}
    points={x['day']:x for x in p['dialogues']['scenes']}
    previews={(x['day'],x['index']):x['glosses'] for x in p['previews']}
    out=['# Auma • Read with a partner','','V19. Start after the last card for the day shown. Read one line and cover the English. Take turns retelling what happened. Ask what each speaker knew and what they assumed.','']
    for r in readers['readers']:
        out += ['## Day %s · %s'%(r['maxDay'],r['titleEn']),'','**'+r['title']+'**','',r['intro'],'']
        if r['v18Additions']:
            out += ['New in v19 '+', '.join('`'+t+'`' for t in r['v18Additions'])+'.','']
        out+=['| Auma | English |','| --- | --- |']
        out += ['| '+field(line['a'])+' | '+field(line['e'])+' |' for line in r['lines']]
        out+=['','**Try it**  '+r['followUp']['prompt'],'','<details><summary>Listen for</summary>','',r['followUp']['listenFor'],'','</details>','']
    pages['READERS.md']='\n'.join(out)
    for week in range(1,13):
        ds=range(7*week-6,7*week+1)
        out=['# Auma • Week '+str(week),'','V19 · [Course](../README.md) · [First conversation](../FIRST-CONVERSATION.md) · [Partner practice](../SPEAK.md)','',
             '° marks a word adopted from v18. Cover the English before reading the example. Try replacing one detail, then check what your partner understood. Take breaks between sets.','']
        for d in ds:
            j=c['journey'][d-1]
            out+=['## Day %s · %s'%(d,j['title']),'',j['subtitle'],'']
            batches=p['batches'][str(d)]
            starts={k:i+1 for i,(k,_) in enumerate(batches)}
            if d==82:out+=['**Optional strong language.** For arithmetic alone, begin with Mathematics and skip the vocabulary questions about insults.','']
            for index,s in enumerate(c['lessons'][str(d)]):
                if index in starts and len(starts)>1:
                    out+=['### Set %s of %s'%(starts[index],len(starts)),'']
                if s['type']=='explain':
                    out+=['**'+field(s['title'])+'**','',field(s['content']),'']
                    if (d,index) in previews:
                        out+=['_Preview. No recall expected yet._','', ' · '.join('`'+t+'` '+field(g) for t,g in previews[d,index].items()),'']
                    if s.get('aumaText'):
                        out+=[field(s['aumaText']),'',field(s['englishText']),'']
                elif s['type']=='word':
                    t=s['word']
                    mark='°' if v[t]['v18Status']=='candidate' else ''
                    if index==0 or index in starts or c['lessons'][str(d)][index-1]['type']!='word':
                        out+=['| Auma | Sound guide | Meaning | In context |','| --- | --- | --- | --- |']
                    out+=['| **%s**%s | %s | %s | %s<br>%s |'%(t,mark,field(s['pronunciation']),field(s['translation']),field(s['sentence']),field(s['sentenceTranslation']))]
                    if index+1 in starts or index+1==len(c['lessons'][str(d)]) or c['lessons'][str(d)][index+1]['type']!='word':
                        out.append('')
                else:
                    out+=['**'+field(s['question'])+'**','']
                    out+=['- '+chr(65+i)+'. '+field(o) for i,o in enumerate(s['options'])]
                    out+=['','<details><summary>Check your answer</summary>','', '**'+chr(65+s['correctIndex'])+'. '+field(s['options'][s['correctIndex']])+'**  '+field(s['explanation']),'','</details>','']
            a=p['partnerDays'][d-1]
            out+=['### Practice together · '+field(a['title']),'',field(a['task']),'',
                  '<details><summary>One possible turn</summary>','',
                  '`'+a['model']+'`  '+field(a['english']),'','</details>','',
                  '**Switch roles**  '+field(a['swap']),'','**Listen for meaning**  '+field(a['listenFor']),'']
            if d in points:
                scene=points[d]
                out+=['### Take the other part','',scene['setup'],'']
                if scene.get('glosses'):
                    out+=[' · '.join('`'+t+'` '+field(g) for t,g in scene['glosses'].items()),'']
                out+=['**'+t['speaker']+'**  '+t['auma']+'<br>' for t in scene['turns']]
                out+=['',scene['challenge']['prompt'],'','<details><summary>Possible replies</summary>','',
                      ' · '.join(scene['challenge']['answers']),'',scene['challenge']['why'],'','</details>','']
            if d in {x['maxDay'] for x in readers['readers']}:
                out+=['[Read the Day %s story with a partner](../READERS.md).'%d,'']
            if d>1:
                out+=['**Return to an earlier word**','']
                for action,label in [('recognize','Say what it means'),('recall','Cover the word and recall it from the gloss'),('transfer','Use it in another situation')]:
                    items=p['sample'][str(d)][action]
                    if items:
                        cues=[v[t]['translation'] if action=='recall' else '`'+t+'`' for t in items]
                        out+=['- '+label+' — '+' · '.join(cues)]
                        if action=='recall':
                            out+=['','<details><summary>One possible set</summary>','',' · '.join(items),'','</details>','']
                out.append('')
        if week<12:out+=['[Continue to Week %d](week-%02d.md)'%(week+1,week+1),'']
        pages['course/week-%02d.md'%week]='\n'.join(out)
    out=['# Auma · Dictionary 19','','1,086 registered entries. ° marks vocabulary adopted from the v18 proposal. A dash in the Day column means reference only. Use [the meaning guide](SENSES.md) for overlapping senses and [the sound guide](SPEECH.md) for pronunciation.','']
    for letter in sorted({t[0] for t in v}):
        out+=['## '+(letter.upper() if letter!='-' else 'Endings'),'','| Form | Sound guide | Meaning | Day |','| --- | --- | --- | --- |']
        for t in sorted(t for t in v if t[0]==letter):
            x=v[t]
            out+=['| **%s**%s | %s | %s | %s |'%(t,'°' if x['v18Status']=='candidate' else '',field(x['pronunciation']),field(x['translation']),x['introducedDay'] or '—')]
        out.append('')
    pages['DICTIONARY.md']='\n'.join(out)
    return pages
