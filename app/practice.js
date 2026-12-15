// Course days select material. Only actual card exposure starts a learner's recall clock.
const drill = (() => {
  const scenes = P.dialogues.scenes
  const skills = ['recognize', 'recall', 'transfer']
  const labels = ['Say what this means', 'Recall the Auma word', 'Use this in a new situation']
  const today = () => Math.floor(Date.now() / 86400000)
  const num = n => String(n).padStart(2, '0')
  const counted = n => `${n} word${n===1?'':'s'}`
  const eligible = t => {
    if(!V.has(t)) return false
    const [d,i] = P.firstCard[t] || []
    return state.optional || !(d===82 && i<10)
  }
  let day, picking, lesson, round
  function reset(){
    day = P.partnerDays[state.day-1]?.day || 1
    picking = false
    lesson = null
    round = null
  }

  // Index the canon's three offsets. Overdue words take one turn per UTC day.
  const offsets = new Map()
  for (const [due,items] of Object.entries(P.reviews)) {
    for (const [token,kind] of items) {
      if(!offsets.has(token)) offsets.set(token,[])
      offsets.get(token)[skills.indexOf(kind)] = +due - P.firstCard[token][0]
    }
  }
  function pending(){
    const queue = [], now = today()
    for (const [token,first] of Object.entries(state.seen)) {
      if (!eligible(token) || !offsets.has(token) || !Number.isInteger(first)) continue
      const mark = state.reviews[token]
      const stage = mark?.stage ?? 0
      const delay = offsets.get(token)[stage]
      if (!Number.isInteger(delay) || mark?.day >= now) continue
      const due = first + delay
      if (now >= due) queue.push({token, stage, due})
    }
    return queue.sort((a,b)=>a.due-b.due)
  }
  function sample(){
    // Day 1 has no earlier cards. Start with the first six words instead.
    if (day === 1) return D.lessons[1].filter(x=>x.type==='word').slice(0,6)
      .map(x=>({token:x.word, stage:0}))
    return skills.flatMap((kind,stage)=>P.sample[day][kind].filter(eligible).map(token=>({token,stage})))
  }
  const starred = () => state.stars.filter(eligible).map(token=>({token,stage:0}))
  const detail = (title,body) => `<details class="fold"><summary>${title}</summary>${body}</details>`
  const pair = (a,b) => `<div class="example"><b>${esc(a)}</b><p>${esc(b)}</p></div>`
  const back = () => `<button class="back" data-go="practice">${ico('back')} Practice</button>`
  const hubBack = (title) => `<button class="back" data-drill="hub">${ico('back')} ${title}</button>`
  function practice(){
    const count = pending().length, partner=P.partnerDays[day-1], saved=starred().length
    const seen=Object.keys(state.seen).some(t=>offsets.has(t) && eligible(t))
    return `<div class="heading">
        <div><div class="eyebrow">Independent study</div><h1>Practice</h1></div>
        <button class="secondary" data-drill="pick">${ico('grid')} Day ${num(day)}</button>
      </div>
      <div class="cols">
        <article class="panel stack review-hub">
          <div class="eyebrow">${ico('repeat')} Word review</div>
          <h2>${count?counted(count)+' due':seen?'All caught up':'Try a short round'}</h2>
          <p class="muted">${count?'Take up to eight cards at a time. If you need a hint, the word will return tomorrow.':'Words return 1, 7 and 21 days after you meet them in a lesson. Preview a round without changing that schedule.'}</p>
          <div class="actions">
            ${count?`<button class="primary" data-drill="due">Review ${counted(Math.min(8,count))} ${ico('arrow')}</button>`:''}
            <button class="${count?'secondary':'primary'}" data-drill="preview">Preview day ${day}</button>
            ${saved?`<button class="secondary" data-drill="starred">${ico('pin')} Saved · ${saved}</button>`:''}
          </div>
        </article>
        <article class="panel stack exchange">
          <div class="eyebrow">${ico('chat')} Day ${num(day)} · Partner practice</div>
          <h2>${esc(partner.title)}</h2>
          <p class="lead">${esc(partner.task)}</p>
          <p class="muted">Take turns with a friend or play both parts.</p>
          ${detail('Show one reply',pair(partner.model,partner.english)+
            `<p><b>Switch roles</b> · ${esc(partner.swap)}</p><p><b>Listen for meaning</b> · ${esc(partner.listenFor)}</p>`)}
        </article>
      </div>
      <h2>Read and speak</h2>
      <div class="portals">
        ${portal('phrases','message','Phrasebook','14 useful expressions','mint')}
        ${portal('conversations','chat','Conversations','16 practice scenes','blue')}
        ${portal('stories','book','Stories','8 bilingual readings','violet')}
      </div>`
  }
  function chooser(){
    return `${hubBack('Practice')}<h1>Choose a practice day</h1>
      <p class="muted">Change the word preview and partner task. Your place in the journey stays the same.</p>
      <div class="day-picks">${Array.from({length:12},(_,week)=>`<section>
        <h3>Week ${week+1}</h3>
        <div>${P.partnerDays.slice(week*7,week*7+7).map(p=>
          `<button class="secondary" data-drill="day-${p.day}" aria-label="Day ${p.day} · ${esc(p.title)}" aria-pressed="${p.day===day}">${num(p.day)}</button>`
        ).join('')}</div></section>`).join('')}</div>`
  }
  function start(mode){
    const queue=mode==='due'?pending().slice(0,8):mode==='starred'?starred():sample()
    if (queue.length) round={mode,queue,i:0,show:false,again:[]}
  }
  function reveal(){
    const {i,mode,queue,again,show}=round
    const scheduled=mode==='due'
    if (i===queue.length) {
      const left=pending().length
      return `${hubBack('Practice')}<article class="panel stack center short">
        <div class="eyebrow">Round complete</div><h1>${counted(i)} checked</h1>
        <p class="muted">${scheduled?(again.length?counted(again.length)+' will return tomorrow.':'Your review schedule is up to date for these words.'):'Your lesson and review schedule are unchanged.'}</p>
        <div class="actions">
          ${again.length?`<button class="secondary" data-drill="redo">Practice ${counted(again.length)} again</button>`:''}
          <button class="primary" data-drill="${scheduled && left?'due':'hub'}">${scheduled && left?'Next round':'Back to practice'} ${ico('arrow')}</button>
        </div></article>`
    }
    const {token,stage}=queue[i]
    const v=V.get(token)
    const [d,j]=P.firstCard[token] || []
    const model=D.lessons[d]?.[j]
    const title=scheduled?'Scheduled review':mode==='starred'?'Saved words':'Preview · Day '+day
    return `${hubBack('Practice')}<article class="panel stack short">
        <div class="eyebrow">${title} · ${i+1} / ${queue.length}</div>
        <h2>${labels[stage]}</h2>
        <div class="face">${esc(stage===1?v.translation:token)}</div>
        ${show?`<div class="stack">
          ${pair(stage===1?token:v.translation,v.pronunciation)}
          ${model?pair(model.sentence,model.sentenceTranslation):''}
          <p class="muted">${stage===1?'Other words may fit this gloss. Check the sense in the example.':'Try saying the example with a different person, time or place.'}</p>
          <div class="actions">
            <button class="secondary" data-drill="again">Need a cue</button>
            <button class="primary" data-drill="got">Got it ${ico('check')}</button>
          </div></div>`:`<p class="muted">${esc(P.instructions[skills[stage]])}</p>
          <div class="actions"><button class="primary" data-drill="reveal">Check my answer ${ico('arrow')}</button></div>`}
      </article>`
  }
  function rate(ok){
    if(!round?.show) return
    const card=round.queue[round.i]
    if (!ok) round.again.push(card)
    if (round.mode==='due'){
      state.reviews[card.token]={stage:card.stage+Number(ok),day:today()}
      save()
    }
    round.i++
    round.show=false
  }

  function phrases(){
    return `${back()}<h1>Phrasebook</h1>
      <p class="lead">Borrow a whole phrase. Open its guide to see how the words fit together.</p>
      <div class="cols">${P.support.map(row=>`<article class="panel stack">
        <div class="eyebrow">${esc(row.goal)}</div>
        <div><h2>${esc(row.auma)}</h2><p>${esc(row.english)}</p></div>
        <p class="muted">${esc(row.note)}</p>
        ${detail('Word by word',`<dl>${row.gloss.map(x=>`<div><dt>${esc(x.token)} <span class="muted">${esc(x.sound)}</span></dt><dd>${esc(x.meaning)}</dd></div>`).join('')}</dl>`)}
      </article>`).join('')}</div>`
  }
  function library(stories){
    const rows=stories?D.readers:scenes
    const title=stories?'Stories':'Conversations'
    if (lesson===null || !rows[lesson]){
      return `${back()}<h1>${title}</h1><p class="lead">${stories?'Choose a bilingual story. The day is a suggested starting point.':'Pick a scene and a speaker. Take turns reading, then try a new reply.'}</p>
        <div class="cols">${rows.map((item,i)=>`<button class="portal ${stories?'violet':'blue'}" data-drill="open-${i}">
          <span class="tile">${num(i+1)}</span>
          <span><b>${esc(stories?item.titleEn:item.title)}</b>
            <small>Day ${num(stories?item.maxDay:item.day)} · ${stories?esc(item.title):item.turns.length+' lines'}</small>
          </span>${ico('next')}</button>`).join('')}</div>`
    }
    const item=rows[lesson],q=item.challenge,follow=item.followUp
    const rowsToRead = stories?item.lines.map(x=>({auma:x.a,english:x.e})):item.turns
    return `<div class="short stack">
      ${hubBack(title)}
      <div class="eyebrow">${stories?'Story':'Scene'} ${num(lesson+1)} · Day ${num(stories?item.maxDay:item.day)}</div>
      <h1>${esc(item.title)}</h1>
      ${stories?`<h2>${esc(item.titleEn)}</h2>`:''}
      <p class="lead">${esc(stories?item.intro:item.setup)}</p>
      <div class="heading">
        <small class="muted">Tap a line for English.</small>
        <button class="secondary" data-drill="english">Show all English</button>
      </div>
      <article class="panel reader">
        ${rowsToRead.map(line=>`<details><summary>${line.speaker?`<b>${esc(line.speaker)}</b>`:''}${esc(line.auma)}${ico('next')}</summary><p class="muted">${esc(line.english)}</p></details>`).join('')}
      </article>
      ${item.glosses?detail('Preview words',Object.entries(item.glosses).map(([token,meaning])=>pair(token,meaning)).join('')):''}
      <article class="panel stack">
        <h2>${stories?'Check the meaning':'Your turn · '+esc(q.speaker)}</h2>
        <p>${esc(stories?follow.prompt:q.prompt)}</p>
        ${stories?detail('Listen for',`<p>${esc(follow.listenFor)}</p>`):
          detail('Compare possible replies',`<div class="example">${q.answers.map(answer=>`<b>${esc(answer)}</b>`).join('')}</div>
            <p>${esc(q.why)}</p>
            <h3>Hear the difference</h3>${pair(q.contrast.auma,q.contrast.effect)}
            <p>${esc(item.replay)}</p>`)}
      </article>
      <div class="actions">
        ${lesson>0?`<button class="secondary" data-drill="open-${lesson-1}">${ico('back')} Previous</button>`:''}
        ${lesson+1<rows.length?`<button class="primary" data-drill="open-${lesson+1}">Next ${stories?'story':'scene'} ${ico('arrow')}</button>`:
          `<button class="primary" data-go="practice">Back to practice ${ico('arrow')}</button>`}
      </div>
    </div>`
  }
  function click(action){
    if (action==='english'){
      const lines = Array.from(document.querySelectorAll('.drill .reader details'))
      const open = lines.some(line=>!line.open)
      lines.forEach(line=>{line.open=open})
      const toggle = document.querySelector('.drill [data-drill="english"]')
      if(toggle) toggle.textContent=open?'Hide all English':'Show all English'
      return
    }
    if (action==='hub'){picking=false; lesson=null; round=null}
    else if (action==='pick') picking=true
    else if (/^day-\d+$/.test(action) && P.partnerDays[+action.slice(4)-1]){
      day=+action.slice(4); picking=false
    } else if (/^open-\d+$/.test(action)) lesson=+action.slice(5)
    else if (['due','preview','starred'].includes(action)) start(action)
    else if (action==='reveal' && round?.queue[round.i]) round.show=true
    else if (action==='got' || action==='again') rate(action==='got')
    else if (action==='redo' && round?.again.length){
      round={mode:round.mode==='starred'?'starred':'preview',queue:round.again,i:0,show:false,again:[]}
    } else return
    repaint()
  }
  function render(page){
    if(!day) reset()
    const content=page==='phrases'?phrases():page==='stories'||page==='conversations'?library(page==='stories'):
      picking?chooser():round?reveal():practice()
    return `<section class="drill page stack">${content}</section>`
  }
  return {render, click, reset, dueCount:()=>pending().length}
})()
