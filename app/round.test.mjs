// Run with node --test app/round.test.mjs. Every clock tick and deal is deterministic.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'

const read=name=>readFileSync(new URL(name,import.meta.url),'utf8')
const {vocab}=JSON.parse(read('../v20.0/auma-canon-v20.0.json'))
const {makeDeck,gameStats,newRound,playRound,recordRound}=Function(
  '"use strict";\n'+read('deck.js')+'\n'+read('round.js')+
  '\nreturn {makeDeck,gameStats,newRound,playRound,recordRound}'
)()
const seeded=seed=>()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/2**32)
const speed=['stroop','nume']
const ids=[...speed,'stela']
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
// Refill callbacks are local to the run. Compare observable data only.
const snapshot=r=>JSON.stringify(r,(_,v)=>v instanceof Set?[...v]:v)
function reject(r,action,now,index=null){
  const before=snapshot(r)
  assert.equal(playRound(r,action,index,now),false,action+' in '+r.key)
  assert.equal(snapshot(r),before,'rejected input mutated the round')
}
const correctIndex=q=>q.choices.findIndex(c=>c.label===q.answer)
const pair=(r,p)=>r.cards.flatMap((c,i)=>c.pair===p?[i]:[])

test('12 score modes isolate levels and Stela settings, with a single speed mode per quiz',()=>{
  const keys=new Set()
  for(const id of ids)for(const level of levels)for(const timed of modes){
    const r=deal(id,level,timed)
    assert.equal(snapshot(r),snapshot(deal(id,level,timed)))
    keys.add(r.key)
    const limit=id==='stela'?(timed?[60000,75000,90000][level]:0):60000
    assert.equal(r.key,id+'-'+level+'-'+(r.memory?Number(timed):'s60'))
    assert.equal(r.timed,!!limit)
    assert.equal(r.limit,limit)
    assert.equal(r.until,limit?start+limit:null)
    assert.equal(r.phase,'ask')
    if(id==='nume'){
      const isDigits=s=>/^\d+$/.test(s)
      assert.ok(r.items.some(q=>isDigits(q.prompt)))
      assert.ok(r.items.some(q=>!isDigits(q.prompt)))
      for(const q of r.items)assert.ok(q.choices.every(c=>isDigits(c.label)!==isDigits(q.prompt)))
    }
    if(r.memory){
      assert.equal(r.items.length,4+2*level)
      for(const [p,item] of r.items.entries()){
        const cards=pair(r,p).map(i=>r.cards[i])
        assert.equal(cards.length,2)
        assert.equal(cards.find(c=>c.lang==='Auma').label,item.word)
        assert.equal(cards.find(c=>c.lang==='English').label,item.meaning)
      }
    }
  }
  assert.equal(keys.size,12)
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

test('answers advance immediately and duplicate taps do not consume the new prompt',()=>{
  for(const id of speed){
    const r=deal(id)
    const first=correctIndex(r.items[0])
    act(r,'choose',start,first)
    assert.equal(r.correct,1)
    assert.equal(r.phase,'ask')
    assert.equal(r.history.length,1)
    const second=correctIndex(r.items[1])
    for(const ms of [0,1,79,79.9])reject(r,'choose',start+ms,first)
    reject(r,'choose',start+79.99,second)
    act(r,'choose',start+80,(second+1)%4)
    assert.equal(r.phase,'ask')
    assert.equal(r.history.length,2)
    assert.equal(r.correct,1)
    assert.equal(r.streak,0)
    assert.equal(r.score,10)
    assert.equal(r.until,start+60000)
    reject(r,'next',start+500)
    reject(r,'tick',start+2500)
    assert.equal(r.history.length,2)
    act(r,'choose',start+2500,correctIndex(r.items[2]))
    assert.equal(r.correct,2)
  }
})

test('many refills within one minute retain the same deadline, history and streak',()=>{
  for(const id of speed)for(const level of levels){
    const r=deal(id,level,true)
    const history=[]
    const deadline=start+60000
    // One tap every 80 ms exercises all accepted instants in the minute.
    for(let now=start;now<deadline;now+=80){
      const q=r.items[r.history.length]
      assert.ok(q,'missing question at index '+r.history.length)
      history.push({question:structuredClone(q),choice:q.answer,ok:true})
      act(r,'choose',now,correctIndex(q))
      assert.equal(r.history.length,history.length)
      assert.equal(r.phase,'ask')
      assert.equal(r.until,deadline)
    }
    assert.equal(r.history.length,750)
    assert.equal(r.score,750*15-10)
    assert.equal(r.peak,750)
    assert.ok(r.items[750])
    assert.equal(recordRound(r,gameStats()),false)
    act(r,'tick',deadline)
    assert.equal(r.phase,'done')
    assert.deepEqual(r.history,history)
    // A Nume word followed by its numeral is still the same question.
    const token=q=>id==='nume'&&/^\d+$/.test(q.prompt)?q.answer:q.prompt
    for(let i=1;i<r.items.length;i++){
      assert.notEqual(token(r.items[i]),token(r.items[i-1]),'adjacent repeat in '+r.key+' at '+i)
    }
    assert.equal(r.correct,750)
  }
})

test('multiple pauses preserve the exact prompt and only unspent active time',()=>{
  for(const id of speed){
    const r=deal(id,2,true)
    act(r,'choose',start,correctIndex(r.items[0]))
    const next=structuredClone(r.items[1])
    act(r,'pause',start+10000)
    assert.equal(r.saved,50000)
    for(const a of ['pause','tick','choose','next'])reject(r,a,100000,0)
    act(r,'resume',110000)
    assert.equal(r.until,160000)
    act(r,'pause',159999)
    assert.equal(r.saved,1)
    act(r,'resume',300000)
    assert.equal(r.until,300001)
    assert.deepEqual(r.items[1],next)
    act(r,'choose',300000,correctIndex(next))
    assert.equal(r.correct,2)
    assert.equal(r.until,300001)
    // The deadline also beats the rapid-tap guard.
    act(r,'choose',300001,correctIndex(r.items[2]))
    assert.equal(r.phase,'done')
    assert.equal(r.history.length,2)
    assert.equal(r.score,20)
  }
})

test('clock, pause or late input ends an idle run without inventing a missed answer',()=>{
  for(const id of speed)for(const offset of [0,1,60000])for(const action of ['choose','tick','pause']){
    const r=deal(id,1,true)
    const end=start+60000
    reject(r,'tick',end-1)
    act(r,action,end+offset,correctIndex(r.items[0]))
    assert.equal(r.phase,'done')
    assert.equal(r.until,null)
    assert.equal(r.paused,false)
    assert.deepEqual(r.history,[])
    assert.equal(r.correct,0)
    assert.equal(r.score,0)
    const stats=gameStats()
    assert.equal(recordRound(r,stats),true)
    assert.deepEqual(stats.records[r.key],{rounds:1,best:0,streak:0,mostCorrect:0})
    assert.equal(recordRound(r,stats),false)
    assert.equal(stats.lumo,0)
  }
})

test('misses break streaks and retries are immediate, untimed and non-scoring',()=>{
  for(const id of speed){
    const r=deal(id),stats=gameStats()
    const pattern=[1,1,1,0,1,1,1,1,0,1]
    for(const [i,success] of pattern.entries()){
      const right=correctIndex(r.items[i])
      act(r,'choose',start+100*i,success?right:(right+1)%4)
    }
    assert.equal(r.phase,'ask')
    act(r,'tick',start+60000)
    assert.deepEqual([r.score,r.correct,r.peak,r.streak],[95,8,4,1])
    assert.equal(recordRound(r,stats),true)
    const original=snapshot(r)
    const missed=Object.freeze(r.history.filter(h=>!h.ok).map(h=>h.question))
    for(const timed of modes){
      const retry=deal(id,0,timed,91,missed)
      assert.equal(retry.until,null)
      assert.equal(retry.timed,false)
      act(retry,'choose',start,correctIndex(missed[0]))
      assert.equal(retry.phase,'ask')
      reject(retry,'choose',start+79,correctIndex(missed[1]))
      reject(retry,'next',start+80)
      reject(retry,'tick',start+100000)
      act(retry,'choose',start+100000,correctIndex(missed[1]))
      assert.deepEqual([retry.phase,retry.correct,retry.score],['done',2,0])
      assert.equal(recordRound(retry,stats),false)
      assert.equal(stats.lumo,95)
      assert.equal(snapshot(r),original)
    }
  }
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

test('speed records survive reload alongside older quiz and Stela scores',()=>{
  const legacy={rounds:17,best:140,streak:10}
  const old={'stroop-1-0':legacy,'stroop-1-1':legacy,'stela-2-0':legacy,'nume-0-1':legacy}
  const stats=gameStats({lumo:500,sound:true,records:{
    ...old,'stroop-1-s60':{rounds:3,best:60,streak:4,mostCorrect:-1},
    'stela-1-s60':legacy,'nume-3-s60':legacy,'stroop-1-s61':legacy
  }})
  const key='stroop-1-s60'
  assert.deepEqual(stats.records,{...old,[key]:{rounds:3,best:60,streak:4,mostCorrect:0}})
  // A shorter streak can beat the previous correct count without beating its score.
  for(const results of [[1,1,1,1,1,1],[1,0,1,0,1,0,1,0,1,0,1,0,1]]){
    const r=deal('stroop',1)
    for(const [i,ok] of results.entries()){
      const right=correctIndex(r.items[i])
      act(r,'choose',start+i*100,ok?right:(right+1)%4)
    }
    act(r,'tick',r.until)
    assert.equal(recordRound(r,stats),true)
    assert.equal(r.personalBest,results.length===6)
  }
  const row={rounds:5,best:80,streak:6,mostCorrect:7}
  assert.deepEqual(gameStats(JSON.parse(JSON.stringify(stats))),{
    sound:true,lumo:650,records:{...old,[key]:row}
  })
})

test('replay starts fresh, ignores stale events and keeps counters safe across a save',()=>{
  const cap=Number.MAX_SAFE_INTEGER
  const played=deal('stroop')
  const stats=gameStats({lumo:cap-7,records:{[played.key]:{rounds:cap,best:0,streak:0}}})
  for(let i=0;i<10;i++)act(played,'choose',start+i*100,correctIndex(played.items[i]))
  act(played,'tick',played.until)
  assert.equal(recordRound(played,stats),true)
  assert.equal(stats.lumo,cap)
  assert.deepEqual(stats.records[played.key],{rounds:cap,best:140,streak:10,mostCorrect:10})
  assert.deepEqual(gameStats(JSON.parse(JSON.stringify(stats))),stats)
  const completed=snapshot(played)
  const replay=deal('stroop',0,false,7)
  assert.notDeepEqual(replay.items,played.items)
  assert.deepEqual([replay.score,replay.streak,replay.peak,replay.correct,replay.history.length],[0,0,0,0,0])
  act(replay,'choose',start,correctIndex(replay.items[0]))
  for(const a of ['pause','resume','next','choose','tick'])reject(played,a,start+60001,1)
  assert.equal(recordRound(played,stats),false)
  assert.equal(snapshot(played),completed)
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
  for(const id of ids)for(const level of levels)for(const timed of id==='stela'?modes:[true])for(let run=0;run<24;run++){
    const r=deal(id,level,timed,run+43)
    const random=seeded(13+run)
    const original=structuredClone(r.items)
    let now=start,correct=0,streak=0,peak=0,points=0,attempts=0,paused=0
    while(r.phase!=='done'){
      assert.equal(r.phase,'ask')
      now+=r.memory?Math.floor(random()*200):80+Math.floor(random()*1500)
      if(!r.memory&&now>=r.until){
        assert.equal(r.until,start+60000+paused)
        act(r,'tick',now)
        break
      }
      assert.ok(++attempts<=(r.memory?20:750),'unbounded round')
      if(random()<.4){
        act(r,'pause',now)
        now+=30000
        paused+=30000
        act(r,'resume',now)
      }
      const beforeCorrect=correct
      const ok=run===0||random()>.35
      if(r.memory){
        const [a,b]=pair(r,correct)
        const miss=!ok&&attempts<=12&&correct+1<r.items.length
        act(r,'flip',now,a)
        act(r,'flip',++now,miss?pair(r,correct+1)[0]:b)
        if(!miss)correct++
      }else{
        const i=correctIndex(r.items[attempts-1])
        act(r,'choose',now,ok?i:(i+1)%4)
        assert.equal(r.phase,'ask')
        assert.equal(r.until,start+60000+paused)
        if(ok)correct++
      }
      const success=correct>beforeCorrect
      streak=success?streak+1:0
      peak=Math.max(peak,streak)
      points+=success?(streak>=3?15:10):0
      assert.deepEqual([r.correct,r.streak,r.peak,r.score],[correct,streak,peak,points])
      if(r.phase==='feedback'){
        assert.equal(recordRound(r,stats),false)
        act(r,'tick',now=r.until)
      }
    }
    assert.equal(r.phase,'done')
    assert.deepEqual(r.items.slice(0,original.length),original)
    assert.equal(r.memory?r.moves:r.history.length,attempts)
    assert.equal(r.until,null)
    lumo+=points
    const prev=records[r.key]||{rounds:0,best:0,streak:0,mostCorrect:0}
    records[r.key]={rounds:run+1,best:Math.max(prev.best,points),streak:Math.max(prev.streak,peak)}
    if(!r.memory)records[r.key].mostCorrect=Math.max(prev.mostCorrect,correct)
    assert.equal(recordRound(r,stats),true)
    assert.equal(r.personalBest,points>prev.best)
    assert.equal(recordRound(r,stats),false)
    reject(r,'tick',now+1000)
    assert.deepEqual(stats,{sound:false,lumo,records})
    stats=gameStats(JSON.parse(JSON.stringify(stats)))
  }
  assert.equal(Object.keys(records).length,12)
})
