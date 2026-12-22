// Keep the edition's step numbers even when optional Day 82 material is hidden.
let lessonDay=1,step=0,pick=null,endShown=false,finished=false
const optional82=n=>n<10||[16,19,20].includes(n)
function indexes(d){
  return D.lessons[d].map((_,i)=>i).filter(i=>d!==82||state.optional||!optional82(i))
}
function startDay(d){
  selected=lessonDay=d
  const list=indexes(d), saved=state.steps[d]||0
  step=list.find(i=>i>=saved)??D.lessons[d].length
  pick=null
  endShown=finished=false
}
function studied(token){
  if(V.has(token)&&!Object.hasOwn(state.seen,token))state.seen[token]=Math.floor(Date.now()/86400000)
}
function changeStep(delta){
  const d=lessonDay, list=indexes(d), s=D.lessons[d][step]
  if(delta>0&&s?.type==='quiz'&&pick===null)return
  if(delta>0&&s?.type==='word')studied(s.word)
  const current=s?list.indexOf(step):list.length
  const next=Math.max(0,Math.min(list.length,current+delta))
  step=list[next]??D.lessons[d].length
  pick=null
  state.day=d
  state.steps[d]=step
  save()
  repaint()
}
function finish(){
  if(step!==D.lessons[lessonDay].length)return
  if(!state.done.includes(lessonDay))state.done.push(lessonDay)
  delete state.steps[lessonDay]
  if(lessonDay===82)state.skipped=!state.optional
  state.day=following()
  save()
  finished=true
  repaint()
}
function following(){
  for(let i=1;i<=84;i++){
    const next=(lessonDay+i-1)%84+1
    if(!state.done.includes(next))return next
  }
  return lessonDay
}
function switchOptional(){
  state.optional=!state.optional
  delete state.steps[82]
  startDay(82);save();repaint()
}
function starButton(t){
  const on=state.stars.includes(t)
  return `<button class="icon-btn saveword ${on?'favorited':''}" aria-label="${on?'Remove saved word':'Save word'}" aria-pressed="${on}" data-do="star:${esc(t)}">${ico('pin')}</button>`
}
function toggleWord(t,button){
  if(!V.has(t))return
  const old=state.stars.includes(t)
  state.stars=old?state.stars.filter(x=>x!==t):[...state.stars,t]
  save()
  button.outerHTML=starButton(t)
  if(page==='dictionary'){
    $('[data-do="filterStars"]').innerHTML=ico('pin')+' Saved · '+state.stars.length
    paintWords()
  }
  notify(old?'Removed from saved words':'Saved to your lexicon')
}
function choice(s){
  const answered=pick!==null, right=s.correctIndex
  return `<p class="eyebrow">Quick check</p><h2>${esc(s.question)}</h2>
    <div class="options">${s.options.map((text,i)=>`<button class="option ${answered&&i===right?'correct':pick===i?'incorrect':''}" data-do="pick:${i}" ${answered?'disabled':''}><span>${'ABC'[i]}</span>${esc(text)}${answered&&(i===right||i===pick)?ico(i===right?'check':'x'):''}</button>`).join('')}</div>
    ${answered?`<div class="feedback" role="status"><strong>${right===pick?'That’s right.':'Take another look.'}</strong> ${esc(s.explanation)} ${right!==pick?'<button class="textbtn" data-do="retry">Try again</button>':''}</div>`:''}`
}
function present(s,d,i){
  if(s.type==='quiz')return choice(s)
  if(s.type==='word')return `<div class="heading"><p class="eyebrow">Word card</p>${starButton(s.word)}</div><h1 class="bigword">${esc(s.word)}</h1><p class="phonetic">${esc(V.get(s.word).say)}</p>
  <p class="meaning">${esc(s.translation)}</p>${examples(s.sentence,s.sentenceTranslation)}`
  const preview=P.previews.find(p=>p.day===d&&p.index===i)
  return `<p class="eyebrow">In this lesson</p><h2>${esc(s.title)}</h2><p class="bodycopy">${esc(s.content)}</p>
    ${s.aumaText?examples(s.aumaText,s.englishText):''}
    ${preview?`<details><summary>Preview the unfamiliar words</summary>${Object.entries(preview.glosses).map(([a,e])=>`<p><b>${esc(a)}</b> · ${esc(e)}</p>`).join('')}</details>`:''}`
}
function closing(d){
  const a=P.partnerDays[d-1]
  return `<p class="eyebrow">Your turn · Day ${d}</p><h2>${esc(a.title)}</h2><p class="bodycopy">${esc(a.task)}</p>
    <p class="muted">Try both parts yourself or practice with someone.</p>
    ${endShown?`${examples(a.model,a.english)}<p><b>Switch roles</b><br>${esc(a.swap)}</p><p><b>Listen for meaning</b><br>${esc(a.listenFor)}</p>`:'<button class="secondary" data-do="reveal">Show a possible reply</button>'}`
}
function lesson(){
  const d=lessonDay,l=D.lessons[d],s=l[step],list=indexes(d),item=D.journey[d-1]
  const pos=s?list.indexOf(step):list.length
  if(finished){
    const n=following()
    return `<section class="page narrow center"><div class="lessoncard"><div class="bigicon">${ico('check')}</div><p class="eyebrow">Day ${pad(d)} complete</p><h1>${esc(item.title)}</h1><p class="lead">${state.done.length} of 84 days complete. ${d===82&&state.skipped?'You finished the arithmetic section. ':''}${n===d?'Bring your favorite phrase into a conversation.':'Take a break or move on when you’re ready.'}</p>
    <div class="actions">${n!==d?`<button class="primary" data-go="${dayID(n)}">Day ${n} · ${esc(D.journey[n-1].title)} ${ico('arrow')}</button>`:''}<button class="secondary" data-go="practice">Practice</button><button class="secondary" data-do="home">Back to journey</button></div></div></section>`
  }
  const batch=P.batches[d],which=batch.findIndex(([a,b])=>step>=a&&step<b)
  const meta=s?`Step ${pos+1} of ${list.length}`:'Partner practice'
  const optional=d===82&&pos===0?`<div class="opt-in"><p>${state.optional?'This lesson includes strong language.':'You’ll study arithmetic. The optional section includes strong language.'}</p><button class="textbtn" data-do="optional">${state.optional?'Arithmetic only':'Include strong language'}</button></div>`:''
  const nextSet=s&&batch[1]&&batch[1][0]===list[pos+1]
  return `<div class="page narrow">
    <div class="heading">${back('journey')}<span class="muted">Day ${pad(d)} · ${esc(item.title)}</span></div>
    <div class="lesson-head"><span>${s&&batch.length>1&&!(d===82&&!state.optional)?`Set ${which+1} of 2`:'Day '+pad(d)}</span><span>${meta}</span></div>
    <progress max="${list.length+1}" value="${pos}"></progress>
    ${optional}
    <article class="lessoncard">
    ${s?present(s,d,step):closing(d)}
    <div class="stepnav"><button class="secondary" data-do="previous" ${pos===0?'disabled':''}>${ico('back')} Back</button>
    ${!s?ahead('complete','Finish lesson','check'):`<button class="primary" data-do="continue" ${s.type==='quiz'&&pick===null?'disabled':''}>${nextSet?'Next set':pos===list.length-1?'Your turn':'Continue'} ${ico('arrow')}</button>`}</div></article>
    <button class="back" data-go="tutor">${ico('spark')} Help with this lesson</button></div>`
}
