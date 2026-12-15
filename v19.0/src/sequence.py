"""The v19 teaching order. Steps travel with stable references to their source."""
from collections import Counter
from copy import deepcopy

# Earlier only. Keep review days clear of new cards. New material comes in groups
# that support a concrete act the speaker might need that day.
EARLY = {
    1:'plisa komprende ripeta kesi',
    5:'neda aida atenda kosa tasa tirsta',
    6:'kemo pasporto hotelo taksi',
    7:'sapa komo konsento espaso',
    8:'ketu',
    9:'pasa fura',
    11:'keno sabe',
    15:'alkolo bulira pikanta asido',
    16:'kosina',
    17:'interfida gemelo',
    20:'kompato kati',
    22:'kampo playa',
    24:'gardi',
    29:'aku akuli itili itali uno-uno weto uno',
    32:'kuarta',
    34:'moneta kompra venda dubi',
    37:'konfidenso sala humi sorio',
    38:'konto karga memoria',
    45:'plasa medi infra suloa',
    46:'tomato resta',
    47:'nulo',
    48:'punta',
    52:'milona eskalti',
    65:'delega audita',
    69:'muro',
}
DAY={t:d for d,group in EARLY.items() for t in group.split()}
EXAMPLES={
    'plisa':('plisa.', 'Please.'),
    'kesi':('kesi!', 'Stop!'),
    'komprende':('mi no komprende.', 'I do not understand.'),
    'aida':('mi neda aida.', 'I need help.'),
    'atenda':('plisa, tu atenda.', 'Please wait.'),
    'kemo':('kemo tu kani?', 'When do you eat?'),
    'pasa':('mi pasa kani.', 'I ate.'),
    'fura':('mi fura kani.', 'I will eat.'),
    'itili':('itili esi flora.', 'These are flowers.'),
    'sorio':('sorio di tu esi bona.', 'Your smile is good.'),
    'kuarta':('kuarta di hori esi des-han minuta.', 'A quarter of an hour is fifteen minutes.'),
    'punta':('mi skrivi punta.', 'I write a dot.'),
    'nulo':('iti esi nulo.', 'This is a null value.'),
}
# These practice notes accompany the new cards, immediately before the partner task.
BRIDGES={
    1: ('Keep control of the conversation','If a word goes by too fast, say you did not understand and ask for it again. If your partner says kesi, stop.',
        'mi no komprende. ripeta, plisa. · kesi!', 'I don’t understand. Repeat, please. · Stop!'),
    5: ('Want, need or decline','Ask an open question with kosa. The answer fills the place of the missing thing. Leave ka for a yes/no question.',
        'kosa tu voli? · mi voli akwa. · mi no voli akwa. · mi neda aida.', 'What do you want? · I want water. · I don’t want water. · I need help.'),
    6: ('Set a time','Kemo asks when. Plan a trip and choose a day for it. Try changing only the day.',
        'kemo tu voli taksi? · mi voli taksi doma.', 'When do you want a taxi? · I want a taxi tomorrow.'),
    7: ('Room to answer','Ask who someone is or how they feel. An introduction or greeting says nothing about consent. Let the person set a boundary.',
        'sapa esi tu? · komo tu senti? · mi respeta espaso di tu.', 'Who are you? · How do you feel? · I respect your personal space.'),
    8: ('Ask for a destination','Ketu asks where. Change the place while leaving the question alone.',
        'ketu tu anda? · mi anda a merkato.', 'Where are you walking? · I’m walking to the market.'),
    9: ('Then, now, later','Pasa places the action in the past. Fura places it in the future. A time word can locate the event without either marker.',
        'mi pasa kani. · mi kani nau. · mi fura kani. · doma mi kani.', 'I ate. · I eat now. · I will eat. · I eat tomorrow.'),
    11: ('Do you need an explanation or a repeat?','Keno asks why. Porke introduces the reason. Separate an unknown answer from a question you did not understand.',
         'keno tu esi trisa? · mi esi trisa porke mi esi lasa. · mi no sabe. · mi no komprende.',
         'Why are you sad? · I am sad because I am tired. · I don’t know. · I don’t understand.'),
}
SUBTITLES={
    1:'Greet someone. Ask them to repeat. Know how to stop.',
    5:'Offer food or water, ask for help and decline a choice.',
    6:'Set a day for a trip and ask when to meet.',
    7:'Meet someone, ask how they feel and respect their space.',
    9:'Place events in the past, present or future.',
    11:'Give a reason and tell a partner when you don’t know.',
    29:'Bring together six earlier questions and add quantity.',
    83:'Review familiar forms and learn the last short sets of cards.',
}

def entry(source,aid):
    x=deepcopy(source)
    x['v18Status']=x['canonStatus']
    x['v18ContentStatus']=x.get('contentStatus')
    x['v18Day']=x.get('introducedDay')
    x['canonStatus']='canon'
    x['contentStatus']='locked-v19'
    if x['token'] in DAY:
        x['introducedDay']=DAY[x['token']]
    x['pronunciation']=aid(x['token'])
    return x

def move(c,migration,scaffolds,edits):
    lessons=c['lessons']
    loc={}
    pending={}
    for d,steps in lessons.items():
        keep=[]
        for j,s in enumerate(steps):
            t=s.get('word')
            if t in DAY:
                if DAY[t]>=int(d) or t in pending:raise ValueError('Bad relocation '+t)
                pending[t]=(d,j,s)
            else:
                loc[d,j]=[int(d),len(keep)]
                keep.append(s)
        lessons[d]=keep
    for day,group in EARLY.items():
        steps=lessons[str(day)]
        for t in group.split():
            d,j,s=pending[t]
            loc[d,j]=[day,len(steps)]
            if t in EXAMPLES:s['sentence'],s['sentenceTranslation']=EXAMPLES[t]
            steps.append(s)
        if day in BRIDGES:
            title,content,au,en=BRIDGES[day]
            steps.append(dict(type='explain',title=title,content=content,aumaText=au,englishText=en))
    for row in scaffolds:
        d=row['day']
        row['index']=loc[str(d),row['index']][1]
        row['glosses']={t:g for t,g in row['glosses'].items() if t not in DAY}
    scaffolds[:]=[r for r in scaffolds if r['glosses']]
    mapping={d:[loc[d,j] for j in ix] for d,ix in migration.items()}
    for row in c['journey']:
        d=row['dayNumber']
        row['wordCount']=sum(x['type']=='word' for x in lessons[str(d)])
        if d in SUBTITLES:row['subtitle']=SUBTITLES[d]
    def revise(d,i,**changes):
        new,j=mapping[str(d)][i]
        step=lessons[str(new)][j]
        if step['type']!='explain':raise ValueError((d,i))
        step.update(changes)
        edits.setdefault((d,i),[]).append('Align instruction with the new teaching order')
    revise(7,4,content='Use noma di mi esi and a chosen name. Ask about a guessed name with ka. To ask openly use kosa, the word for what.',
           aumaText='noma di mi esi Nami · ka noma di tu esi Nami? · kosa esi noma di tu?',
           englishText='My name is Nami. · Is your name Nami? · What is your name?')
    revise(11,7,content='Give a statement, add porke and give its reason. Try a different reason. At the end of today you can ask for a reason, too.')
    revise(29,0,content='Recall who, what, where, when, why and how. Today add how much or how many. Put each question to a partner. Listen for the difference between asking when and joining two events.')
    revise(58,10,content='Use a time word or give the time explicitly with pasa or fura. For an event just past use te. For one about to happen use ven.',
           aumaText='yesta mi kani · mi pasa kani · mi te kani · mi ven kani · mi fura kani',
           englishText='Yesterday I ate. · I ate. · I just ate. · I am about to eat. · I will eat.')
    revise(83,0,content='Start with a familiar form and give an example. A few new forms follow each review. Stop between sets and try a brief exchange from memory.')
    revise(84,26,content='You have reached Day 84. Across 1,086 entries, 984 have cards, 26 are patterns and 76 are for recognition. The 985 card appearances include a second visit to malu. Try an exchange with a friend. Remember the moment something was unclear. Which question helped?')
    batches={}
    for day,steps in lessons.items():
        indexes=[i for i,s in enumerate(steps) if s['type']=='word']
        if len(indexes)>16: raise ValueError(('Heavy day',day,len(indexes)))
        if len(indexes)>8:
            split=indexes[(len(indexes)+1)//2]
            batches[day]=[[0,split],[split,len(steps)]]
        else:batches[day]=[[0,len(steps)]]
    return mapping,batches

def sample(p,v):
    seen=Counter()
    daily={}
    for d,items in p['reviews'].items():
        daily[d]={}
        for act in ('recognize','recall','transfer'):
            pool=[t for t,a in items if a==act and not (v[t]['introducedDay']==82 and p['firstCard'][t][1]<10)]
            picked=sorted(pool,key=lambda t:(seen[t],v[t]['v18Status']!='candidate'))[:3]
            daily[d][act]=picked
            seen.update(picked)
    return daily
