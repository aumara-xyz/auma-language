// node --test app/deck.test.mjs. No browser, network or npm dependencies.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'

const read=file=>readFileSync(new URL(file,import.meta.url),'utf8')
const {vocab}=JSON.parse(read('../v20.0/auma-canon-v20.0.json'))
const byWord=new Map(vocab.map(w=>[w.token,w]))
const makeDeck=Function('"use strict";\n'+read('deck.js')+'\nreturn makeDeck')()
const seeded=seed=>()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/2**32)
// A source returning zero used to hang the old distractor selection loop.
const sources=[()=>0,()=>0.5,()=>1-Number.EPSILON,()=>1,seeded(19)]
const levels=[0,1,2]
function answers(q){
  const labels=q.choices.map(c=>c.label)
  assert.equal(labels.length,4)
  assert.equal(new Set(labels).size,4)
  assert.ok(labels.includes(q.answer))
  assert.ok(q.explain.includes(q.prompt))
  return labels
}

test('all 101 Day 2 forms use the locked roots, suppress ones before des and omit trailing zeros',()=>{
  const deck=makeDeck(vocab,seeded(1))
  const forms=Array.from({length:101},(_,i)=>deck.number(i))
  assert.equal(new Set(forms).size,101)
  const digits='nula un du tri kuatro han heksa seti soka suna'.split(' ')
  assert.deepEqual(forms.slice(0,10),digits)
  for(let n=0;n<=100;n++){
    for(const term of forms[n].split('-'))assert.equal(byWord.get(term).introducedDay,2)
  }
  for(let n=10;n<100;n+=10){
    assert.equal(forms[n],n===10?'des':digits[n/10]+'-des')
    assert.equal(byWord.get(forms[n]).introducedDay,2)
    for(let u=1;u<=9;u++)assert.equal(forms[n+u],forms[n]+'-'+digits[u])
  }
  assert.equal(forms[100],'sento')
  assert.deepEqual([11,23,32,36,63,71,85,99].map(deck.number),[
    'des-un','du-des-tri','tri-des-du','tri-des-heksa','heksa-des-tri',
    'seti-des-un','soka-des-han','suna-des-suna'
  ])
  for(const invalid of [NaN,-1,101,3.5,Infinity,null,'42'])assert.throws(()=>deck.number(invalid),RangeError)
})

test('Nume Rush balances both directions, answers and distractors even at the range boundaries',()=>{
  for(const random of sources)for(const level of levels){
    const deck=makeDeck(vocab,random)
    const pool=Array.from({length:101},(_,n)=>n).filter(n=>
      level===0?n<=10:level===1?n<=20||n%10===0:true)
    const digits=pool.map(String),words=pool.map(deck.number)
    const size=pool.length
    const count=size*3+1
    for(const both of [false,true]){
      const qs=deck.nume(level,count,both)
      assert.equal(qs.length,count)
      const reversed=qs.filter(q=>digits.includes(q.prompt)).length
      if(both)assert.ok(Math.abs(count-2*reversed)<=1)
      else assert.equal(reversed,0)
      const dealt=qs.map(q=>{
        assert.equal(q.ink,'')
        assert.ok(q.choices.every(c=>c.ink===''))
        const [from,to]=digits.includes(q.prompt)?[digits,words]:[words,digits]
        const i=from.indexOf(q.prompt)
        assert.notEqual(i,-1)
        assert.equal(q.answer,to[i])
        assert.ok(answers(q).every(v=>to.includes(v)))
        assert.ok(q.explain.includes(q.answer))
        if(pool[i]===42){
          assert.match(q.explain,/4 × 10 \+ 2 = 42/)
          assert.ok(q.choices.some(c=>c.label===to[pool.indexOf(24)]))
        }
        return i
      })
      for(let k=0;k<3;k++)assert.equal(new Set(dealt.slice(k*size,(k+1)*size)).size,size)
      assert.ok(dealt.every((n,i)=>n!==dealt[i-1]))
    }
  }
})

test('Stroop always scores the V19 word, includes the competing ink and labels every swatch',()=>{
  const words=['roja','blu','verda','yela','purpura','orani','blanka']
  const inks=new Map()
  for(const random of sources)for(const level of levels){
    const size=[4,6,7][level]
    const qs=makeDeck(vocab,random).stroop(level,84)
    assert.equal(qs.length,84)
    assert.deepEqual(new Set(qs.map(q=>q.prompt)),new Set(words.slice(0,size)))
    let clashes=0
    for(const [i,q] of qs.entries()){
      assert.notEqual(q.prompt,qs[i-1]?.prompt)
      const name=byWord.get(q.prompt).translation.split(' ')[0]
      assert.equal(q.answer.toLowerCase(),name)
      answers(q)
      const ink=q.choices.find(c=>c.ink===q.ink)
      assert.ok(ink)
      if(ink.label!==q.answer)clashes++
      assert.ok(q.explain.includes(ink.label.toLowerCase()))
      assert.ok(q.explain.includes(name))
      for(const c of q.choices){
        assert.match(c.ink,/^#[\da-f]{6}$/i)
        if(inks.has(c.ink))assert.equal(inks.get(c.ink),c.label)
        inks.set(c.ink,c.label)
      }
    }
    assert.equal(clashes,[42,63,84][level])
  }
  assert.equal(inks.size,7)
})

test('all 108 Stela pairs have distinct, short, single-sense faces across all three levels',()=>{
  const faces=new Set()
  const deck=makeDeck(vocab,seeded(19))
  for(const level of levels){
    const words=new Map()
    const [min,max]=[[1,7],[8,28],[29,84]][level]
    for(let k=0;k<160;k++){
      const pairs=deck.stela(level)
      assert.equal(pairs.length,[4,6,8][level])
      assert.equal(new Set(pairs.flatMap(p=>[p.word,p.meaning])).size,pairs.length*2)
      for(const {word,meaning} of pairs){
        const entry=byWord.get(word)
        assert.equal(meaning,entry.translation)
        assert.equal(entry.canonStatus,'canon')
        assert.ok(entry.introducedDay>=min&&entry.introducedDay<=max)
        words.set(word,meaning)
      }
    }
    assert.equal(words.size,[24,36,48][level])
    for(const face of [...words].flat()){
      assert.match(face,/^[a-z]{1,8}$/)
      assert.ok(!faces.has(face),face)
      faces.add(face)
    }
  }
})

test('seeded runs reproduce exactly, inputs stay unchanged and invalid modes fail early',()=>{
  const before=JSON.stringify(vocab)
  function run(){
    const deck=makeDeck(vocab,seeded(84))
    return levels.map(l=>[deck.stroop(l),deck.nume(l,11,true),deck.stela(l)])
  }
  assert.deepEqual(run(),run())
  assert.equal(JSON.stringify(vocab),before)
  const deck=makeDeck(vocab,seeded(3))
  for(const game of [deck.nume,deck.stroop]){
    assert.deepEqual(game(0,0),[])
    for(const count of [-1,0.5,NaN,Infinity])assert.throws(()=>game(0,count),RangeError)
  }
  for(const game of [deck.nume,deck.stroop,deck.stela]){
    for(const level of [-1,3,1.5,'0',null])assert.throws(()=>game(level),RangeError)
  }
})
