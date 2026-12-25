// No third-party build tools, analytics, font CDN or runtime API.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {strict as assert} from 'node:assert'
import {resolve} from 'node:path'
const bytes = name=>readFileSync(new URL(name,import.meta.url))
const read = name=>bytes(name).toString('utf8')
const sha = buffer=>createHash('sha256').update(buffer).digest('hex')
export function bundle(){
  // The app teaches version 20. This is the release record version 20 shipped with, not today's CURRENT.json.
  const manifest=JSON.parse(read('../v21.0/previous-current.json'))
  assert.equal(manifest.canonVersion,'canon-v20.0')
  assert.equal(manifest.status,'locked')
  const load=(path,digest)=>{
    const b=bytes('../'+path)
    assert.equal(sha(b),digest,'Edition changed: '+path)
    return JSON.parse(b)
  }
  const canon=load(manifest.canon,manifest.canonSha256)
  const {readers}=load(manifest.readers,manifest.readersSha256)
  const book=JSON.parse(read('content.json'))
  const {journey,lessons,vocab,practice_v19:practice,grammarReference_v19:{cases},foundation}=canon
  const gone=new RegExp(`\\b(?:${foundation.changedWords.map(w=>w.old).join('|')})\\b`,'i')
  assert.ok(!gone.test(JSON.stringify(book)),'Old spelling in content.json')
  // The Codex opens with the Foundation, taken from the edition itself so the two can never differ.
  book.codex.unshift({
    id:'codex-foundation',title:'Sixteen rules that stay',subtitle:'The part of Auma that will not change.',
    sections:[
      ...foundation.rules.map((r,i)=>({title:`${i+1}. ${r.title}`,body:r.rule,examples:r.examples})),
      ...foundation.promises.map(p=>({title:p.title,body:p.text}))
    ]
  })
  assert.equal(journey.length,84)
  assert.equal(practice.partnerDays.length,84)
  assert.equal(vocab.length,1086)
  assert.equal(readers.length,8)
  // The app is for all ages. The four swear words stay in the edition's dictionary and never enter the app.
  // Emptied Day 82 steps keep their numbers, so saved progress still points at the right place.
  practice.senses.groups=practice.senses.groups.map(g=>({...g,guide:g.guide.replace(' Feka is a strong expletive.','')}))
  const adult=new Set(vocab.filter(w=>w.audience==='adults').map(w=>w.token))
  for(const day in practice.reviews)practice.reviews[day]=practice.reviews[day].filter(([t])=>!adult.has(t))
  for(const t of adult)delete practice.firstCard[t]
  for(const g of practice.senses.groups)g.tokens=g.tokens.filter(t=>!adult.has(t))
  const data={practice,cases,readers,book,
    vocab:vocab.filter(w=>!adult.has(w.token)).map(({notes,...w})=>w),journey,
    lessons:{...lessons,82:lessons[82].map(step=>step.audience==='adults'?{type:'explain',title:'',content:''}:step)}}
  assert.equal(data.vocab.length,1082)
  assert.ok(!/\b(?:damu|feka|skata|skota)\b/i.test(JSON.stringify(data)),'A swear word reached the app')
  const files={
    digest:manifest.canonSha256,
    ocean:bytes('assets/ocean.webp').toString('base64'),
    sky:bytes('assets/sky.webp').toString('base64'),
    night:bytes('assets/night.webp').toString('base64'),
    mark:bytes('assets/trefoil.webp').toString('base64'),
    arcade:bytes('assets/arcade.webp').toString('base64'),
    css:read('style.css')+'\n'+read('practice.css')+'\n'+read('arcade.css'),
    data:JSON.stringify(data).replaceAll('<','\\u003c'),
    js:['icons.js','deck.js','round.js','app.js','study.js','practice.js','reference.js','arcade.js','start.js'].map(name=>read(name)).join('\n')
  }
  const template=read('shell.html').replace('/* STYLE */',()=>files.css)
  return template.replace(/%%(\w+)%%/g,(_,key)=>{
    assert.ok(files[key],key)
    return files[key]
  })
}
if(process.argv[1] && fileURLToPath(import.meta.url)===resolve(process.argv[1])){
  const file=new URL('Auma-Lingwa.html',import.meta.url)
  const html=bundle()
  if(process.argv.includes('--check')){
    assert.equal(sha(html),sha(readFileSync(file)),'Run node app/build.mjs to regenerate the standalone app.')
  } else writeFileSync(file,html)
  console.log('Auma-Lingwa.html', Buffer.byteLength(html),'bytes',sha(html))
}
