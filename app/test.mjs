// Run with Node 24 and jsdom 29. Test the distributable as a user would open it.
// jsdom lacks scrolling and modal methods. Simulate only their effects on focus-free UI state.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createRequire} from 'node:module'
import {bundle} from './build.mjs'

const {JSDOM, VirtualConsole}=createRequire(import.meta.url)('jsdom')
const html=readFileSync(new URL('Auma-Lingwa.html',import.meta.url),'utf8')
const canon=JSON.parse(readFileSync(new URL('../v19.1/auma-canon-v19.1.json',import.meta.url),'utf8'))
const key='auma.lingwa.v19.study'
const dayID=d=>'day-'+String(d).padStart(2,'0')

function open(t, {saved,day=21000,blocked=false,hash='',url='https://lingwa.invalid/'+hash}={}){
  const errors=[], requests=[], virtualConsole=new VirtualConsole()
  virtualConsole.on('jsdomError',error=>errors.push(error.message))
  const dom=new JSDOM(html,{
    url,runScripts:'dangerously',virtualConsole,
    beforeParse(w){
      w.scrollTo=()=>{}
      w.HTMLDialogElement.prototype.showModal ??= function(){this.open=true}
      w.HTMLDialogElement.prototype.close ??= function(){this.open=false}
      w.Date.now=()=>day*86400000
      w.fetch=w.navigator.sendBeacon=w.XMLHttpRequest.prototype.open=(url)=>requests.push(String(url))
      if(blocked) Object.defineProperty(w,'localStorage',{get(){throw Error('storage unavailable')}})
      else {
        w.localStorage.setItem('older-edition','unchanged')
        if(saved) w.localStorage.setItem(key,saved)
      }
    }
  })
  const w=dom.window, one=s=>w.document.querySelector(s), all=s=>[...w.document.querySelectorAll(s)]
  const text=s=>one(s)?.textContent.trim()
  const raw=()=>w.localStorage.getItem(key)
  const state=()=>JSON.parse(raw())
  const click=s=>{
    const button=one(s)
    assert.ok(button,'Missing control '+s)
    assert.ok(!button.disabled,'Inactive control '+s)
    button.click()
    assert.deepEqual(errors,[])
  }
  const act=id=>click('[data-do="'+id+'"]')
  const drill=id=>click('[data-drill="'+id+'"]')
  const input=(s,q)=>{
    one(s).value=q
    one(s).dispatchEvent(new w.Event('input',{bubbles:true}))
  }
  const go=id=>assert.equal(w.Lingwa.openRecord(id),true,id)
  t.after(()=>{
    try{
      assert.deepEqual(errors,[])
      assert.deepEqual(requests,[])
      if(!blocked) assert.equal(w.localStorage.getItem('older-edition'),'unchanged')
    }finally{w.close()}
  })
  assert.deepEqual(errors,[])
  assert.equal(w.Lingwa.edition,'canon-v19.1')
  return {w,one,all,text,click,go,act,drill,input,raw,state}
}

test('the shipped file reproduces the locked edition and navigation has no study side effects',t=>{
  assert.ok(html===bundle(),'Rebuild app/Auma-Lingwa.html')
  const {w,all,text,act,go,raw}=open(t)
  assert.equal(all('script[src], iframe, link[rel="stylesheet"], img:not([src^="data:"])').length,0)
  assert.equal(all('.node').length,7)
  act('weeks')
  assert.equal(all('.weeks button').length,12)
  act('week:11')
  act('select:84')
  assert.equal(text('.peek h2'),canon.journey[83].title)
  for(const item of canon.journey){
    go(dayID(item.dayNumber))
    assert.ok(text('#view').includes(item.title),item.title)
  }
  for(const id of ['day-00','day-85','day-2','nonexistent',null]){
    assert.equal(w.Lingwa.openRecord(id),false)
  }
  assert.ok(text('#view').includes(canon.journey[83].title))
  go('first-lesson')
  w.Lingwa.setActive(false)
  act('continue')
  w.Lingwa.setActive(true)
  assert.equal(raw(),null)
})

test('every map node opens without prerequisites, and previews follow the selected day',t=>{
  const ui=open(t)
  for(let d=84;d>=1;d--){
    if(d%7===0){
      ui.act('weeks')
      ui.act('week:'+Math.floor((d-1)/7))
    }
    ui.act('select:'+d)
    assert.equal(ui.text('.peek h2'),canon.journey[d-1].title)
    ui.click('.peek .primary')
    assert.ok(ui.text('#view').includes(canon.journey[d-1].title))
    ui.go('journey')
  }
  assert.equal(ui.raw(),null)
  ui.go('practice')
  ui.go('weeks')
  ui.act('week:11')
  ui.act('select:84')
  ui.go('practice')
  assert.match(ui.text('[data-drill="pick"]'),/Day 84/)
  ui.go('weeks')
  ui.input('#jump-day','82')
  ui.click('#jump button')
  assert.ok(ui.text('#view').includes(canon.journey[81].title))
  assert.equal(ui.raw(),null)
})

test('public routes, lexicon searches, history and offline links lead to the same records',t=>{
  const ui=open(t,{url:'https://auma.one/day/84'})
  assert.ok(ui.text('#view').includes(canon.journey[83].title))
  ui.go('journey')
  assert.equal(ui.w.location.pathname,'/')
  ui.go('day-02')
  assert.equal(ui.w.location.pathname,'/day/2')
  ui.w.history.replaceState(null,'','/lexicon?q=auma')
  ui.w.dispatchEvent(new ui.w.PopStateEvent('popstate'))
  assert.equal(ui.one('#query').value,'auma')
  assert.equal(ui.raw(),null)
  const local=open(t,{hash:'#day-84'})
  assert.ok(local.text('#view').includes(canon.journey[83].title))
  local.go('dictionary')
  assert.equal(local.w.location.hash,'#dictionary')
  assert.equal(local.one('link[rel="manifest"]'),null)
})

test('Day 1 resumes on reload, gives feedback and completes only through the finish button',t=>{
  const first=open(t)
  first.click('.peek .primary')
  first.act('continue')
  first.act('continue')
  const ui=open(t,{saved:first.raw()})
  ui.click('.peek .primary')
  let retried=false
  for(const step of canon.lessons[1].slice(2)){
    if(step.type==='word')assert.equal(ui.text('.bigword'),step.word)
    if(step.type==='explain')assert.equal(ui.text('.lessoncard h2'),step.title)
    if(step.type==='quiz'){
      assert.equal(ui.one('[data-do="continue"]').disabled,true)
      if(!retried){
        ui.act('pick:'+((step.correctIndex+1)%step.options.length))
        assert.equal(ui.all('.incorrect').length,1)
        ui.act('retry')
        retried=true
      }
      ui.act('pick:'+step.correctIndex)
      assert.ok(ui.text('.feedback').includes(step.explanation))
    }
    ui.act('continue')
  }
  assert.ok(retried)
  assert.equal(Object.keys(ui.state().seen).length,13)
  assert.deepEqual(ui.state().done,[])
  ui.act('reveal')
  assert.ok(ui.text('.lessoncard').includes(canon.practice_v19.partnerDays[0].model))
  ui.act('complete')
  assert.deepEqual(ui.state().done,[1])
  const again=open(t,{saved:ui.raw()})
  assert.equal(again.text('.peek h2'),canon.journey[1].title)
  assert.equal(again.all('.node.done').length,1)
})

test('optional Day 82, saved words and a scheduled review stay separate from previews',t=>{
  const ui=open(t,{hash:'#day-82'})
  assert.equal(ui.text('.lessoncard h2'),'Mathematics')
  ui.act('optional')
  assert.equal(ui.text('.lessoncard h2'),canon.lessons[82][0].title)
  ui.act('optional')
  assert.equal(ui.text('.lessoncard h2'),'Mathematics')
  ui.go('day-01')
  for(let i=0;i<3;i++)ui.act('continue')
  const token=canon.lessons[1][2].word
  ui.go('practice')
  assert.equal(ui.one('[data-drill="due"]'),null)
  const before=ui.raw()
  ui.drill('preview')
  ui.drill('reveal')
  ui.drill('got')
  assert.equal(ui.raw(),before)
  const next=open(t,{saved:before,day:21001})
  next.go('practice')
  next.drill('due')
  assert.equal(next.text('.face'),token)
  next.drill('reveal')
  next.drill('got')
  assert.deepEqual(next.state().reviews[token],{day:21001,stage:1})
  assert.deepEqual(next.state().done,[])
})

test('English and Auma lookup, saved word persistence, tutor clarification and private queries',t=>{
  const ui=open(t)
  ui.go('lexicon')
  ui.input('#query','dawn')
  ui.act('word:auma')
  assert.equal(ui.text('#modal-title'),'auma')
  ui.click('#modal [data-do="star:auma"]')
  assert.equal(ui.one('#modal .saveword').getAttribute('aria-pressed'),'true')
  assert.equal(ui.one('.wordrow .saveword').getAttribute('aria-pressed'),'true')
  assert.match(ui.text('[data-do="filterStars"]'),/Saved · 1/)
  ui.act('close')
  assert.deepEqual(ui.state().stars,['auma'])
  const next=open(t,{saved:ui.raw()})
  next.go('dictionary')
  next.input('#query','auma')
  next.act('filterStars')
  assert.equal(next.all('.wordrow').length,1)
  assert.equal(next.one('.wordrow .saveword').getAttribute('aria-pressed'),'true')
  next.act('word:auma')
  next.click('#modal [data-do="star:auma"]')
  assert.equal(next.one('#modal .saveword').getAttribute('aria-pressed'),'false')
  assert.match(next.text('[data-do="filterStars"]'),/Saved · 0/)
  next.act('close')
  assert.equal(next.all('.wordrow').length,0)
  const before=next.raw()
  next.click('#ask')
  next.act('ask:we')
  assert.match(next.text('#reply'),/listener/)
  assert.match(next.text('#reply'),/mili/)
  next.input('#question','private sample')
  next.click('#tutor-form button')
  assert.ok(next.text('#reply'))
  assert.equal(next.raw(),before)
})

test('reading, conversations, Codex, Vision and external media are available on demand',t=>{
  const ui=open(t)
  for(const [page,n] of [['stories',8],['conversations',16]]){
    ui.go(page)
    assert.equal(ui.all('[data-drill^="open-"]').length,n)
    for(let i=0;i<n;i++){
      ui.drill('open-'+i)
      assert.ok(ui.all('.reader details').length)
      ui.drill('english')
      assert.equal(ui.all('.reader details:not([open])').length,0)
      ui.drill('hub')
    }
  }
  ui.go('phrases')
  assert.equal(ui.all('.drill article').length,14)
  for(const [page,n] of [['codex',11],['vision',4]]){
    ui.go(page)
    const chapters=ui.all('.chapters button').map(b=>b.dataset.go)
    assert.equal(chapters.length,n)
    for(const id of chapters){
      ui.go(id)
      assert.ok(ui.text('.article'))
    }
  }
  ui.go('media')
  const links=ui.all('main a').map(a=>a.href)
  assert.ok(links.includes('https://www.aumara.xyz/assets/auma/grammar-prevents-lying.m4a'))
  assert.ok(links.includes('https://www.youtube.com/watch?v=mcX1OF7fEas'))
  assert.equal(ui.raw(),null)
})

test('session-only lessons work when browser storage is unavailable',t=>{
  const ui=open(t,{blocked:true})
  ui.go('day-03')
  ui.act('continue')
  ui.go('journey')
  assert.match(ui.text('#save-state'),/session/i)
  assert.match(ui.text('.peek .primary'),/resume/i)
})

test('all 1,649 steps reach their own partner exercise, including the opt-in material',t=>{
  const ui=open(t)
  let cards=0, quizzes=0, steps=0
  for (let d=1;d<=84;d++){
    ui.go(dayID(d))
    if(d===82)ui.act('optional')
    for(const step of canon.lessons[d]){
      if(step.type==='quiz'){
        ui.act('pick:'+step.correctIndex)
        assert.equal(ui.all('.correct').length,1)
        quizzes++
      }
      if(step.type==='word'){
        assert.equal(ui.text('.bigword'),step.word)
        cards++
      }
      ui.act('continue')
      steps++
    }
    ui.act('reveal')
    assert.ok(ui.text('main').includes(canon.practice_v19.partnerDays[d-1].model))
    ui.act('complete')
  }
  assert.deepEqual({steps,cards,quizzes},{steps:1649,cards:985,quizzes:384})
  assert.equal(ui.state().done.length,84)
  assert.equal(Object.keys(ui.state().seen).length,984)
})

test('the web and offline arcade open the three setups without granting points or losing study data',t=>{
  const ui=open(t,{url:'https://auma.one/juga'})
  const game=key=>ui.click('[data-game="'+key+'"]')
  for(const [id,total] of [['nume',12],['stroop',7],['stela',48]]){
    ui.click('main [data-go="'+id+'"]')
    assert.equal(ui.w.location.pathname,'/juga/'+id)
    game('level:2')
    assert.equal(ui.all('.jg-study dt').length,total)
    assert.equal(ui.one('[data-game="start"]').disabled,false)
    assert.equal(ui.raw(),null)
    ui.go('play')
  }
  const study={day:21,done:[10],steps:{21:1},stars:['auma']}
  ui.w.localStorage.setItem(key,JSON.stringify(study))
  game('sound')
  for(const [k,v] of Object.entries(study)) assert.deepEqual(ui.state()[k],v)
  assert.equal(ui.state().arcade.sound,true)
  assert.equal(ui.state().arcade.lumo,0)
  const copy=open(t,{hash:'#stela',saved:ui.raw()})
  assert.equal(copy.text('h1'),'Stela Match')
  copy.click('[data-game="start"]')
  assert.equal(copy.all('.jg-cards button').length,8)
  assert.equal(copy.w.document.activeElement,copy.one('[data-game="flip:0"]'))
  copy.w.document.activeElement.dispatchEvent(new copy.w.KeyboardEvent('keydown',{key:'ArrowDown',bubbles:true}))
  assert.equal(copy.w.document.activeElement,copy.one('[data-game="flip:4"]'))
  copy.click('[data-game="flip:4"]')
  copy.go('day-12')
  copy.act('continue')
  assert.equal(copy.state().arcade.sound,true)
  copy.go('stela')
  assert.ok(copy.one('[data-game="resume"]'))
  copy.click('[data-game="resume"]')
  assert.equal(copy.all('.jg-exposed').length,1)
  copy.click('[data-game="pause"]')
  copy.click('[data-game="setup"]')
  assert.equal(copy.state().arcade.lumo,0)
})

test('number mistakes are explained in both directions and retries never award a second score',t=>{
  const ui=open(t,{url:'https://auma.one/juga/nume'})
  const game=key=>ui.click('[data-game="'+key+'"]')
  const words='nula un du tri fo han sisa seti soka suna des'.split(' ')
  const solve=(miss=false)=>{
    const prompt=ui.text('.jg-question strong')
    const answer=words.includes(prompt)?String(words.indexOf(prompt)):words[+prompt]
    const options=ui.all('.jg-options b').map(b=>b.textContent)
    assert.ok(options.includes(answer))
    game('choose:'+options.findIndex(x=>miss?x!==answer:x===answer))
  }
  let clock=0
  ui.w.performance.now=()=>clock
  assert.match(ui.text('.jg-config'),/60 seconds/)
  assert.equal(ui.one('[data-game^="pace:"]'),null)
  game('start')
  assert.equal(ui.text('.jg-time span'),'1:00')
  for(let i=0;i<26;i++){
    const before=ui.text('.jg-question strong')
    clock+=2000
    solve(i===0||i===9)
    assert.notEqual(ui.text('.jg-question strong'),before)
    assert.ok(ui.text('.jg-note').includes('means'))
    assert.equal(ui.all('.jg-options button:enabled').length,4)
    assert.equal(ui.one('[data-game="next"]'),null)
    assert.equal(ui.text('.jg-meter b'),String(i+1))
    assert.equal(ui.raw(),null)
  }
  assert.equal(ui.text('.jg-time span'),'0:08')
  assert.ok(ui.one('.jg-time.is-low'))
  clock=60000
  solve()
  assert.equal(ui.text('.jg-summary h2'),'Time’s up')
  assert.match(ui.text('.jg-summary'),/24 correct · 26 answered · 92% accuracy/)
  assert.equal(ui.all('.jg-problem').length,2)
  const original=ui.state().arcade
  assert.equal(original.lumo,340)
  game('retry')
  solve()
  assert.equal(ui.one('[data-game="next"]'),null)
  clock+=500
  solve()
  assert.equal(ui.text('.jg-summary h2'),'Perfect round')
  assert.deepEqual(ui.state().arcade,original)
  game('again')
  assert.equal(ui.text('.jg-meter b'),'0')
  assert.equal(ui.text('.jg-time span'),'1:00')
  ui.go('play')
  const next=open(t,{saved:ui.raw(),hash:'#play'})
  assert.match(next.text('.jg-ledger'),/340 lumo/)
  assert.match(next.text('.jg-ledger'),/1 round played/)
})

for(const id of ['stroop','nume'])test(id+' finishes on the clock without an answer or a final tap',t=>{
  const ui=open(t,{hash:'#'+id})
  let current=400,tick
  ui.w.performance.now=()=>current
  ui.w.setTimeout=fn=>{tick=fn;return 1}
  ui.click('[data-game="start"]')
  current+=60000
  tick()
  assert.equal(ui.text('.jg-summary h2'),'Time’s up')
  assert.match(ui.text('.jg-summary'),/0 correct · 0 answered/)
  assert.equal(ui.one('.jg-review'),null)
  assert.equal(ui.one('[data-game="retry"]'),null)
  assert.equal(ui.state().arcade.lumo,0)
  assert.equal(ui.state().arcade.records[id+'-0-s60'].rounds,1)
  const stale=tick
  ui.click('[data-game="again"]')
  stale()
  assert.equal(ui.text('.jg-time span'),'1:00')
  assert.equal(ui.state().arcade.records[id+'-0-s60'].rounds,1)
})

test('clock expiration, visibility and audio cleanup survive navigation with storage blocked',t=>{
  const ui=open(t,{hash:'#stela',blocked:true})
  let clock=0,closed=0
  ui.w.performance.now=()=>clock
  ui.w.AudioContext=class{
    close(){closed++;return Promise.resolve()}
    createOscillator(){throw Error('muted device')}
  }
  const game=key=>ui.click('[data-game="'+key+'"]')
  game('pace:1')
  game('sound')
  game('start')
  game('flip:0')
  clock=15000
  ui.w.document.dispatchEvent(new ui.w.Event('visibilitychange'))
  assert.equal(closed,1)
  assert.ok(ui.one('[data-game="resume"]'))
  clock=92000
  game('resume')
  assert.equal(ui.text('.jg-time span'),'45s')
  clock+=45000
  game('flip:1')
  assert.equal(ui.text('.jg-summary h2'),'Time’s up')
  assert.match(ui.text('#save-state'),/Session only/)
  ui.go('play')
  assert.equal(closed,2)
  assert.match(ui.text('.jg-ledger'),/1 round played/)
  ui.w.dispatchEvent(new ui.w.Event('pagehide'))
  assert.equal(closed,2)
})

test('progress saved in 19.0 survives the five spelling changes, and an old spelling still finds its word',t=>{
  const old={day:5,done:[4],stars:['pika','auma'],seen:{pika:20990,suko:20991},reviews:{pika:{stage:1,day:21000}}}
  const ui=open(t,{saved:JSON.stringify(old)})
  ui.go('dictionary')
  ui.input('#query','pika')
  assert.equal(ui.text('.wordrow b'),'mikro')
  ui.go('tutor')
  ui.act('ask:auma')
  ui.go('day-04')
  ui.act('continue')
  const {stars,seen,reviews}=ui.state()
  assert.deepEqual(stars,['mikro','auma'])
  assert.deepEqual([seen.mikro,seen.juisi,seen.pika],[20990,20991,undefined])
  assert.deepEqual(reviews.mikro,{stage:1,day:21000})
})

test('the Codex opens with the sixteen rules from the edition',t=>{
  const ui=open(t)
  ui.go('codex-foundation')
  for(const rule of canon.foundation.rules) assert.ok(ui.text('#view').includes(rule.title),rule.id)
})
