const site='https://auma.one', repo='https://github.com/aumara-xyz/auma-language'
const mediaLinks=[
  ['listen','Podcast','A Language Where Grammar Prevents Lying','38 min · Aumara','What changes when the listener can ask how you know? In v19, speakers can name their source. They can still be mistaken.','https://www.aumara.xyz/assets/auma/grammar-prevents-lying.m4a','Listen to the episode'],
  ['film','Video','How Esperanto Almost Took Over the World','Disambi · YouTube','A look at Esperanto and the ambition to give people with different first languages a common place to meet.','https://www.youtube.com/watch?v=mcX1OF7fEas','Watch the film']
]
function mediaBlock(i){
  const [icon,label,title,byline,info,url,action]=mediaLinks[i]
  return `<article class="panel feature ${i?'violet':'mint'}"><span class="tile">${ico(icon)}</span><p class="eyebrow">${label} · ${byline}</p><h2>${title}</h2><p>${info}</p>${external(url,action)}</article>`
}
function media(){
  return `<section class="page">${back('journey')}<h1>Listen & watch</h1><p class="lead">Two ways into the story behind Auma.</p>
    <div class="cols">${mediaBlock(0)}${mediaBlock(1)}</div>
    <div class="panel footlinks">${external('https://www.aumara.xyz/auma','Podcast page')}
      ${external('https://notebooklm.google.com/notebook/3ef8d3a0-af2b-4d5b-b26e-5be3cee61a48/artifact/83a77ee2-7b79-4cd4-bf22-82be0031cd3b','NotebookLM discussion')}
      <button class="textbtn" data-go="vision">Read the Vision ${ico('arrow')}</button></div>
    <p class="muted">External media opens outside this app and requires an internet connection.</p></section>`
}
function arcade(){
  return `<section class="page narrow">${back('journey')}<p class="eyebrow">Juga · Play</p><h1>The arcade of light</h1>
    <p class="lead">The original three games use the earlier edition on auma.one. Scores stay there.</p>
    <div class="panel article"><h3>Stroop of Light</h3><p>Read the color word. Ignore the ink.</p><h3>Nume Rush</h3><p>Turn number words into digits against the clock.</p><h3>Stela Match</h3><p>Turn over a pair of stars to match a word and its meaning.</p>
    ${external(site+'/juga','Open all three games on auma.one')}</div></section>`
}
function about(){
 return `<section class="page narrow">${back('journey')}<p class="eyebrow">Lingwa di lumo</p><h1>Auma Lingwa</h1>
  <div class="panel article"><h3>Version 19 · 15 December 2026</h3><p>84 lessons, 1,086 dictionary entries and a conversation for every day. You can study offline. This edition keeps its own progress on this device.</p>
  <p>Each day ends with a conversation. Change one thing about the model reply and ask your partner what changed. When the course is over, return to Practice for words still due.</p>
  <p>Adapted from AUMA Language by Aumara / Peter Viviani. This edition adds the interactive journey, study tools and a revised Codex and Vision.</p>
  <div class="footlinks">${external(repo+'/tree/main/v19.0','Language release')}
  ${external(repo+'/blob/main/v19.0/GARDEN.md','Community Garden')}${external(repo+'/raw/main/app/Auma-Lingwa.html','Download the standalone app')}
  ${external('https://creativecommons.org/licenses/by-sa/4.0/','CC BY-SA 4.0')}</div></div></section>`
}
function shelf(id){
 const isVision=id==='vision',items=D.book[id],tone=isVision?'violet':'blue'
 return `<section class="page ${tone}"><p class="eyebrow">${isVision?'Lingwa di lumo':'Language guide · V19'}</p><h1>${isVision?'The vision':'The Codex'}</h1>
   <p class="lead">${isVision?'Why build a shared language when a machine can translate?':'Try a sentence, change one part and listen for the difference.'}</p>
   ${isVision?`<div class="cols">${mediaBlock(0)}${mediaBlock(1)}</div><h2 class="section-title">Read the vision</h2>`:''}
   <div class="cols chapters">${items.map((x,i)=>`<button class="portal" data-go="${x.id}"><span class="tile">${pad(i+1)}</span><span><b>${esc(x.title)}</b><small>${esc(x.subtitle)}</small></span>${ico('next')}</button>`).join('')}</div>
   <div class="under">${isVision?external(repo+'/blob/main/VISION.md','Read the founding vision'):external(repo+'/blob/main/v19.0/GRAMMAR.md','Full grammar')}
   ${isVision?external(repo+'/blob/main/v19.0/GARDEN.md','Contribute a word'):'<button data-go="tutor">Explore a distinction '+ico('arrow')+'</button>'}</div></section>`
}
function chapter(id){
 const section=id.split('-')[0],group=D.book[section],ind=group.findIndex(a=>a.id===id),x=group[ind]
 const next=group[ind+1]
 return `<section class="page narrow">${back(section,section==='vision'?'Vision':'Codex')}
  <p class="eyebrow">Chapter ${pad(ind+1)} / ${pad(group.length)}</p>
  <h1>${esc(x.title)}</h1><p class="lead">${esc(x.subtitle)}</p>
  <article class="panel article">${x.sections.map(part=>`<h3>${esc(part.title)}</h3><p>${esc(part.body)}</p>${(part.examples||[]).map(e=>examples(e.auma,e.english)).join('')}`).join('')}</article>
  ${id==='vision-origins'?mediaBlock(1):id==='vision-trust'?mediaBlock(0):''}
  <div class="stepnav">${back(section,'All chapters')}<button class="primary" data-go="${next?.id||'journey'}">${next?esc(next.title):'Journey'} ${ico('arrow')}</button></div></section>`
}
let lexQuery='',onlyStars=false,lexLimit=32
const glossTokens=x=>x.translation.toLowerCase().split(' / ').map(e=>e.split(' (')[0])
const sortedWords=[...V.values()].sort((a,b)=>a.token.localeCompare(b.token,'en'))
function dictionary(){
 return `<section class="page"><div class="heading"><h1>Lexicon</h1><button class="secondary ${onlyStars?'favorited':''}" aria-pressed="${onlyStars}" data-do="filterStars">${ico('pin')} Saved · ${state.stars.length}</button></div>
 <p class="lead">1,086 entries · Search in Auma or English.</p>
 <label class="field">${ico('search')}<input type="search" id="query" value="${esc(lexQuery)}" aria-label="Search the lexicon" placeholder="Try salama, we or dawn…" autocomplete="off" maxlength="100"></label>
 <div id="wordlist"></div></section>`
}
function paintWords(){
 const q=lexQuery.trim().toLowerCase()
 const score=x=>x.token===q?0:glossTokens(x).includes(q)?1:x.token.startsWith(q)?2:3
 let hits=sortedWords.filter(x=>(!onlyStars||state.stars.includes(x.token))&&(!q||x.token.includes(q)||x.translation.toLowerCase().includes(q)))
 if(q)hits.sort((a,b)=>score(a)-score(b))
 const ref=P.senses.reverseLookup.find(r=>r.key===q)
 $('#wordlist').innerHTML=`${ref?`<div class="example">${esc(ref.prompt)}</div>`:''}
 <p class="muted" role="status">${hits.length?hits.length.toLocaleString('en')+' '+(hits.length===1?'entry':'entries'):onlyStars?'No matching saved words. Use the bookmark on a word to save it.':'No matching entries. Check the spelling or try a shorter phrase.'}</p>
 <div class="cols words">${hits.slice(0,lexLimit).map(x=>`<div class="wordrow"><button data-do="word:${esc(x.token)}"><b>${esc(x.token)}</b> <small>${esc(x.pronunciation)}</small><span>${esc(x.translation)}</span></button>${starButton(x.token)}</div>`).join('')}</div>
 ${hits.length>lexLimit?'<button class="secondary more" data-do="more">Show more words</button>':''}`
}
function wordBody(t){
 const x=V.get(t),ref=P.firstCard[t],s=ref&&D.lessons[ref[0]][ref[1]]
 const detail=P.senses.groups.find(g=>g.tokens.includes(t))
 return `<p class="phonetic">${esc(x.pronunciation)}</p><h3>${esc(x.translation)}</h3>
 ${s?examples(s.sentence,s.sentenceTranslation):''}
 ${detail?`<p>${esc(detail.guide)}</p>`:''}
 <div class="actions">${x.introducedDay?`<button class="secondary" data-go="${dayID(x.introducedDay)}">Day ${x.introducedDay} ${ico('arrow')}</button>`:'<span class="muted">Reference entry</span>'}
 ${starButton(t)}</div>`
}
function showWord(t){ if(V.has(t))pop(t,wordBody(t)) }
let tutorQuery=''
function tutor(){
 const d=selected,a=P.partnerDays[d-1]
 return `<section class="page narrow">${back('journey')}<p class="eyebrow">Offline guide · V19</p><h1>Ask Auma</h1><p class="lead">Look up an Auma word, an English meaning or one of 108 worked examples. This guide uses the book on your device.</p>
  <form id="tutor-form"><label class="field">${ico('spark')}<input type="text" id="question" maxlength="180" aria-label="Word or sentence" placeholder="Try we or tu no debe anda" value="${esc(tutorQuery)}" autocomplete="off"><button class="icon-btn" aria-label="Find answer">${ico('arrow')}</button></label></form>
  <div class="chips">${['we','book','mi no komprende','tu no debe anda','auma'].map(x=>`<button data-do="ask:${x}">${x}</button>`).join('')}</div>
  <div id="reply" class="stack" aria-live="polite"></div>
  <div class="panel article"><span class="eyebrow">Try Day ${d} · ${esc(D.journey[d-1].title)}</span><h2>${esc(a.title)}</h2><p>${esc(a.task)}</p>
   <details><summary>See a possible reply</summary>${examples(a.model,a.english)}<p>${esc(a.swap)}</p><p>${esc(a.listenFor)}</p></details>
   <button class="textbtn" data-go="${dayID(d)}">Open the lesson ${ico('arrow')}</button></div>
   <p class="muted">For a free-form conversation, the original site has a separate chat. It may use an earlier edition. Nothing here is sent to it.</p>${external(site+'/chat','Open chat on auma.one')}</section>`
}
function askLocal(q){
 tutorQuery=q.trim().toLowerCase().replace(/\s+/g,' ')
 const input=$('#question')
 if(!input)return
 input.value=tutorQuery
 const search=tutorQuery
 const ref=P.senses.reverseLookup.find(x=>x.key===search)
 const cases=D.cases.filter(x=>x.auma.toLowerCase()===search)
 const match=P.support.find(x=>x.auma.toLowerCase().replace(/[.!?]+$/,'')===search.replace(/[.!?]+$/,''))
 const words=new Set([...(ref?.tokens||[]),...(V.has(search)?[search]:[]),...sortedWords.filter(x=>glossTokens(x).includes(search)).map(x=>x.token)])
 const caseLabel={model:'One model',repair:'Try a repair',hold:'Open question',ask:'Ask for context','also-valid':'Also valid'}
 let text=ref?`<div class="example"><strong>First, clarify the meaning</strong>${esc(ref.prompt)}</div>`:''
 text+=cases.map(x=>`<div class="panel"><span class="eyebrow">${caseLabel[x.verdict]} · ${esc(x.id)}</span>${examples(x.auma,x.english)}<p>${esc(x.reason)}</p>${(x.use||[]).map(id=>D.cases.find(y=>y.id===id)).filter(Boolean).map(y=>examples(y.auma,y.english)).join('')}</div>`).join('')
 if(match)text+=`<div class="panel">${examples(match.auma,match.english)}<p>${esc(match.note)}</p></div>`
 text+=[...words].map(t=>`<div class="panel"><strong class="accent">${esc(t)}</strong>${wordBody(t)}</div>`).join('')
 $('#reply').innerHTML=search?text||'<p class="muted">I don’t have that example in this edition. Try a single word or check the Codex.</p>':''
}
