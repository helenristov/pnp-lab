// Run the exact embedded JS under Node with the small subset of DOM operations it uses.
const strict=require('node:assert/strict')
const html=require('node:fs').readFileSync(process.argv[2]||'LockLab-Screening-Proofs.html','utf8')
const items={}
class Item {
 constructor(){this.children=[]}
 add(x){this.children.push(x);if(this.value===undefined)this.value=String(x.value)}
 replaceChildren(){this.children=[]}
 append(x){this.children.push(x)}
 addEventListener(ev,f){this[ev]=f}
}
for(let m of html.matchAll(/\bid="([^"]+)"/g))items[m[1]]=new Item()
for(let m of html.matchAll(/href="#([^"]+)"/g))strict.ok(items[decodeURIComponent(m[1])])
const document={getElementById:id=>items[id],createElement:()=>new Item()}
class Option{constructor(label,value){this.value=value}}
const source=html.match(/<script>([\s\S]*?)<\/script>/)[1]
require('node:vm').runInNewContext(source,{document,Option})
const test=(ones)=>{
  strict.equal(items.good.textContent,'4,096 / 4,096')
  if(ones!==null)strict.equal(items.ones.textContent,ones+' / 960')
  strict.equal(items.rows.children.length,4)
  for(let line of items.rows.children){
    strict.equal(line.children[3].textContent,'Pass')
    strict.ok(line.children[0].textContent.startsWith('G'+items.chosen.value+' = '))
    strict.notEqual(line.children[1].textContent.at(-1),line.children[2].textContent.at(-1))
  }
}
test(0)
strict.equal(items.chosen.children.length,960)
let i=0
for(let e of items.chosen.children){
 items.chosen.value=String(e.value);items.chosen.change();items.flip.onclick();test(++i)
}
items.mix.onclick();test(null)
items.off.onclick();test(0)
items.on.onclick();test(960)
console.log('All 960 selectors and sequential flips, shuffle, zero, one and internal links passed the offline JS harness.')
