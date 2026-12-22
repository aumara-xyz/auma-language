const $=s=>document.querySelector(s), view=$('#view'), modal=$('#modal')
const D=JSON.parse($('#edition').textContent), P=D.practice, V=new Map(D.vocab.map(w=>[w.token,w]))
const storageKey='auma.lingwa.v19.study'
// Eight words changed spelling in 19.1. Progress saved under an old spelling moves to the new one.
const renamed=new Map(D.vocab.flatMap(w=>(w.formerly||[]).map(old=>[old,w.token])))
const currentWord=t=>renamed.get(t)||t
const esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;')
const pad=n=>String(n).padStart(2,'0')
const dayOK=n=>Number.isInteger(n)&&n>=1&&n<=84
const weekNames=['First contact','Finding each other','Everyday choices','A shared place','A better question','Plans and exchange','Describing absence','How you know','Relationships','Making things','Living together','In your own words']
const levels=['Foundation','Expansion','Mastery']
const topics=['sun','grid','chat','waves','message','globe','flag']
const nav=[['journey','Journey','journey'],['practice','Practice','practice'],['play','Play','play'],['dictionary','Lexicon','book'],['codex','Codex','codex'],['vision','Vision','vision']]
const dayID=d=>'day-'+pad(d)
const weekOf=d=>Math.floor((d-1)/7)
const countDone=w=>state.done.filter(n=>weekOf(n)===w).length
const examples=(a,b)=>`<div class="example"><strong>${esc(a)}</strong><span>${esc(b)}</span></div>`
const ahead=(action,label,icon='arrow')=>`<button class="primary" data-do="${action}">${label} ${ico(icon)}</button>`
const back=(id,label='Journey')=>`<button class="back" data-go="${id}">${ico('back')} ${esc(label)}</button>`
const portal=(target,icon,title,detail,tone='mint')=>`<button data-go="${target}" class="portal ${tone}"><span class="tile">${ico(icon)}</span><span><b>${esc(title)}</b><small>${esc(detail)}</small></span>${ico('next')}</button>`
const external=(url,text)=>`<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(text)} ${ico('external')}</a>`
let page='journey',noticeTimer,localOK=true,active=true
function loadState(){
  let raw={}
  try{raw=JSON.parse(localStorage.getItem(storageKey))||{}}catch{localOK=false}
  const validList=(l,check)=>Array.isArray(l)?[...new Set(l.filter(check))]:[]
  const entries=(m,valid)=>Object.fromEntries(Object.entries(m||{}).filter(([k,v])=>valid(k,v)))
  const moved=m=>({...Object.fromEntries(Object.entries(m||{}).filter(([k])=>renamed.has(k)).map(([k,v])=>[currentWord(k),v])),...m})
  return {
    arcade:gameStats(raw.arcade),
    day: dayOK(raw.day)?raw.day:1,
    done:validList(raw.done,dayOK),stars:validList(Array.isArray(raw.stars)?raw.stars.map(currentWord):[],k=>V.has(k)),
    steps:entries(raw.steps,(k,v)=>dayOK(+k)&&Number.isInteger(v)&&v>=0&&v<=D.lessons[k]?.length),
    reviews:entries(moved(raw.reviews),(k,v)=>V.has(k)&&Number.isInteger(v?.stage)&&v.stage>=0&&v.stage<=3&&Number.isInteger(v.day)),
    seen:entries(moved(raw.seen),(k,v)=>V.has(k)&&Number.isInteger(v)),
    optional:raw.optional===true, skipped:raw.skipped===true
  }
}
const state=loadState()
let selected=state.day
function stamp(){
  $('#save-state').textContent=localOK?'Progress saved on this device':'Session only · storage unavailable'
}
// A second tab can be studying while this tab is playing. Preserve the
// other section's latest snapshot on every write. No legacy keys are touched.
function persist(value){
  try{localStorage.setItem(storageKey,JSON.stringify(value));localOK=true}catch{localOK=false}
  stamp()
}
function save(){
  if(localOK)state.arcade=loadState().arcade
  persist(state)
}
function updateArcade(change){
  const latest=localOK?loadState():state
  change(latest.arcade)
  state.arcade=latest.arcade
  persist(latest)
}
window.addEventListener('storage',event=>{
  if(event.key===storageKey&&localOK)Object.assign(state,loadState())
})
function notify(text){
  clearTimeout(noticeTimer)
  $('#notice').textContent=text
  noticeTimer=setTimeout(()=>$('#notice').textContent='',2600)
}
function pop(title,html,cls=''){
  modal.className=cls
  modal.innerHTML=`<div class="heading"><h2 id="modal-title">${esc(title)}</h2><button class="icon-btn" data-do="close" aria-label="Close">${ico('x')}</button></div>${html}`
  if(!modal.open)modal.showModal()
  modal.scrollTop=0
}
function selectDay(d){
  if(!dayOK(d))return
  selected=d
  if(modal.open)modal.close()
  if(page!=='journey')go('journey')
  else repaint()
  document.querySelector('.node.chosen')?.focus({preventScroll:true})
}
function showWeeks(){
  pop('Your 12 weeks',`<p class="muted">All 84 lessons are open. Choose a week or go straight to a day.</p>
    <form id="jump"><label for="jump-day">Day</label><input id="jump-day" type="number" min="1" max="84" required inputmode="numeric" value="${selected}"><button type="submit" class="secondary">Open lesson ${ico('arrow')}</button></form><div class="weeks">${weekNames.map((name,i)=>`<button data-do="week:${i}" class="${weekOf(selected)===i?'selected':''}"><small>${pad(i+1)} · ${levels[Math.floor(i/4)]}</small><b>${name}</b><span>Days ${7*i+1}–${7*i+7} · ${countDone(i)}/7 done</span></button>`).join('')}</div>`,'wide')
}
function chooseWeek(w){
  if(w<0||w>11)return
  let first=w*7+1
  selectDay(Array.from({length:7},(_,i)=>first+i).find(d=>!state.done.includes(d))||first)
}
function journey(){
  const w=weekOf(selected),item=D.journey[selected-1],done=state.done.includes(selected),resume=state.steps[selected]||0
  const points=[[48,25,48,30,55,34,21],[30,49,24,40,27,49,25],[44,22,32,52,40,22,35],[45,28,48,31,18,40,23]][w%4]
  const path=points.slice(1).reduce((p,y,i)=>p+` C${100*i+43} ${points[i]} ${100*i+57} ${y} ${100*i+100} ${y}`,'M0 '+points[0])
  const due=drill.dueCount()
  const entries=indexes(selected).map(i=>D.lessons[selected][i])
  const words=entries.filter(s=>s.type==='word').length
  const quizzes=entries.filter(s=>s.type==='quiz').length
  const status=resume?'In progress':done?'Completed':words?words+' words':'Review'
  const counts=[words?words+' words':'', quizzes?quizzes+(quizzes===1?' quiz':' quizzes'):'', 'Conversation'].filter(Boolean).join(' · ')
  return `<section class="map phase-${Math.floor(w/4)}" aria-label="Week ${w+1}">
    <div class="sky">
      <div class="map-tools"><button class="minibtn" aria-label="All weeks" data-do="weeks">${ico('grid')} All weeks</button>
      <button aria-label="Previous week" class="icon-btn" data-do="week:${w-1}" ${w===0?'disabled':''}>${ico('prev')}</button>
      <button aria-label="Next week" class="icon-btn" data-do="week:${w+1}" ${w===11?'disabled':''}>${ico('next')}</button></div>
      <div class="intro"><div class="eyebrow">Week ${pad(w+1)} <em>/ 12</em><i></i>${levels[Math.floor(w/4)]}</div>
      <h1>${weekNames[w]}</h1>
      <button class="stat" data-go="progress" title="See all 84 days"><span class="segments">${Array.from({length:7},(_,i)=>`<i class="${state.done.includes(w*7+i+1)?'on':''}"></i>`).join('')}</span>${countDone(w)} of 7 lessons</button></div>
      <div class="trail"><svg viewBox="0 0 600 100" preserveAspectRatio="none" aria-hidden="true"><path d="${path}" fill="none" stroke="#d0eaff" stroke-width="1.7" stroke-dasharray="3 6.2" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>
        ${points.map((y,i)=>{
          const d=w*7+i+1,s=D.journey[d-1],on=selected===d,past=state.done.includes(d)
          return `<button data-do="select:${d}" style="--x:${100*i/6}%;--y:${y}%" class="node ${on?'chosen':''} ${past?'done':''}" aria-pressed="${on}" aria-label="Day ${d} · ${esc(s.title)}${past?', completed':''}"><span class="orb">${past?ico('check'):i===6?ico('flag'):d}</span><span class="node-text">${esc(s.title)}</span></button>`
        }).join('')}
      </div>
    </div>
    <div class="peek" aria-live="polite"><div class="stamp">${ico(topics[(selected-1)%7])}</div>
      <div class="detail"><div class="eyebrow">Day ${pad(selected)}<span class="lesson-status ${resume||done?'persistent':''}">${status}</span></div>
      <h2>${esc(item.title)}</h2><p>${esc(item.subtitle)}</p><div class="lesson-facts">${esc(counts)}</div></div>
      <button class="primary" data-go="${dayID(selected)}">${resume?'Resume lesson':done?'Review lesson':'Begin lesson'} ${ico('arrow')}</button>
    </div>
  </section>
  <div class="access"><span>${ico('journey')} All 84 lessons are open.<span class="extra"> Start anywhere.</span></span><button class="textbtn" data-do="weeks">Jump to day ${ico('next')}</button></div>
  <div class="heading explore"><h2>Explore Auma</h2><button class="textbtn" data-go="progress">${state.done.length} / 84 days ${ico('next')}</button></div>
  <section class="portals home">
    ${portal('practice','cards','Practice',due?due+' due for review':'Review your words','mint')}
    ${portal('phrases','message','Phrasebook','Everyday expressions','blue')}
    ${portal('stories','book','Stories','Eight graded readings','violet')}
    ${portal('conversations','chat','Conversations','Practice both roles','peach')}
    ${portal('codex','codex','The Codex','How Auma works','teal')}
    ${portal('media','listen','Listen & watch','Podcast and film','rose')}
  </section>
  <div class="under"><button data-go="play">${ico('play')} Play the arcade ${ico('arrow')}</button><button data-go="vision">${ico('vision')} The vision behind Auma ${ico('arrow')}</button></div>`
}
function progress(){
 const n=state.done.length
 return `<div class="page">${back('journey')}<p class="eyebrow">Your progress</p><h1>${n} of 84 days</h1><p class="lead">${Object.keys(state.seen).length} words studied · ${state.stars.length} saved · ${drill.dueCount()} due for review</p>
 <section class="stack">${weekNames.map((title,i)=>`<div class="panel"><div class="heading"><b>${pad(i+1)} · ${title}</b><small>${countDone(i)} / 7</small></div>
 <div class="sevendays">${D.journey.slice(i*7,i*7+7).map(({title,dayNumber:d})=>`<button data-go="${dayID(d)}" title="${esc(title)}" class="${state.done.includes(d)?'done':state.steps[d]?'started':''}">${d}${state.done.includes(d)?ico('check'):''}</button>`).join('')}</div></div>`).join('')}</section>
 <p class="muted">Your progress stays with this copy of the app in this browser or Spatial profile. Progress from version 19.0 carries over.</p></div>`
}
