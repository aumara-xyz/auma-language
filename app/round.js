// Pure game rules. The only clock input is monotonic time from the host.
// No callback owns a score. Actions check the deadline before accepting input.
const gameIds=['stroop','nume','stela']
const sprintSeconds=60
function gameKey(id,level,timed){
  return id+'-'+level+'-'+(id==='stela'?Number(timed):'s'+sprintSeconds)
}
function gameStats(raw){
  const safe=n=>Number.isSafeInteger(n)&&n>=0?n:0
  const records={}
  for(const [key,row] of Object.entries(raw?.records||{})){
    // Keep legacy ten-question records without comparing them to sprints.
    const sprint=/^(stroop|nume)-[012]-s60$/.test(key)
    if((sprint||/^(stroop|nume|stela)-[012]-[01]$/.test(key))&&safe(row?.rounds)){
      records[key]={rounds:row.rounds,best:safe(row.best),streak:safe(row.streak)}
      if(sprint)records[key].mostCorrect=safe(row.mostCorrect)
    }
  }
  return {lumo:safe(raw?.lumo),sound:raw?.sound===true,records}
}
function gameTime(id,level){
  return id==='stela'?[60,75,90][level]:sprintSeconds
}
function newRound(deck,id,level,timed,now,random=Math.random,review=null){
  if(!gameIds.includes(id)||![0,1,2].includes(level))throw Error('Invalid game')
  if(review&&(!review.length||id==='stela'))throw Error('Invalid review')
  const memory=id==='stela'
  const speed=!memory&&!review
  timed=memory?timed:speed
  const deal=()=>deck[id](level,24,true)
  const items=review||(memory?deck.stela(level):deal())
  const cards=memory?items.flatMap(({word,meaning},pair)=>[
    {pair,label:word,lang:'Auma'},{pair,label:meaning,lang:'English'}
  ]):[]
  for(let i=cards.length-1;i>0;i--){
    const j=Math.min(i,Math.floor(random()*(i+1)))
    ;[cards[i],cards[j]]=[cards[j],cards[i]]
  }
  const limit=timed?1000*gameTime(id,level):0
  const round={id,level,timed,limit,items,cards,memory,speed,review:!!review,
    key:gameKey(id,level,timed),phase:'ask',paused:false,
    until:limit?now+limit:null,remaining:limit,open:[],pairs:new Set(),moves:0,
    history:[],lastInput:-Infinity,score:0,streak:0,peak:0,correct:0,recorded:false}
  if(speed)Object.defineProperty(round,'deal',{value:deal})
  return round
}
// A batch only limits work at deal time. Refills never touch the clock.
// Avoid repeating a number across a refill even in the opposite direction.
function refill(r){
  const batch=r.deal()
  const token=q=>r.id==='nume'&&/^\d+$/.test(q.prompt)?q.answer:q.prompt
  // Each fresh bag starts with at least four distinct targets.
  if(token(batch[0])===token(r.items.at(-1))){
    const first=batch[0]
    batch[0]=batch[1]
    batch[1]=first
  }
  r.items.push(...batch)
}
function recordRound(r,stats){
  if(r.phase!=='done'||r.recorded||r.review)return false
  r.recorded=true
  const row=stats.records[r.key]||{rounds:0,best:0,streak:0}
  r.personalBest=r.score>row.best
  stats.records[r.key]={rounds:Math.min(Number.MAX_SAFE_INTEGER,row.rounds+1),best:Math.max(row.best,r.score),streak:Math.max(row.streak,r.peak)}
  if(r.speed)stats.records[r.key].mostCorrect=Math.max(row.mostCorrect||0,r.correct)
  stats.lumo=Math.min(Number.MAX_SAFE_INTEGER,stats.lumo+r.score)
  return true
}
function playRound(r,action,index,now){
  if(r.phase==='done')return false
  if(r.paused){
    if(action!=='resume')return false
    r.paused=false
    if(r.until!==null)r.until=now+r.saved
    return true
  }
  const stop=()=>{r.phase='done';r.until=null;return true}
  const mark=correct=>{
    r.streak=correct?r.streak+1:0
    r.peak=Math.max(r.peak,r.streak)
    if(correct){
      r.correct++
      if(!r.review)r.score+=10+(r.streak>=3?5:0)
    }
  }
  function answer(i){
    // Coalesce duplicate touch/click events without delaying the next prompt.
    if(now-r.lastInput<80)return false
    r.lastInput=now
    const q=r.items[r.history.length]
    const choice=q.choices[i].label
    const ok=choice===q.answer
    r.history.push({question:q,choice,ok})
    mark(ok)
    if(r.history.length===r.items.length){
      if(r.review)return stop()
      refill(r)
    }
    // The next question is immediately playable against the original deadline.
    return true
  }
  function advance(){
    r.phase='ask'
    r.open=[]
    r.until=r.limit?now+r.remaining:null
    return true
  }
  if(action==='pause'){
    // Freezing an already expired timer must not grant another answer.
    if(r.until!==null&&now>=r.until)playRound(r,'tick',null,now)
    if(r.phase!=='done'){
      r.saved=r.until===null?0:Math.max(0,r.until-now)
      r.paused=true
    }
    return true
  }
  if(r.until!==null&&now>=r.until){
    if(r.phase==='feedback')return advance()
    r.expired=true
    return stop()
  }
  if(r.phase==='feedback')return false
  if(!Number.isInteger(index))return false
  if(!r.memory)return action==='choose'&&index>=0&&index<4?answer(index):false
  const card=r.cards[index]
  if(action!=='flip'||!card||r.open.includes(index)||r.pairs.has(card.pair))return false
  r.open.push(index)
  if(r.open.length===1)return true
  r.moves++
  const first=r.cards[r.open[0]]
  const ok=first.pair===card.pair
  mark(ok)
  if(ok)r.pairs.add(card.pair)
  if(r.pairs.size===r.items.length)return stop()
  // Lock both matching and mismatched cards during reveal. The player
  // spends no clock time waiting for the board to become interactive again.
  r.phase='feedback'
  r.remaining=r.until===null?0:r.until-now
  r.until=now+(ok?500:1250)
  return true
}
