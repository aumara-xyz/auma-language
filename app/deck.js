// Deal short batches as needed. Redrawing the board or pausing a clock
// cannot change the answer. The caller can supply a seeded RNG to replay a run.
function makeDeck(vocab, random=Math.random){
  const lexicon=new Map(vocab.map(w=>[w.token,w.translation]))
  function gloss(token){
    const value=lexicon.get(token)
    if(!value)throw new Error('Missing V19 game word '+token)
    return value
  }
  function check(level,count=0){
    if(![0,1,2].includes(level))throw new RangeError('Unknown difficulty')
    if(!Number.isSafeInteger(count)||count<0)throw new RangeError('Invalid question count')
  }
  function shuffle(list){
    const a=list.slice()
    for(let i=a.length-1;i>0;i--){
      const j=Math.min(i,Math.floor(random()*(i+1)))
      ;[a[i],a[j]]=[a[j],a[i]]
    }
    return a
  }
  // Draw without replacement. Across two bags, avoid repeating the last
  // prompt. Unlike retry-until-different sampling this also terminates for
  // constant random sources.
  function deal(list,count){
    const result=[]
    while(result.length<count){
      const bag=shuffle(list)
      if(bag[0]===result.at(-1))bag.push(bag.shift())
      result.push(...bag.slice(0,count-result.length))
    }
    return result
  }
  function option(label,ink=''){return {label,ink}}
  const palette=[
    ['roja','#ff7676'],['blu','#68abff'],['verda','#55e29a'],['yela','#ffe465'],
    ['purpura','#bf90ff'],['orani','#ff9c48'],['blanka','#ffffff']
  ].map(([word,ink])=>{
    const name=gloss(word).replace(' (color)','')
    return {word,name,ink,label:name[0].toUpperCase()+name.slice(1)}
  })

  function stroop(level,count=10){
    check(level,count)
    const colors=palette.slice(0,[4,6,7][level])
    const clashes=Math.round(count*[0.5,0.75,1][level])
    const conflict=shuffle(Array.from({length:count},(_,i)=>i<clashes))
    return deal(colors,count).map((target,i)=>{
      const others=shuffle(colors.filter(c=>c!==target))
      // Include both the true meaning and (when different) the misleading ink.
      // Each swatch carries a text label so color vision is never required.
      const dye=conflict[i]?others[0]:target
      const choices=shuffle([target,...others.slice(0,3)]).map(c=>option(c.label,c.ink))
      const explain=target.word+' means '+target.name+'. '+(dye===target?
        'The ink matches.':'The ink is '+dye.name+'.')
      return {prompt:target.word,ink:dye.ink,answer:target.label,choices,explain}
    })
  }

  // Day 2 defines exactly these twelve roots and a 0–100 composition rule.
  const roots='nula un du tri kuatro han heksa seti soka suna des sento'.split(' ')
  const meanings=roots.map(gloss)
  function number(n){
    if(!Number.isInteger(n)||n<0||n>100)throw new RangeError('Expected an integer from 0 to 100')
    if(n<=10)return roots[n]
    if(n===100)return roots[11]
    const tens=Math.floor(n/10),units=n%10
    return (tens===1?'':roots[tens]+'-')+'des'+(units?'-'+roots[units]:'')
  }
  function breakdown(n){
    if(n<=10||n===100)return number(n)+' means '+meanings[n===100?11:n]+' ('+n+').'
    const tens=Math.floor(n/10),units=n%10
    return number(n)+' = '+(tens>1?tens+' × ':'')+'10'+(units?' + '+units:'')+' = '+n+'.'
  }
  const values=Array.from({length:101},(_,n)=>n)
  function nume(level,count=10,bothWays=false){
    check(level,count)
    const pool=level===0?values.slice(0,11):level===1?values.filter(n=>n<=20||n%10===0):values
    const reverse=bothWays&&shuffle(Array.from({length:count},(_,i)=>i%2===1))
    return deal(pool,count).map((n,i)=>{
      const fromDigits=bothWays&&reverse[i]
      const write=fromDigits?number:String
      const prompt=fromDigits?String(n):number(n)
      // Practice separating tens and units. Wrong answers remain within the
      // chosen range even at 0 and 100, with unambiguous forms in both scripts.
      const transposed=(n%10)*10+Math.floor(n/10)
      const close=shuffle([n-1,n+1,n-10,n+10])
      const candidates=level===2&&n>=10&&n<100?[transposed,...close]:close
      const near=[...new Set(candidates)].filter(v=>v!==n&&pool.includes(v))
      const rest=shuffle(pool.filter(v=>v!==n&&!near.includes(v)))
      const wrong=[...near.slice(0,2),...rest,...near.slice(2)].slice(0,3)
      const choices=shuffle([n,...wrong]).map(v=>option(write(v)))
      return {prompt,ink:'',answer:write(n),choices,explain:breakdown(n)}
    })
  }

  // A single, short dictionary gloss per card. The levels draw from week 1,
  // weeks 2–4, then weeks 5–12. Neither language reuses a face in the set.
  const groups=[
    'tu bona plisa ripeta noma nova yuna hapi trisa lasa kalma senti dona akwa tabera beva pano dina matina sera adio ami konsento ya',
    'urbano noka nau parko kafe templo sielo luna stela arbo rivo monta kora mano oki boka treno buso kopi teo lakto ovo sopa pluva gelo tondro kuri nada playa flora avi onda letera vorto libro kanta',
    'tempo semana mensa anua horono minuta memo riso monero hiverno verino otunio isla boski korali miela faruno abelo araneo fortia eskondi verifi olvida silenso makarona risao naso oreki podia tamburo hundo feli rana lako fola nido kaverno kuniklo papero limono fira nuba arkoiris snova torma fena ponta silaba'
  ].map(line=>line.split(' '))
  function stela(level){
    check(level)
    return shuffle(groups[level]).slice(0,4+level*2).map(word=>({word,meaning:gloss(word)}))
  }
  function guide(id,level){
    check(level)
    if(id==='stroop')return palette.slice(0,[4,6,7][level])
      .map(c=>({word:c.word,meaning:c.name,ink:c.ink}))
    if(id==='nume')return roots.slice(0,level?12:11).map((word,i)=>({word,meaning:i===11?100:i}))
    return groups[level].map(word=>({word,meaning:gloss(word)}))
  }
  return {stroop,nume,stela,number,guide}
}
