"""Build the locked v19 edition from pinned sources. No historical edits."""
import argparse
import copy
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys

from handbook import book
from sequence import DAY, BRIDGES, entry, move, sample
from partners import partners
from transfer import QUESTIONS, SUBTITLES
from first_week import edit
from practice import practice, quick_sheet
from speech import aid, CANON, SHA, quiz_pairs

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parent
sys.path.insert(0,str(ROOT/'tools'))
from schema_check import validate

def read(name):
    return json.loads((HERE/name).read_bytes())

def require(ok,info):
    if not ok:
        raise ValueError(info)

def dump(value):
    return json.dumps(value,ensure_ascii=False,indent=1)+'\n'

def sha(data):
    return hashlib.sha256(data.encode('utf8')).hexdigest()

def schema():
    s=read('../v18.0/auma-canon-v18.schema.json')
    s['title']='Auma v19 canonical release'
    s['properties']['version']['const']='canon-v19'
    meta=s['properties']['releaseMetadata']['properties']
    for k,val in [('status','locked'),('version','19.0'),('schema','auma-canon-v19.schema.json'),('grammarReference','grammarReference_v19'),('inherits','grammarReference_v17')]:
        meta[k]={'const':val}
    s['properties']['contentStatus']={'const':'locked-v19'}
    for k,keys in [('grammarReference_v19',['rules','cases','openIssueCoverage']),
                   ('practice_v19',['support','firstCard','reviews','dialogues','grammarCases','senses']),
                   ('v19ChangeLog',['date','status','base','changes'])]:
        s['properties'][k]={'type':'object','required':keys}
        s['required'].append(k)
    s['properties']['vocab']['minItems']=1086
    s['properties']['vocab']['maxItems']=1086
    item=s['properties']['vocab']['items']
    item['properties']['canonStatus']={'const':'canon'}
    item['properties']['contentStatus']={'const':'locked-v19'}
    item['required']+=['canonStatus','contentStatus','v18Day','v18Status']
    s['properties']['practice_v19']['required']+=['partnerDays','sample','batches']
    return s

# This is a small licensed construction inventory, not a general morphological parser.
DIGITS='nula un du tri fo han sisa seti soka suna'.split()
def count_form(n):
    if type(n) is not int or not 0<=n<=100:
        raise ValueError('Outside the 0–100 practice range')
    if n==100: return 'sento'
    if n<10: return DIGITS[n]
    a,b=divmod(n,10)
    return (DIGITS[a]+'-' if a>1 else '')+'des'+('-'+DIGITS[b] if b else '')

NUMBERS={count_form(i):i for i in range(101)}
PASSIVES={t+'-iva' for t in ['kani','skrivi','lava','koka','dona']}
# Explicit, source-indexed English quiz answers. No guessing from overlap with Auma.
EN={(6,12),(14,9),(58,17),(63,2),(63,8),(70,6),(73,20),(76,14),(77,2),(77,6),
    (82,20),(83,20),(84,2),(84,4),(84,5),(84,7),(84,15),(84,16),(84,17),(84,18),(84,22)}
def words(text):
    require(not any(ch.isalpha() and not ch.isascii() for ch in text),'Unexpected letters in teaching example')
    return re.findall('[a-z]+(?:-[a-z]+)*',re.sub(r'\b(?:Nami|Kano|[AB]:)\b',' ',text).lower())
def terms(text,v,day):
    # Within early lessons Auma is the proper name only. The lexical gloss waits until day 50.
    for t in words(re.sub(r'(?m)(?:^|\s)[AB]:\s*',' ',text)):
        if t=='auma' and day<50: continue
        if t in v: yield t
        elif t in NUMBERS: yield from t.split('-')
        elif t in PASSIVES:
            yield t[:-4]
            yield '-iva'
        else: raise ValueError('Unregistered form on day %s %s in %s'%(day,t,text[:100]))

def surfaces(s,key):
    if s['type']=='word':
        yield s.get('sentence','')
    elif s['type']=='quiz':
        if key not in EN: yield s['options'][s['correctIndex']]
    elif key!=(1,1): # alphabet drill
        yield s.get('aumaText','')

def produce():
    c=copy.deepcopy(CANON)
    v={x['token']:x for x in c['vocab']}
    lessons=c['lessons']
    reasons={}
    def change(d,i,why,**fields):
        s=lessons[str(d)][i]
        if any(s.get(k)!=value for k,value in fields.items()):
            s.update(fields)
            reasons.setdefault((d,i),[]).append(why)
    edit(change)
    for row in read('src/lesson_repairs.json'):
        d,i=row['day'],row['index']
        require(lessons[str(d)][i]==row['before'],('Patch drift',d,i))
        require(row['after']['type']==row['before']['type'],'Step kind changed')
        require(row['after'].get('word')==row['before'].get('word'),'Card identity changed')
        lessons[str(d)][i]=copy.deepcopy(row['after'])
        reasons.setdefault((d,i),[]).append(row['reason'])
    change(9,14,'Make the listener role explicit',question='How do you say “we are already in the park” to someone outside that group?')
    change(28,9,'Name the audience before switching inclusive and exclusive we',
           content='You are telling a friend about your day. You went to the market with your mother. Your friend joined you in the evening. When does your listener become part of the group?',
           aumaText=lessons['28'][9]['aumaText'].replace('we kani fruta e we beva suko','mili kani fruta e mili beva suko'),
           englishText=lessons['28'][9]['englishText'].replace('We eat fruit and we drink juice.', 'My mother and I eat fruit and drink juice.').replace('We sing and we dance at home.', 'You and I sing and dance at home.'))
    change(34,4,'Keep embedded questions for later review',sentence='mi sabe ke tu esi en tomo',sentenceTranslation='I know that you are at home.')
    change(42,1,'Distinguish an inspired person from the arrival of spring',
           aumaText=lessons['42'][1]['aumaText'].replace('verino esi inspira','verino beni'),
           englishText=lessons['42'][1]['englishText'].replace('spring is near','spring is coming'))
    change(53,10,'Match obligations and recommendations across both languages',
           content='Listen for a recommendation followed by an obligation. Which word makes the second one stronger?',
           aumaText='mi ama natura. porekzemplo, mi ama arbo. we devri respeta arbo. konklusio, we debe respeta natura.',
           englishText='I love nature. For example, I love trees. We should respect trees. In conclusion, we must respect nature.')
    change(56,3,'Give each independent assertion its own source marker',
           aumaText=lessons['56'][3]['aumaText'].replace('ami di mi kanta e sina di ta dansa','ami di mi kanta. nuna, sina di ta dansa'),
           englishText=lessons['56'][3]['englishText'].replace('I see my friend singing and their child dancing.', 'I see my friend singing. I see their child dancing.'))
    change(10,13,'Clarify listener inclusion',question='Which sentence says “we read in the evening” and includes your listener?')
    change(35,1,'Distinguish a personal prediction from claiming knowledge or prescribing a remedy',
           aumaText='A: salama! komo tu senti hodi?\nB: mi senti tipo lasa. mi no domi bona en noka.\nA: keno tu no pude domi?\nB: mi pensa tro.\nA: ka tu voli parla?\nB: ya. gratao, ami.',
           englishText='A: Hello! How do you feel today?\nB: I feel sort of tired. I did not sleep well at night.\nA: Why could you not sleep?\nB: I think too much.\nA: Do you want to talk?\nB: Yes. Thank you, friend.')
    change(44,5,'Use a location and keep good distinct from beautiful',question='Which sentence says the forest on the island is good?',
           options=['boski en isla esi bona','boski en isla esi pika','boski en isla no esi bona'],correctIndex=0,
           explanation='Boski en isla identifies the forest on the island. Bona means good.')
    change(44,10,'Use visible traits for two comparisons',
           content='Imagine a coral and a rock. Which one is redder? Then find the smallest animal in the story.',
           aumaText='korali esi plu roja ke petra en mara · maripi esi maks pika en boski · mi senti inspira kwando mi esi en isla',
           englishText='Coral is redder than rock in the sea. · The butterfly is the smallest in the forest. · I feel inspired when I am on the island.')
    change(35,0,'Practice instead of mastery',content='Ask someone when they can meet. Change the time, then change the person. Can your partner tell you who is meeting and when? If a detail is unclear, ask about that one detail.')
    change(47,12,'Test meaning without rejecting an alternative position for never',
           question='Which sentence places the word for “never” immediately after the speaker and means “I never eat without salt”?',
           options=['mi nokemo kani sen salo','mi neva kani kon salo','mi no kani sen salo'],
           correctIndex=0,explanation='Nokemo means never. Sen is without. Neva also means never, but kon changes without to with.')
    change(83,0,'Offer short separate studies',title='A few words at a time',content='This day groups 36 cards. Pick one area first. Pause after a short set, put the words away and try one new sentence before continuing. Keep the reference lists nearby.')
    change(84,0,'Treat the end as a conversation checkpoint',title='The conversation checkpoint')
    change(84,1,'Name the scope of this assessment',title='A 22-question practice check')
    # Avoid circular examples. A learner should never need the next word to learn this one.
    examples={
        'anda':('mi anda','I walk.'),
        'sema':('sema esi pika','The seed is small.'),
        'hiro':('mi esi hiro','I am here.'),
        'mente':('mente di mi esi kalma','My mind is calm.'),
        'sirkulo':('vita esi sirkulo','Life is a cycle.'),
        'rika':('lingwa di we esi rika','Our language is rich.'),
        'mi':('mi','I'), 'tu':('tu','you'), 'ta':('ta','that person'),
        'muro':('muro esi alta','The wall is tall.'),
        'plasa':('we anda a plasa','We go to the square.'),
        'resta':('mi kani en resta','I eat in a restaurant.'),
        'suloa':('suloa esi seka','The floor is dry.'),
        'senta':('senta di vila','The center of the village.'),
        'infra':('libro esi infra tablo','The book is under the table.'),
        'mesia':('mi labori en mesia','I work in media.'),
        'nulo':('iti esi nulo','This is a null value.'),
        'prosa':('prosa esi lenta','The process is slow.'),
        'eskalti':('mi eskalti problemo','I escalate the problem.'),
        'aborti':('mi aborti prosa','I cancel the process.'),
        'delega':('mi delega labori a tu','I assign the job to you.'),
        'audita':('mi audita projekto','I review the project.'),
    }
    for t,x in v.items():
        x['pronunciation']=aid(t)
    for day,steps in lessons.items():
        for i,s in enumerate(steps):
            if s['type']!='word': continue
            d=int(day)
            t=s['word']
            x=v[t]
            change(d,i,'Align the card with the lexical entry',pronunciation=x['pronunciation'],translation=x['translation'])
            if t.startswith('mensa-') and not s.get('sentence'):
                examples[t]=('iti esi '+t,'This is '+x['translation']+'.')
            if t in examples:
                a,b=examples[t]
                change(d,i,'Give a usable model without circular prerequisites',sentence=a,sentenceTranslation=b)
            if t=='malu' and d==82:
                change(d,i,'Review the registered meaning without labeling a person',
                       sentence='iti esi malu',sentenceTranslation='This is bad.')
    for day in c['journey']:
        d=day['dayNumber']
        if d in SUBTITLES: day['subtitle']=SUBTITLES[d]
        if d==84: day['title']='The Conversation Checkpoint'
        if d==83: day['title']='Short Studies'
    for d,(prompt,a,b,e,note) in QUESTIONS.items():
        lessons[str(d)].append(dict(type='quiz',question=prompt,options=[a,b,e],correctIndex=0,explanation=note))
    ordered,migration,scaffolds,batches={},{},[],{}
    quiz_no=0
    previous=[]
    for day,steps in lessons.items():
        d=int(day)
        cards={s['word']:i for i,s in enumerate(steps) if s['type']=='word' and v[s['word']]['introducedDay']==d}
        order=[]
        def visit(i,path=()):
            if i in order:return
            require(i not in path,('Card cycle',d,path,i))
            s=steps[i]
            tt=list(dict.fromkeys(t for surface in surfaces(s,(d,i)) for t in terms(surface,v,d)))
            for t in tt:
                intro=v[t].get('introducedDay')
                require(intro and intro<=d,('Missing prerequisite',d,i,t,intro))
            pending=[t for t in tt if t in cards and cards[t]!=i and cards[t] not in order]
            if s['type']=='explain':
                # A preview has its own gloss and is never a recall requirement.
                if pending:
                    require(s.get('englishText'),('Unglossed preview',d,i))
                    scaffolds.append(dict(day=d,index=len(order),glosses={t:v[t]['translation'] for t in pending}))
            else:
                for t in pending: visit(cards[t],path+(i,))
            order.append(i)
        for i in range(len(steps)):visit(i)
        ordered[day]=[steps[i] for i in order]
        migration[day]=[order.index(i) for i in range(len(CANON["lessons"][day]))]
        # Avoid lengthy runs and fixed answer columns without a repeating three-place cycle.
        indexes=[i for i in order if steps[i]['type']=='quiz']
        for i in indexes:
            s=steps[i]
            opts=s['options']
            right=opts[s['correctIndex']]
            target=min((pos for pos in range(3) if previous[-2:]!=[pos,pos]),
                       key=lambda pos:(previous.count(pos)//3,sha('v19/%s/%s/%s'%(d,i,pos))))
            wrong=[opt for a,opt in enumerate(opts) if a!=s['correctIndex']]
            wrong.insert(target,right)
            require(wrong[target]==right,'Quiz changed during key redistribution')
            previous.append(target)
            s.update(options=wrong,correctIndex=target)
            quiz_no+=1
    c['lessons']=ordered
    migration,batches=move(c,migration,scaffolds,reasons)
    c['vocab']=[entry(a,aid) for a in CANON['vocab']]
    c['stats'].update(totalQuizzes=quiz_no,totalSteps=sum(map(len,ordered.values())))
    c['version']='canon-v19'
    c['contentStatus']='locked-v19'
    c['exportDate']='2026-12-15'
    c['track'].update(contentStatus=c['contentStatus'], sourceVersion=c['version'])
    c['assemblyNote']='Locked v19. All 1,086 entries belong to this edition. SourceVersion and v18 fields preserve history. The 13 teaching decisions apply within their stated bounds. Ask and hold cases remain unresolved. Garden drafts are excluded.'
    c['releaseMetadata']=dict(version='19.0',status='locked',baseGitSha='dfe0f89ae7c6200b424c30a5c167eeeb5b1e29e9',
        schema='auma-canon-v19.schema.json',grammarReference='grammarReference_v19',inherits='grammarReference_v17',
        experimentalProfile='../v17.0/intent-evidence-profile-v0.1.md',publication='Version-level adoption authorized by Peter Viviani. No app migration, fine-tuning, expert consensus or authorization of effects is implied.')
    c['v19ChangeLog']=dict(date=c['exportDate'],status='locked',base=SHA,
        changes=['Clarify grammar and overlapping senses','Repair lessons, align reading aids and reorder dependencies',
                 'Adopt 138 v18 proposals and add 84 partner tasks, earlier repair, distributed practice and community review'])
    grammar=read('grammar.json')
    c['grammarReference_v19']=grammar
    c['practice_v19']=practice(c,read('dialogues.json'),grammar['cases'],read('senses.json'))
    c['practice_v19'].update(previews=scaffolds,batches=batches,readersFile="readers-v3.json")
    c['practice_v19']['partnerDays']=partners()
    c['practice_v19']['sample']=sample(c['practice_v19'],{x['token']:x for x in c['vocab']})
    # Keep the cases in one place in the distributed JSON.
    c['practice_v19']['grammarCases']=[case['id'] for case in grammar['cases']]
    edits=[dict(day=d,old=i,new=migration[str(d)][i],why=why) for (d,i),why in sorted(reasons.items())]
    changes=dict(base=SHA,coordinates='oldToNew[oldDay][oldIndex] gives [newDay,newIndex]. Days start at 1. Step indices start at 0.',movedEarlier=DAY,oldToNew=migration,addedQuizDays=sorted(QUESTIONS),edits=edits,quizKey='Recompute from correctIndex. Never migrate a selection by its button position.',
                 englishQuizKeys=[list(pair) for pair in sorted(EN)])
    return c,changes


def eligible(line, v, d):
    terms_used=set(terms(line,v,d))
    unknown=[t for t in terms_used if not v[t].get('introducedDay') or v[t]['introducedDay']>d]
    require(not unknown,('Too early',d,unknown,line[:80]))
    return terms_used

def equation(s):
    a=words(s['sentence'])
    n=NUMBERS.__getitem__
    if s['word']=='egala':
        require(a[1]=='adita' and a[3]=='egala' and n(a[0])+n(a[2])==n(a[4]),'Bad equality')
        return
    op,x,link,y,z=a
    # "Subtract X from Y" reverses operand order.
    require(op==s['word'] and link=={'adita':'e','subtra':'de','multa':'kon','divida':'kon'}[op],s)
    p,q=n(x),n(y)
    truth={'adita':p+q,'subtra':q-p,'multa':p*q,'divida':p/q}[op]
    require(truth==n(z),('Arithmetic contradiction',a,truth))

def group_keys(v):
    index={}
    for t,x in v.items():
        for part in x['translation'].lower().split(' / '):
            k=part.split(' (',1)[0].strip()
            index.setdefault(k,set()).add(t)
    return {k:sorted(items) for k,items in index.items() if len(items)>1}

def check(c,m):
    issues=validate(c,schema())
    require(not issues,issues[:6])
    for key in ('languageConstitution','grammarReference_v17','pronunciationPolicy','communityEvolutionPolicy',
                'deprecatedForms','grammarFreeze_v15','trainingFreeze','canonPolicyForAumaModel','curriculumPolicy'):
        require(c[key]==CANON[key],'Inherited policy or grammar changed '+key)
    v={x['token']:x for x in c['vocab']}
    require(len(v)==1086,'lost or duplicate entries')
    for a,b in zip(CANON['vocab'],c['vocab']):
        require(entry(a,aid)==b,'Lexical drift '+a['token'])
    p=c['practice_v19']
    require(not quiz_pairs(c['lessons']),'Indistinguishable choices')
    keys=[]
    first={}
    checks=0
    inverse={}
    for day,ix in m['oldToNew'].items():
        require(len(ix)==len(CANON['lessons'][day]),'Incomplete migration')
        for i,(d,j) in enumerate(ix):
            require((d,j) not in inverse and d<=int(day),'Bad relocation')
            inverse[d,j]=(int(day),i)
            before=CANON['lessons'][day][i]
            after=c['lessons'][str(d)][j]
            require(before['type']==after['type'] and before.get('word')==after.get('word'),('Wrong mapping',day,i))
    require(len(inverse)==1602,'Missing v18 steps')
    require(c['stats']['totalSteps']==1602+len(BRIDGES)+len(QUESTIONS),'Unexpected step count')
    for day,steps in c['lessons'].items():
        d=int(day)
        require(c['journey'][d-1]['wordCount']==sum(s['type']=='word' for s in steps)<=16,('Journey count',d))
        require(len(p['batches'][day])<=2,'Too many groups')
        for j,s in enumerate(steps):
            k=inverse.get((d,j),(d,-1))
            if s['type']=='word':
                t=s['word']
                first.setdefault(t,[d,j])
                require(first[t][0]==v[t]['introducedDay'],('First appearance mismatch',t))
                require(all(s[f]==v[t][f] for f in ('translation','pronunciation')),('Card drift',t))
                require(t in words(s.get('sentence','')) and bool(s.get('sentenceTranslation')),('Word absent',t))
                if t in ('adita','subtra','multa','divida','egala'):
                    equation(s)
            if s['type']=='quiz':
                require(type(s['correctIndex']) is int,('Answer index',k))
                keys.append(s['correctIndex'])
                if k not in EN:
                    for option in s['options']:
                        for t in words(option):
                            if t in v and t!='auma' and v[t]['teachingMode']=='card':
                                require(t in first,('Unseen quiz word',k,t))
                if (d,j) not in inverse:
                    require(s['options'][s['correctIndex']]==QUESTIONS[d][1],('Bad key',d))
            for surface in surfaces(s,k):
                tt=eligible(surface,v,d)
                if s['type']!='explain':
                    require(not [t for t in tt if v[t]['teachingMode']=='card' and t not in first],('Out of order',k))
                checks+=1
        for start,stop in p['batches'][day]:
            require(sum(s['type']=='word' for s in steps[start:stop])<=8,'oversized practice group')
    require(all(keys.count(i)==125 for i in range(3)) and max(len(list(g)) for _,g in itertools.groupby(keys))<=2,'Answer column shortcut')
    require(len(keys)==c['stats']['totalQuizzes'] and c['stats']['totalSteps']==sum(map(len,c['lessons'].values())),'Stats drift')
    require(first==p['firstCard'] and len(first)==984,'Card loss')
    expected=sorted((d+offset,t,act) for t,(d,j) in first.items() for offset,act in [(1,'recognize'),(7,'recall'),(21,'transfer')])
    require(expected==sorted((int(day),t,action) for day,items in p['reviews'].items() for t,action in items),'Missing review')
    require(set(first)=={t for t,b in v.items() if b['teachingMode']=='card'},'Mode drift')
    grammar=c['grammarReference_v19']
    ids={x['id'] for x in grammar['cases']}
    rules={x['id'] for x in grammar['rules']}
    require(len(ids)==len(grammar['cases']) and set(p['grammarCases'])==ids,'Gram IDs')
    for row in grammar['cases']:
        require(row['rule'] in rules and row['verdict'] in {'model','also-valid','repair','ask','hold'},row)
        for name in ['use','responses','equivalent','sameEvent']:
            targets=row.get(name,[])
            if isinstance(targets,str):targets=[targets]
            require(set(targets)<=ids,('Reference',row['id'],targets))
        eligible(row['auma'],v,row['day'])
    senses=p['senses']
    reverse={a['key']:sorted(a['tokens']) for a in senses['reverseLookup']}
    require(group_keys(v)==reverse,('Reverse lookup drift',sorted(set(group_keys(v))^set(reverse))[:5]))
    for group in senses['groups']:
        d=group['reviewAfterDay']
        require(all(v[t]['introducedDay']<=d for t in group['tokens']),group['id'])
        for a in group['examples']:eligible(a['auma'],v,d)
        ck=group['check']
        count=len(ck['answers'])
        require({'select':count==1,'accept-any':count>=2,'clarify':count==0}[ck['mode']],group['id'])
    for scene in p['dialogues']['scenes']:
        challenge=scene['challenge']
        lines=[a['auma'] for a in scene['turns']]+challenge['answers']+[challenge['contrast']['auma']]
        used=set().union(*(eligible(line,v,scene['day']) for line in lines))
        require({t for t in used if v[t]['v18Status']=='candidate'}==set(scene['v18Additions']),scene['id'])
        require({t for t in used if v[t]['teachingMode']=='recognition'}==set(scene['recognitionTokens']),scene['id'])
        require(challenge['contrast']['auma'] not in challenge['answers'],scene['id'])
    require([r['day'] for r in p['partnerDays']]==list(range(1,85)), 'Partner coverage')
    for row in p['partnerDays']:eligible(row['model'],v,row['day'])
    for row in p['support']:
        eligible(row['auma'],v,row['independentAfterDay'])
        require([x['token'] for x in row['gloss']]==list(dict.fromkeys(words(row['auma']))),row['goal'])
    readers=read('readers-v3.json')['readers']
    require(len({r['id'] for r in readers})==len(readers)==8,'Reader identity issue')
    for r in readers:
        used=set()
        for line in [r['title']]+[a['a'] for a in r['lines']]:
            used.update(eligible(line,v,r['maxDay']))
        require({t for t in used if v[t]['v18Status']=='candidate'}==set(r['v18Additions']),r['id'])
    return checks

def outputs():
    c,m=produce()
    checks=check(c,m)
    files={'auma-canon-v19.json':dump(c),'auma-canon-v19.schema.json':dump(schema()),
           'migration.json':dump(m),'FIRST-CONVERSATION.md':quick_sheet(c['practice_v19']['support'])}
    files.update(book(c,read("readers-v3.json")))
    report=dict(status='locked',v18=SHA,v19=sha(files['auma-canon-v19.json']),
                lessons=84,steps=c['stats']['totalSteps'],vocabulary=len(c['vocab']),editedOldSteps=len(m['edits']),
                reindexedSteps=sum([int(day),i]!=coord for day,ix in m['oldToNew'].items() for i,coord in enumerate(ix)),
                movedToEarlierDays=len(DAY),maxCards=max(x["wordCount"] for x in c["journey"]),partnerTasks=84,teachingSurfaces=checks,cards=c['stats']['totalWordCards'],distinctCards=len(c['practice_v19']['firstCard']),
                quizzes=c['stats']['totalQuizzes'],additionalQuizzes=len(QUESTIONS),
                answerPositions=[sum(s.get('correctIndex')==i for ls in c['lessons'].values() for s in ls) for i in range(3)],
                retrievalPrompts=sum(map(len,c['practice_v19']['reviews'].values())),
                limits='Offline consistency checks. No field data, authorization, deployed compatibility, proficiency, security or cultural certification.')
    files['VALIDATION.json']=dump(report)
    return files

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true',help='compare without writing')
    args=parser.parse_args()
    for filename,text in outputs().items():
        path=HERE/filename
        if args.check:
            require(path.is_file() and path.read_bytes()==text.encode(), 'Stale output '+filename)
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(text.encode())
        print(sha(text),filename)

if __name__=='__main__':
    main()
