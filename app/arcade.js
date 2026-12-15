// The arcade runs in the same document as the lessons, including offline.
const juga=(()=>{
  const deck=makeDeck(D.vocab)
  const names=['Easy','Standard','Expert']
  const games={
    stroop:{name:'Stroop of Light',tone:'mint',type:'Color',icon:'sun',
      intro:'Read the Auma word. The ink can fool you.',
      sample:'roja',hint:'Choose red, even when the letters are blue.',
      ranges:['4 colors','6 colors','7 colors · ink always differs']},
    nume:{name:'Nume Rush',tone:'peach',type:'Numbers',icon:'bolt',
      intro:'Switch between digits and Auma number words.',
      sample:'fo-des-du',hint:'Four tens and two make 42. Try it both ways.',
      ranges:['0 to 10','0 to 20 and multiples of ten','0 to 100 · close answers']},
    stela:{name:'Stela Match',tone:'violet',type:'Memory',icon:'cards',
      intro:'Flip the stars and pair each word with its meaning.',
      sample:'lumo',hint:'Match lumo with light. Each pair has one card in each language.',
      ranges:['4 pairs · Week 1','6 pairs · Weeks 2–4','8 pairs · Weeks 5–12']}
  }
  const sessions=new Map()
  const config=Object.fromEntries(gameIds.map(id=>[id,{level:0,timed:id!=='stela'}]))
  const art=id=>`<span class="jg-art jg-${id}" aria-hidden="true"></span>`
  const act=(key,text,cls='secondary',attr='')=>`<button class="${cls}" data-game="${key}" ${attr}>${text}</button>`
  const score=n=>`<span class="jg-lumo">${ico('spark')} ${n} lumo</span>`
  const tidy=(n,s)=>n+' '+s+(n===1?'':'s')
  const record=(id,level,timed)=>state.arcade.records[gameKey(id,level,timed)]
  const saved=id=>Object.entries(state.arcade.records).filter(([key])=>key.startsWith(id+'-')&&(id==='stela'||key.endsWith('-s'+sprintSeconds))).map(([,row])=>row)
  const rounds=rows=>rows.reduce((n,v)=>n+v.rounds,0)
  function sound(){
    const on=state.arcade.sound
    return act('sound',ico('volume')+'Sound '+(on?'on':'off'),'jg-sound','aria-pressed="'+on+'"')
  }
  function hub(){
    return `<section class="page jg jg-hub">
      <div class="heading"><div class="eyebrow">${ico('play')} Juga · Play</div>${sound()}</div>
      <h1>The arcade of light</h1>
      <p class="lead">Race the clock in two 60-second sprints, or match pairs at your own pace.</p>
      <div class="jg-portals">${gameIds.map(id=>{
        const item=games[id],r=sessions.get(id),list=saved(id)
        const next=r?.paused?'Resume round':r?.phase==='done'?'View results':'Play'
        return `<button data-go="${id}" class="jg-portal ${item.tone}" aria-label="${item.name}">
          ${art(id)}<span class="jg-body">
          <span class="eyebrow">${ico(item.icon)} ${item.type}${id==='stela'?'':' · 60 seconds'}</span>
          <strong>${item.name}</strong><span>${item.intro}</span>
          <span class="jg-link"><span>${next} ${ico('arrow')}</span><small>${list.length?'Best · '+Math.max(...list.map(x=>x.best))+' lumo':id==='stela'?'4–8 pairs':'60 seconds'}</small></span>
          </span></button>`
      }).join('')}</div>
      <div class="jg-ledger">${score(state.arcade.lumo)} <span>${tidy(rounds(Object.values(state.arcade.records)),'round')} played</span>
        <details><summary>How scoring works</summary>
        <p>Earn 10 lumo per correct answer or matched pair. A streak of three or more gives 5 extra for every hit from the third onward. Each game, level and clock setting keeps its own best score.</p>
        <p>Only completed rounds count. Arcade points stay in V19 on this device. You can replay mistakes freely without earning extra points or changing your lesson progress.</p></details></div>
      </section>`
  }
  function guide(id,level){
    const words=deck.guide(id,level)
    return `<details class="jg-study"><summary>Study first · ${words.length} ${id==='nume'?'number words':'words'}</summary>
      <dl>${words.map(({word,meaning,ink})=>`<div><dt>${ink?`<i style="background:${ink}"></i>`:''}${esc(word)}</dt><dd>${esc(meaning)}</dd></div>`).join('')}</dl>
      ${id==='nume'&&level?'<p>After ten, put the tens before des and the ones after it. For 11–19, start with des. For example, des-du is 12 and du-des is 20.</p>':''}</details>`
  }
  function setup(id){
    const g=games[id],{level,timed}=config[id],row=record(id,level,timed)
    const memory=id==='stela'
    const choices=(label,key,options,value)=>`<div class="jg-select" role="group" aria-label="${label}">
      ${options.map((opt,i)=>act(key+':'+i,opt,'','aria-pressed="'+(i===value)+'"')).join('')}</div>`
    return `<div class="jg-setup"><div class="jg-demo">${art(id)}
      <div><p class="eyebrow">Try this</p><strong>${g.sample}</strong><p>${g.hint}</p></div></div>
      <div class="jg-config"><h1>${g.name}</h1><p>${g.intro}</p>
      <h3>Level</h3>${choices('Level','level',names,level)}
      <small>${g.ranges[level]}</small>
      ${memory?`<h3>Pace</h3>${choices('Pace','pace',['Untimed','Timed'],Number(timed))}
      <small>${timed?gameTime(id,level)+' seconds per board':'Find every pair at your own pace.'}</small>`:
      `<div class="jg-rules"><b>${ico('clock')} 60 seconds</b><p>Get as many right as you can. Every answer brings up the next question instantly.</p></div>`}
      <div class="jg-start">${act('start',(memory?'Start game':'Start 60s sprint')+' '+ico('arrow'),'primary')}
      <small>${row?'Best · '+row.best+' lumo'+(memory?'':'<br>Most correct · '+row.mostCorrect):memory?tidy(4+level*2,'pair'):'10 lumo per hit<br>+5 from streak 3'}</small></div>
      </div></div>${guide(id,level)}`
  }
  function clockText(ms){
    const seconds=Math.ceil(ms/1000)
    return Math.floor(seconds/60)+':'+pad(seconds%60)
  }
  function progressBar(r){
    if(r.speed)return `<div class="jg-sprint">
      <div class="jg-time" role="timer" aria-label="Time left"><i></i><span>${clockText(r.limit)}</span></div>
      <div class="jg-meter">
        <span><b>${r.history.length}</b>Answered</span><span><b>${r.correct}</b>Correct</span>
        <span><b>${r.streak}</b>Streak</span><span class="jg-lumo"><b>${r.score}</b> lumo</span>
      </div></div>`
    const completed=r.memory?r.pairs.size:r.history.length
    const n=r.items.length
    const info=r.memory?completed+' / '+n+' pairs · '+tidy(r.moves,'move'):
      'Retry '+(completed+1)+' of '+n
    return `<div class="jg-meter"><span>${info}</span>
      <span>${ico('bolt')} ${r.streak} streak</span>${r.review?'<span>Unscored</span>':score(r.score)}</div>
      <div class="jg-track" aria-hidden="true">${r.items.map((_,i)=>
        `<i class="${i<completed?(r.memory||r.history[i].ok?'jg-win':'jg-miss'):i===completed?'jg-now':''}"></i>`).join('')}</div>`
  }
  function question(r){
    const last=r.history.at(-1),q=r.items[r.history.length]
    const label=r.id==='stroop'?'What color does the word mean?':q.prompt.match(/^\d/) ? 'How do you write it in Auma?' : 'Which number is this?'
    const feedback=last?.ok?'Correct'+(r.review?'':' · +'+(r.streak>=3?15:10)):'Miss'
    return `<div class="jg-question">
      <p>${label}</p><strong aria-live="polite" style="color:${q.ink||'var(--tone)'}" lang="und">${esc(q.prompt)}</strong></div>
      <div class="jg-options">${q.choices.map(({label,ink},i)=>{
        const chip=ink?`<i style="background:${ink}"></i>`:''
        return act('choose:'+i,`<kbd>${i+1}</kbd>${chip}<b>${esc(label)}</b>`,'')
      }).join('')}</div>
      <div class="jg-note" role="status">${last?`<p><b class="${last.ok?'accent':'jg-correction'}">${ico(last.ok?'check':'x')} ${feedback}</b> ${esc(last.question.explain)}</p>`:
        '<small>Choose an answer<span class="key-tip"> or press 1–4</span>.</small>'}</div>`
  }
  function board(r){
    const first=r.cards[r.open[0]],second=r.cards[r.open[1]]
    const hit=second&&first.pair===second.pair
    const guide=second?(hit?esc(r.items[first.pair].word)+' · '+esc(r.items[first.pair].meaning):'Different cards. Remember their places.'):
      first?'Find its '+(first.lang==='English'?'Auma':'English')+' match.':'Flip a card. Find the matching translation.'
    return `<div class="jg-guide" role="status">${guide}</div>
      <div class="jg-cards">${r.cards.map(({pair,label,lang},i)=>{
        const matched=r.pairs.has(pair),open=r.open.includes(i),show=matched||open
        const content=show?`<small>${lang}</small><b>${esc(label)}</b>`:`<small>${i+1}</small>${ico('spark')}`
        const name='Card '+(i+1)+(show?', '+lang+', '+esc(label)+(matched?', matched':''):', face down')
        return act('flip:'+i,content,matched?'jg-paired':open?'jg-exposed':'jg-hidden',
          `aria-label="${name}" ${matched||open||second?'disabled':''}`)
      }).join('')}</div>`
  }
  function result(r){
    const mistakes=r.history.filter(h=>!h.ok)
    const attempts=r.history.length
    const accuracy=attempts?Math.round(100*r.correct/attempts)+'% accuracy':'No answers yet'
    const title=r.expired?'Time’s up':r.correct===r.items.length?(r.memory?'All pairs found':'Perfect round'):'Round complete'
    const review=r.memory?r.items.map(({word,meaning},i)=>`<li>${ico(r.pairs.has(i)?'check':'book')}<b>${esc(word)}</b> ${esc(meaning)}</li>`):
      r.history.map(h=>`<li class="${h.ok?'':'jg-problem'}">${ico(h.ok?'check':'x')}<span>${esc(h.question.explain)}
      ${h.ok?'':`<small>${h.choice?'You chose '+esc(h.choice):'Out of time'}</small>`}</span></li>`)
    return `<div class="jg-summary">
      <div class="eyebrow">${ico('spark')} ${r.review?'Review':r.personalBest?'New personal best':'Results'}</div>
      <h2>${title}</h2>${r.speed?`<p>${r.correct} correct · ${attempts} answered · ${accuracy}</p>
        <p class="jg-last">Best streak ${r.peak} · Personal best ${state.arcade.records[r.key]?.best??r.score} lumo</p>`:
        `<p>${r.correct} / ${r.items.length} ${r.memory?'pairs · '+tidy(r.moves,'move'):'correct'} · Best streak ${r.peak}</p>`}
      ${r.review?`<p class="jg-last">${esc(r.history.at(-1).question.explain)}</p>`:score('+'+r.score)}
      <div class="jg-actions">${act('again','Play again '+ico('repeat'),'primary')}
      ${mistakes.length?act('retry','Retry missed ('+mistakes.length+')'):''}
      ${act('setup','Change settings')}</div></div>
      ${review.length?`<details class="jg-review" ${mistakes.length||r.memory&&r.expired?'open':''}><summary>${r.memory?'Word pairs':'Review answers'}</summary><ul>${review.join('')}</ul></details>`:''}`
  }
  function screen(id){
    const r=sessions.get(id),g=games[id],live=r&&r.phase!=='done'
    let content
    if(!r)content=setup(id)
    else{
      const title=`<div class="heading"><div><div class="eyebrow">${r.review?'Retry':names[r.level]+' · '+(r.speed?'60-second sprint':r.timed?'Timed':'Untimed')}</div>
      <h1>${g.name}</h1></div>${live&&!r.paused?act('pause','Pause','secondary'):''}</div>`
      content=title+(r.paused?`<div class="jg-summary"><h2>Round paused</h2>${r.speed?`<p>${clockText(r.saved)} left · ${r.correct} correct · ${r.score} lumo</p>`:''}<p>Your place is saved while this page stays open.</p>
        <div class="jg-actions">${act('resume','Resume '+ico('arrow'),'primary') }${act('setup','Discard round')}</div></div>`:
        live?`${progressBar(r)}${r.timed&&r.memory?'<div class="jg-time"><i></i><span></span></div>':''}
        ${r.memory?board(r):question(r)}`:result(r))
    }
    return `<section class="page jg jg-game ${g.tone} ${r?'in-game':''}"><div class="heading jg-bar">${back('play','Arcade') }${sound()}</div>${content}</section>`
  }
  function render(id){return id==='play'?hub():screen(id)}
  // A single timer belongs to the visible round. Use actual deadlines,
  // so a slow device never awards a late hit or skips unshown questions.
  let timer=0,audio=null
  const now=()=>performance.now()
  function quiet(){
    const a=audio
    audio=null
    if(a)try{a.close().catch(()=>{})}catch{}
  }
  function soundReady(){
    if(!state.arcade.sound||!window.AudioContext)return
    try{
      audio??=new AudioContext()
      if(audio.state==='suspended')audio.resume().catch(()=>{})
    }catch{}
  }
  function chime(hit,end=false){
    if(!audio||!state.arcade.sound)return
    try{
      const t=audio.currentTime
      for(const [i,f] of (end?[392,494,587]:hit?[494,659]:[247]).entries()){
        const a=t+i*.075,n=audio.createOscillator(),v=audio.createGain()
        n.frequency.value=f
        v.gain.setValueAtTime(0,a)
        v.gain.linearRampToValueAtTime(.038,a+.011)
        v.gain.exponentialRampToValueAtTime(.0001,a+.23)
        n.connect(v).connect(audio.destination)
        n.onended=()=>{n.disconnect();v.disconnect()}
        n.start(a);n.stop(a+.25)
      }
    }catch{}
  }
  function schedule(){
    clearTimeout(timer)
    const r=sessions.get(page)
    if(!r||r.paused||r.until===null||!active)return
    const left=Math.max(0,r.until-now())
    const bar=$('.jg-time')
    if(bar){
      const amount=r.phase==='feedback'?r.remaining:left
      bar.firstChild.style.transform='scaleX('+Math.min(1,amount/r.limit)+')'
      const text=r.speed?clockText(amount):' '+Math.ceil(amount/1000)+'s'
      if(bar.lastChild.textContent!==text)bar.lastChild.textContent=text
      if(r.speed)bar.classList.toggle('is-low',amount<=10000)
    }
    timer=setTimeout(()=>{
      if(sessions.get(page)!==r||r.paused||!active)return
      if(!move(r,'tick'))schedule()
    },Math.ceil(r.phase==='feedback'?left:Math.min(80,left)))
  }
  function draw(focus=''){
    const r=sessions.get(page)
    const held=document.activeElement?.dataset?.game
    const study=$('.jg-study')?.open
    view.innerHTML=render(page)
    if(study&&$('.jg-study'))$('.jg-study').open=true
    const target=focus||held
    if(target&&/^[a-z]+(:\d+)?$/.test(target))view.querySelector('[data-game="'+target+'"]:not(:disabled)')?.focus({preventScroll:true})
    if(r?.memory&&r.phase==='ask'&&!r.paused&&(view===document.activeElement||!view.contains(document.activeElement))){
      view.querySelector('.jg-hidden:not(:disabled)')?.focus({preventScroll:true})
    }
    if(!view.contains(document.activeElement))view.focus({preventScroll:true})
    if(r?.phase==='done')window.scrollTo(0,0)
    schedule()
  }
  function move(r,action,i){
    const previous=r.moves+r.history.length
    if(!playRound(r,action,i,now()))return false
    if(r.phase==='done'&&!r.review&&!r.recorded){
      updateArcade(stats=>recordRound(r,stats))
    }
    if(action!=='pause'&&r.moves+r.history.length!==previous)chime(r.streak>0,r.phase==='done'&&r.streak>0)
    if(action==='pause')quiet()
    draw(r.paused?'resume':r.phase==='done'?'again':'')
    return true
  }
  function click(command){
    if(!gameIds.includes(page)&&page!=='play')return
    const [action,n]=command.split(':'),i=Number(n),r=sessions.get(page)
    if(action==='sound'){
      updateArcade(stats=>{stats.sound=!stats.sound})
      if(state.arcade.sound){soundReady();chime(true)}else quiet()
      draw('sound')
      return
    }
    if(page==='play')return
    if(!r&&action==='level'&&names[i]){config[page].level=i;draw();return}
    if(page==='stela'&&!r&&action==='pace'&&[0,1].includes(i)){config[page].timed=!!i;draw();return}
    if(action==='setup'&&(r?.paused||r?.phase==='done')){
      sessions.delete(page);quiet();draw('start');return
    }
    if((action==='start'&&!r)||(['again','retry'].includes(action)&&r?.phase==='done')){
      const retry=action==='retry'?r.history.filter(h=>!h.ok).map(h=>h.question):null
      if(retry&&!retry.length)return
      const {level,timed}=config[page]
      soundReady()
      sessions.set(page,newRound(deck,page,level,timed&&!retry,now(),Math.random,retry))
      draw()
      window.scrollTo(0,0)
      return
    }
    if(r&&r.phase!=='done'){
      if(action==='resume')soundReady()
      move(r,action,i)
    }
  }
  function suspend(){
    clearTimeout(timer)
    quiet()
    const r=sessions.get(page)
    if(r&&!r.paused&&r.phase!=='done')move(r,'pause')
  }
  function keys(e){
    const r=sessions.get(page)
    if(!r||r.phase==='done')return
    if(e.key==='Escape'){
      e.preventDefault()
      click(r.paused?'resume':'pause')
    }else if(!r.paused&&r.memory&&r.phase==='ask'&&e.key.startsWith('Arrow')&&e.target.closest?.('.jg-cards')){
      const delta={ArrowLeft:-1,ArrowRight:1,ArrowUp:-4,ArrowDown:4}[e.key]
      if(!delta)return
      e.preventDefault()
      const cells=[...view.querySelectorAll('.jg-cards button')]
      const pos=cells.indexOf(document.activeElement),size=cells.length
      for(let step=1;step<=size;step++){
        const target=cells[(pos+step*delta+size*5)%size]
        if(!target.disabled){target.focus();break}
      }
    }else if(!r.paused&&!r.memory&&/^[1-4]$/.test(e.key)){
      e.preventDefault()
      click('choose:'+(+e.key-1))
    }
  }
  document.addEventListener('visibilitychange',()=>{if(document.hidden)suspend()})
  window.addEventListener('pagehide',suspend)
  return {render,click,suspend,keys}
})()
