const destinations=['journey','practice','phrases','stories','conversations','dictionary','codex','vision','media','tutor','progress','about','play','weeks',...D.book.codex.map(x=>x.id),...D.book.vision.map(x=>x.id)]
function go(id){
  const aliases=new Map([['first-lesson','day-01'],['lexicon','dictionary'],['podcast','media'],['esperanto','media']])
  id=aliases.get(id)||id
  if(typeof id!=='string')return false
  const d=/^day-\d{2}$/.test(id)?Number(id.slice(4)):0
  if(!destinations.includes(id)&&!dayOK(d))return false
  if(modal.open)modal.close()
  if(id==='weeks'){showWeeks();return true}
  if(d)startDay(d)
  if(['practice','conversations','stories','phrases'].includes(id))drill.reset()
  if(id==='dictionary'){onlyStars=false;lexLimit=32;lexQuery=''}
  if(id==='tutor'){
    const source=page.startsWith('day-')&&!finished?D.lessons[lessonDay][step]:null
    tutorQuery=source?.word||''
  }
  page=id
  repaint()
  return true
}
function repaint(keep=false){
  const y=window.scrollY
  const tab=page.startsWith('day-')||['progress','about'].includes(page)?'journey':
    ['phrases','conversations','stories','play'].includes(page)?'practice':
    page.startsWith('codex')?'codex':page==='media'||page.startsWith('vision')?'vision':page
  $('nav').innerHTML=nav.map(([id,name,icon])=>`<button data-go="${id}" ${tab===id?'aria-current="page"':''}>${ico(icon)}${name}</button>`).join('')
  $('#ask').classList.toggle('on',page==='tutor')
  const pages={journey,progress,dictionary,tutor,media,play:arcade,about}
  view.innerHTML=page.startsWith('day-')?lesson():pages[page]?pages[page]():['codex','vision'].includes(page)?shelf(page):/^(codex|vision)-/.test(page)?chapter(page):drill.render(page)
  if(page==='dictionary')paintWords()
  if(page==='tutor'&&tutorQuery)askLocal(tutorQuery)
  document.title='Auma Lingwa · '+(page.startsWith('day-')?'Day '+lessonDay+' · '+D.journey[lessonDay-1].title:page==='journey'?'V19':view.querySelector('h1')?.textContent||page)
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
  else if(b.dataset.drill)drill.click(b.dataset.drill)
})
document.addEventListener('input',e=>{
  if(e.target.id==='query'){lexQuery=e.target.value;lexLimit=32;paintWords()}
})
document.addEventListener('submit',e=>{
  e.preventDefault()
  if(e.target.id==='tutor-form')askLocal($('#question').value)
})
document.addEventListener('keydown',e=>{
  if(!active||modal.open||e.altKey||e.metaKey||e.ctrlKey||e.repeat||e.target.matches('input,textarea'))return
  if(!page.startsWith('day-'))return
  if(e.key==='Escape')go('journey')
  else if(e.key==='ArrowRight')view.querySelector('[data-do="continue"]')?.click()
  else if(e.key==='ArrowLeft')view.querySelector('[data-do="previous"]')?.click()
  else if(/^[123]$/.test(e.key))view.querySelector(`[data-do="pick:${+e.key-1}"]`)?.click()
})
$('#ask').innerHTML=ico('spark')+'Ask Auma'
if(window.LingwaSpatial?.embedded)document.documentElement.classList.add('spatial')
stamp()
if(!go(location.hash.slice(1)))go('journey')
window.addEventListener('hashchange',()=>{if(!location.hash)go('journey');else go(location.hash.slice(1))})
window.Lingwa=Object.freeze({
  openRecord:go,
  setActive(value){active=!!value;if(!active){clearTimeout(noticeTimer);$('#notice').textContent=''}},
  edition:'canon-v19'
})
