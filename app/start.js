const destinations=['journey','practice','phrases','stories','conversations','dictionary','codex','vision','media','tutor','progress','about','play',...gameIds,'weeks',...D.book.codex.map(x=>x.id),...D.book.vision.map(x=>x.id)]
// Only auma.one serves real course paths. Downloaded copies use fragments,
// and the Spatial adapter owns its own history.
const webPaths={journey:'/',practice:'/practice',dictionary:'/lexicon',codex:'/codex',vision:'/vision',phrases:'/parla',play:'/juga',stroop:'/juga/stroop',nume:'/juga/nume',stela:'/juga/stela'}
const nativePaths=/^(www\.)?auma\.one$/.test(location.hostname)
if(nativePaths&&!window.LingwaSpatial?.embedded){
  const manifest=document.createElement('link')
  manifest.rel='manifest'
  manifest.href='/manifest.webmanifest'
  document.head.append(manifest)
}
function fromAddress(){
  const path=location.pathname.replace(/\/$/,'')||'/'
  const match=/^\/day\/(\d{1,2})$/.exec(path)
  const id=location.hash.slice(1) || (match?dayID(Number(match[1])):Object.keys(webPaths).find(k=>webPaths[k]===path))
  if(!go(id,false))go('journey',false)
  if(page==='dictionary'){
    lexQuery=(new URLSearchParams(location.search).get('q')||'').slice(0,100)
    $('#query').value=lexQuery
    paintWords()
  }
}
function syncRoute(id,d){
  if(window.LingwaSpatial?.embedded||!['http:','https:','file:'].includes(location.protocol))return
  const url=nativePaths?(d?'/day/'+d:webPaths[id]||'/#'+id):'#'+id
  try{
    if(new URL(url,location.href).href!==location.href)history.pushState(null,'',url)
  }catch{} // A file viewer may disable history. In-app navigation still works.
}
function go(id,updateAddress=true){
  const aliases=new Map([['first-lesson','day-01'],['lexicon','dictionary'],['podcast','media'],['esperanto','media']])
  id=aliases.get(id)||id
  if(typeof id!=='string')return false
  const d=/^day-\d{2}$/.test(id)?Number(id.slice(4)):0
  if(!destinations.includes(id)&&!dayOK(d))return false
  if(modal.open)modal.close()
  if(page==='play'||gameIds.includes(page))juga.suspend()
  if(id==='weeks'){if(page!=='journey')go('journey',updateAddress);showWeeks();return true}
  if(d)startDay(d)
  if(['practice','conversations','stories','phrases'].includes(id))drill.reset()
  if(id==='dictionary'){onlyStars=false;lexLimit=32;lexQuery=''}
  if(id==='tutor'){
    const source=page.startsWith('day-')&&!finished?D.lessons[lessonDay][step]:null
    tutorQuery=source?.word||''
  }
  page=id
  if(updateAddress)syncRoute(id,d)
  repaint()
  return true
}
function repaint(keep=false){
  const y=window.scrollY
  const tab=page.startsWith('day-')||['progress','about'].includes(page)?'journey':
    gameIds.includes(page)?'play':['phrases','conversations','stories'].includes(page)?'practice':
    page.startsWith('codex')?'codex':page==='media'||page.startsWith('vision')?'vision':page
  $('nav').innerHTML=nav.map(([id,name,icon])=>`<button data-go="${id}" ${tab===id?'aria-current="page"':''}>${ico(icon)}${name}</button>`).join('')
  $('#ask').classList.toggle('on',page==='tutor')
  const pages={journey,progress,dictionary,tutor,media,about}
  view.innerHTML=page==='play'||gameIds.includes(page)?juga.render(page):page.startsWith('day-')?lesson():pages[page]?pages[page]():['codex','vision'].includes(page)?shelf(page):/^(codex|vision)-/.test(page)?chapter(page):drill.render(page)
  if(page==='dictionary')paintWords()
  if(page==='tutor'&&tutorQuery)askLocal(tutorQuery)
  document.title='Auma Lingwa · '+(page.startsWith('day-')?'Day '+lessonDay+' · '+D.journey[lessonDay-1].title:page==='journey'?'19.1':view.querySelector('h1')?.textContent||page)
  if(!keep){view.focus({preventScroll:true});window.scrollTo(0,0)}
  else window.scrollTo(0,y)
}
function act(action,b){
  const [name,arg]=action.split(':')
  switch(name){
    case 'close':modal.close();break
    case 'weeks':showWeeks();break
    case 'week':chooseWeek(+arg);break
    case 'select':selectDay(+arg);break
    case 'continue':changeStep(1);break
    case 'previous':changeStep(-1);break
    case 'optional':switchOptional();break
    case 'pick':if(pick===null){pick=+arg;repaint(true)}break
    case 'retry':pick=null;repaint(true);break
    case 'reveal':endShown=true;repaint(true);break
    case 'complete':finish();break
    case 'star':toggleWord(arg,b);break
    case 'word':showWord(arg);break
    case 'home':selected=state.day;go('journey');break
    case 'filterStars':onlyStars=!onlyStars;lexLimit=32;repaint(true);break
    case 'more':lexLimit+=40;paintWords();break
    case 'ask':askLocal(arg);break
  }
}
document.addEventListener('click',e=>{
  if(e.target===modal){
    const r=modal.getBoundingClientRect()
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)modal.close()
    return
  }
  const b=e.target.closest('button')
  if(!b||b.disabled||!active)return
  if(b.dataset.go)go(b.dataset.go)
  else if(b.dataset.do)act(b.dataset.do,b)
  else if(b.dataset.game)juga.click(b.dataset.game)
  else if(b.dataset.drill)drill.click(b.dataset.drill)
})
document.addEventListener('input',e=>{
  if(e.target.id==='query'){lexQuery=e.target.value;lexLimit=32;paintWords()}
})
document.addEventListener('submit',e=>{
  e.preventDefault()
  if(e.target.id==='tutor-form')askLocal($('#question').value)
  if(e.target.id==='jump'){
    const d=Number($('#jump-day').value)
    if(dayOK(d))go(dayID(d))
  }
})
document.addEventListener('keydown',e=>{
  if(!active||modal.open||e.altKey||e.metaKey||e.ctrlKey||e.repeat||e.target.matches?.('input,textarea'))return
  if(gameIds.includes(page))return juga.keys(e)
  if(!page.startsWith('day-'))return
  if(e.key==='Escape')go('journey')
  else if(e.key==='ArrowRight')view.querySelector('[data-do="continue"]')?.click()
  else if(e.key==='ArrowLeft')view.querySelector('[data-do="previous"]')?.click()
  else if(/^[123]$/.test(e.key))view.querySelector(`[data-do="pick:${+e.key-1}"]`)?.click()
})
$('#ask').innerHTML=ico('spark')+'Ask Auma'
if(window.LingwaSpatial?.embedded)document.documentElement.classList.add('spatial')
stamp()
fromAddress()
window.addEventListener('popstate',fromAddress)
window.Lingwa=Object.freeze({
  openRecord:id=>go(id),
  setActive(value){active=!!value;if(!active){juga.suspend();clearTimeout(noticeTimer);$('#notice').textContent=''}},
  edition:'canon-v19.1'
})
