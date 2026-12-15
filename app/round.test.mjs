// Run with node --test app/round.test.mjs. Every clock tick and deal is deterministic.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'

const read=name=>readFileSync(new URL(name,import.meta.url),'utf8')
const {vocab}=JSON.parse(read('../v19.0/auma-canon-v19.json'))
const {makeDeck,gameStats,newRound,playRound,recordRound}=Function(
  '"use strict";\n'+read('deck.js')+'\n'+read('round.js')+
  '\nreturn {makeDeck,gameStats,newRound,playRound,recordRound}'
)()
const seeded=seed=>()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/2**32)
const ids=['stroop','nume','stela']
const levels=[0,1,2]
const modes=[false,true]
const start=1000
function deal(id,level=0,timed=false,seed=19,review=null){
  const random=seeded(seed)
  return newRound(makeDeck(vocab,random),id,level,timed,start,random,review)
}
function act(r,action,now,index=null){
  assert.equal(playRound(r,action,index,now),true,action+' in '+r.key)
}
function reject(r,action,now,index=null){
  const before=structuredClone(r)
  assert.equal(playRound(r,action,index,now),false,action+' in '+r.key)
  assert.deepEqual(r,before,'rejected input mutated the round')
}
const correctIndex=q=>q.choices.findIndex(c=>c.label===q.answer)
const pair=(r,p)=>r.cards.flatMap((c,i)=>c.pair===p?[i]:[])

test('all 18 modes deal fresh, reproducible boards and isolated score keys',()=>{
  const keys=new Set()
  for(const id of ids)for(const level of levels)for(const timed of modes){
    const r=deal(id,level,timed)
    assert.deepEqual(r,deal(id,level,timed))
    keys.add(r.key)
    const seconds=(id==='stela'?[60,75,90]:[10,7,5])[level]
    assert.equal(r.limit,timed?seconds*1000:0)
    assert.equal(r.until,timed?start+seconds*1000:null)
    assert.equal(r.items.length,r.memory?4+2*level:10)
    if(id==='nume'){
      const isDigits=s=>/^\d+$/.test(s)
      assert.equal(r.items.filter(q=>isDigits(q.prompt)).length,5)
      for(const q of r.items)assert.ok(q.choices.every(c=>isDigits(c.label)!==isDigits(q.prompt)))
    }
    if(r.memory)for(const [p,item] of r.items.entries()){
      const cards=pair(r,p).map(i=>r.cards[i])
      assert.equal(cards.length,2)
      assert.equal(cards.find(c=>c.lang==='Auma').label,item.word)
      assert.equal(cards.find(c=>c.lang==='English').label,item.meaning)
    }
  }
  assert.equal(keys.size,18)
  for(const id of ['toString','constructor','day-01',null])assert.throws(()=>deal(id))
  for(const level of [-1,3,'1',NaN])assert.throws(()=>deal('nume',level))
})

test('invalid choices, out-of-board flips, ticks and stale commands cannot score',()=>{
  for(const id of ids){
    const r=deal(id,2,true)
    for(const i of [-1,0.25,NaN,Infinity,null,'1',r.memory?r.cards.length:4]){
      reject(r,r.memory?'flip':'choose',start,i)
    }
    for(const action of ['tick','resume','next','restart',r.memory?'choose':'flip'])reject(r,action,start,0)
    assert.equal(recordRound(r,gameStats()),false)
  }
})

test('a paused question and its feedback each retain only their own unused time',()=>{
  for(const id of ['stroop','nume']){
    const r=deal(id,2,true)
    const first=correctIndex(r.items[0])
    act(r,'pause',r.until-1)
    assert.equal(r.saved,1)
    for(const a of ['pause','tick','choose','next'])reject(r,a,20000,first)
    act(r,'resume',30000)
    assert.equal(r.until,30001)
    act(r,'choose',30000,first)
    assert.equal(r.correct,1)
    assert.equal(r.until,31300)
    reject(r,'choose',30001,first)
    act(r,'pause',31000)
    reject(r,'next',45000)
    act(r,'resume',60000)
    assert.equal(r.until,60300)
    reject(r,'tick',60299)
    // A click crossing a feedback boundary must not answer the next prompt.
    act(r,'choose',60300,correctIndex(r.items[1]))
    assert.equal(r.phase,'ask')
    assert.equal(r.history.length,1)
    assert.equal(r.until,65300)
  }
})

test('deadlines take precedence over clicks or pauses, even without an animation frame',()=>{
  for(const id of ['nume','stroop'])for(const offset of [0,1,60000]){
    const r=deal(id,1,true)
    let now=r.until+offset
    act(r,'choose',now,correctIndex(r.items[0]))
    assert.deepEqual(r.history,[{question:r.items[0],choice:undefined,ok:false}])
    act(r,'next',now+10)
    now=r.until+offset
    act(r,'pause',now)
    assert.equal(r.history.length,2)
    assert.equal(r.phase,'feedback')
    assert.ok(r.paused)
    act(r,'resume',now+3000)
    assert.equal(r.until,now+4300)
    while(r.phase!=='done')act(r,'tick',r.until)
    assert.equal(r.history.length,10)
    assert.equal(r.correct,0)
    assert.equal(r.score,0)
    const stats=gameStats()
    assert.equal(recordRound(r,stats),true)
    assert.deepEqual(stats.records[r.key],{rounds:1,best:0,streak:0})
    assert.equal(stats.lumo,0)
    assert.equal(r.personalBest,false)
  }
})

test('untimed feedback waits, misses break streaks, and a review cannot mutate or rescore its source',()=>{
  const r=deal('nume'),stats=gameStats()
  const pattern=[1,1,1,0,1,1,1,1,0,1]
  let now=start
  for(const [i,success] of pattern.entries()){
    assert.equal(r.until,null)
    const right=correctIndex(r.items[i])
    act(r,'choose',++now,success?right:(right+1)%4)
    if(i+1===pattern.length)break
    reject(r,'tick',now+=100000)
    reject(r,'choose',now,right)
    act(r,'next',now)
  }
  assert.deepEqual([r.score,r.correct,r.peak,r.streak],[95,8,4,1])
  assert.equal(recordRound(r,stats),true)
  const original=structuredClone(r)
  const missed=Object.freeze(r.history.filter(h=>!h.ok).map(h=>h.question))
  const retry=deal('nume',0,false,91,missed)
  for(const [i,q] of missed.entries()){
    act(retry,'choose',++now,correctIndex(q))
    if(i===0)act(retry,'next',++now)
  }
  assert.deepEqual([retry.phase,retry.correct,retry.score],['done',2,0])
  assert.equal(recordRound(retry,stats),false)
  assert.equal(stats.lumo,95)
  assert.deepEqual(r,original)
})

test('Stela locks both reveal outcomes, rejects a third tap, and refunds reveal time',()=>{
  for(const timed of modes){
    const r=deal('stela',0,timed)
    const [a,b]=pair(r,0),[c]=pair(r,1)
    act(r,'flip',1100,a)
    reject(r,'flip',1150,a)
    act(r,'flip',1200,c)
    assert.equal(r.until,2450)
    assert.equal(r.moves,1)
    reject(r,'flip',1210,b)
    reject(r,'next',1211)
    act(r,'pause',1400)
    reject(r,'flip',10000,b)
    act(r,'resume',20000)
    assert.equal(r.until,21050)
    act(r,'tick',21050)
    assert.deepEqual(r.open,[])
    assert.equal(r.until,timed?80850:null)
    act(r,'flip',21100,a)
    act(r,'flip',21150,b)
    assert.deepEqual([r.moves,r.correct,r.score,r.until],[2,1,10,21650])
    reject(r,'flip',21649,c)
    act(r,'tick',21650)
    reject(r,'flip',21651,b)
    assert.equal(r.until,timed?81350:null)
    assert.deepEqual(r.open,[])
  }
})

test('Stela expiration with a half-open pair awards only completed matches once',()=>{
  for(const level of levels)for(const action of ['tick','pause','flip']){
    const r=deal('stela',level,true)
    for(const i of pair(r,0))act(r,'flip',start+1,i)
    act(r,'tick',r.until)
    const [a,b]=pair(r,1)
    act(r,'flip',r.until-1,a)
    const end=r.until
    act(r,action,end,b)
    assert.deepEqual([r.phase,r.expired,r.paused,r.correct,r.moves,r.score],['done',true,false,1,1,10])
    reject(r,'flip',end+1,b)
    const stats=gameStats()
    assert.equal(recordRound(r,stats),true)
    assert.equal(recordRound(r,stats),false)
    assert.equal(stats.lumo,10)
  }
})

test('only well-formed saved records survive loading and normalization is independent',()=>{
  const empty={lumo:0,sound:false,records:{}}
  for(const raw of [null,[],true,1,'text',{records:'abc'},undefined])assert.deepEqual(gameStats(raw),empty)
  for(const value of [-1,NaN,Infinity,2.5,{},true,'4',Number.MAX_SAFE_INTEGER+1]){
    assert.deepEqual(gameStats({sound:1,lumo:value,records:{'nume-2-1':{rounds:value}}}),empty)
  }
  const good={rounds:2,best:30,streak:2}
  const raw={lumo:45,sound:true,records:{
    'constructor':good,['__proto__']:good,'nume-1-2':good,'stela-3-0':good,'other-0-1':good,
    'stroop-0-0':null,'stela-1-1':{rounds:0},'nume-2-1':good,
    'stroop-0-1':{rounds:1,best:'9',streak:-1,extra:'x'}
  }}
  const stats=gameStats(raw)
  assert.deepEqual(stats,{lumo:45,sound:true,records:{'nume-2-1':good,'stroop-0-1':{rounds:1,best:0,streak:0}}})
  stats.records['nume-2-1'].rounds++
  assert.equal(good.rounds,2)
})

test('empty retry sets are rejected before a board can start',()=>{
  for(const id of ids)assert.throws(()=>deal(id,1,false,19,[]))
})

test('replay starts fresh, ignores stale events and keeps counters safe across a save',()=>{
  const cap=Number.MAX_SAFE_INTEGER
  const played=deal('stroop')
  const stats=gameStats({lumo:cap-7,records:{[played.key]:{rounds:cap,best:0,streak:0}}})
  let now=start
  for(const [i,q] of played.items.entries()){
    act(played,'choose',++now,correctIndex(q))
    if(i<played.items.length-1)act(played,'next',++now)
  }
  assert.equal(recordRound(played,stats),true)
  assert.equal(stats.lumo,cap)
  assert.deepEqual(stats.records[played.key],{rounds:cap,best:140,streak:10})
  assert.deepEqual(gameStats(JSON.parse(JSON.stringify(stats))),stats)
  const completed=structuredClone(played)
  const replay=deal('stroop',0,false,7)
  assert.notDeepEqual(replay.items,played.items)
  assert.deepEqual([replay.score,replay.streak,replay.peak,replay.correct,replay.history.length],[0,0,0,0,0])
  act(replay,'choose',++now,correctIndex(replay.items[0]))
  for(const a of ['pause','resume','next','choose','tick'])reject(played,a,++now,1)
  assert.equal(recordRound(played,stats),false)
  assert.deepEqual(played,completed)
})

test('a final Stela pair one millisecond before the deadline scores immediately',()=>{
  const r=deal('stela',2,true)
  for(let p=0;p<r.items.length;p++){
    const [a,b]=pair(r,p)
    const t=r.until-(r.items.length-p)*100
    act(r,'flip',t,a)
    act(r,'flip',p===r.items.length-1?r.until-1:t+1,b)
    if(p<r.items.length-1)act(r,'tick',r.until)
  }
  assert.equal(r.phase,'done')
  assert.equal(!!r.expired,false)
  assert.deepEqual([r.moves,r.correct,r.peak,r.score,r.pairs.size],[8,8,8,110,8])
  const stats=gameStats()
  assert.equal(recordRound(r,stats),true)
  assert.equal(stats.lumo,110)
})

test('288 seeded full rounds agree with an independent score and record ledger',()=>{
  let stats=gameStats(),lumo=0
  const records={}
  for(const id of ids)for(const level of levels)for(const timed of modes)for(let run=0;run<16;run++){
    const r=deal(id,level,timed,run+43)
    const random=seeded(13+run)
    const original=structuredClone(r.items)
    let now=start,correct=0,streak=0,peak=0,points=0,attempts=0
    while(r.phase!=='done'){
      assert.equal(r.phase,'ask')
      assert.ok(++attempts<=20,'unbounded round')
      now+=Math.floor(random()*200)
      if(random()<.4){
        act(r,'pause',now)
        now+=30000
        act(r,'resume',now)
      }
      const beforeCorrect=correct
      const ok=run===0||attempts>12||random()>.35
      if(r.memory){
        const [a,b]=pair(r,correct)
        // Make at most one deliberate miss per iteration, while two pairs remain.
        const miss=!ok&&correct+1<r.items.length
        act(r,'flip',now,a)
        act(r,'flip',++now,miss?pair(r,correct+1)[0]:b)
        if(!miss)correct++
      }else{
        const i=correctIndex(r.items[attempts-1])
        act(r,'choose',now,ok?i:(i+1)%4)
        if(ok)correct++
      }
      const success=correct>beforeCorrect
      streak=success?streak+1:0
      peak=Math.max(peak,streak)
      points+=success?(streak>=3?15:10):0
      assert.deepEqual([r.correct,r.streak,r.peak,r.score],[correct,streak,peak,points])
      if(r.phase==='feedback'){
        assert.equal(recordRound(r,stats),false)
        if(r.until===null)act(r,'next',++now)
        else act(r,'tick',now=r.until)
      }
    }
    assert.deepEqual(r.items,original)
    assert.equal(r.memory?r.moves:r.history.length,attempts)
    assert.equal(r.until,null)
    lumo+=points
    const prev=records[r.key]||{rounds:0,best:0,streak:0}
    records[r.key]={rounds:run+1,best:Math.max(prev.best,points),streak:Math.max(prev.streak,peak)}
    assert.equal(recordRound(r,stats),true)
    assert.equal(r.personalBest,points>prev.best)
    assert.equal(recordRound(r,stats),false)
    reject(r,'tick',now+1000)
    assert.deepEqual(stats,{sound:false,lumo,records})
    stats=gameStats(JSON.parse(JSON.stringify(stats)))
  }
  assert.equal(Object.keys(records).length,18)
})
