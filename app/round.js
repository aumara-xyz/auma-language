// Pure game rules. The only clock input is monotonic time from the host.
// No callback owns a score. Actions check the deadline before accepting input.
const gameIds=['stroop','nume','stela']
function gameStats(raw){
  const safe=n=>Number.isSafeInteger(n)&&n>=0?n:0
  const records={}
  for(const [key,row] of Object.entries(raw?.records||{})){
    if(/^(stroop|nume|stela)-[012]-[01]$/.test(key)&&safe(row?.rounds)){
      records[key]={rounds:row.rounds,best:safe(row.best),streak:safe(row.streak)}
    }
  }
  return {lumo:safe(raw?.lumo),sound:raw?.sound===true,records}
}
function gameTime(id,level){
  return id==='stela'?[60,75,90][level]:[10,7,5][level]
}
function newRound(deck,id,level,timed,now,random=Math.random,review=null){
  if(!gameIds.includes(id)||![0,1,2].includes(level))throw Error('Invalid game')
  if(review&&(!review.length||id==='stela'))throw Error('Invalid review')
  const memory=id==='stela'
  const items=review||deck[id](level,10,true)
  const cards=memory?items.flatMap(({word,meaning},pair)=>[
    {pair,label:word,lang:'Auma'},{pair,label:meaning,lang:'English'}
  ]):[]
  for(let i=cards.length-1;i>0;i--){
    const j=Math.min(i,Math.floor(random()*(i+1)))
    ;[cards[i],cards[j]]=[cards[j],cards[i]]
  }
  const limit=timed?1000*gameTime(id,level):0
  return {id,level,timed,limit,items,cards,memory,review:!!review,
    key:id+'-'+level+'-'+Number(timed),phase:'ask',paused:false,
    until:limit?now+limit:null,remaining:limit,open:[],pairs:new Set(),moves:0,
    history:[],score:0,streak:0,peak:0,correct:0,recorded:false}
}
function recordRound(r,stats){
  if(r.phase!=='done'||r.recorded||r.review)return false
  r.recorded=true
  const row=stats.records[r.key]||{rounds:0,best:0,streak:0}
  r.personalBest=r.score>row.best
  stats.records[r.key]={rounds:Math.min(Number.MAX_SAFE_INTEGER,row.rounds+1),best:Math.max(row.best,r.score),streak:Math.max(row.streak,r.peak)}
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
    const q=r.items[r.history.length]
    const choice=q.choices[i]?.label
    const ok=choice===q.answer
    r.history.push({question:q,choice,ok})
    mark(ok)
    if(r.history.length===r.items.length)return stop()
    r.phase='feedback'
    r.until=r.timed?now+1300:null
    return true
  }
  function advance(){
    r.phase='ask'
    r.open=[]
    r.until=r.limit?now+(r.memory?r.remaining:r.limit):null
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
    if(r.memory){r.expired=true;return stop()}
    return answer(-1)
  }
  if(r.phase==='feedback'){
    return !r.memory&&action==='next'?advance():false
  }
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
