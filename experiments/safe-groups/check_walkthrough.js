/* Execute the local HTML's script with a small DOM test double. No network or browser needed.
   Reports transient view states for check_walkthrough.py. Not a layout test. */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const html = fs.readFileSync(path.join(__dirname, 'Five-Dials.html'), 'utf8');
const byId = new Map();
class Element {
    constructor() {
        this.attributes = {};
        this.children = [];
        this.classList = {toggle(){}};
    }
    set id(id) {byId.set(id,this);}
    get firstChild() {return this.children[0];}
    set innerHTML(text) {this.html = text; this.children = [];}
    get innerHTML() {return this.html;}
    set textContent(text) {this.text = text; this.children = [];}
    get textContent() {return this.text;}
    focus() {}
    setAttribute(key,value) {this.attributes[key] = value;}
    addEventListener(event,fn) {this['on'+event] = fn;}
    append(el) {this.children.push(el);}
    click() {if(!this.disabled)this.onclick();}
    insertAdjacentHTML(where,text) {assert.equal(where,'beforeend'); this.html+=text;}
}
const get=id=>byId.get(id);
for (const [,id] of html.matchAll(/\bid="([^"]+)"/g)) {
    assert.ok(!byId.has(id),id);
    new Element().id=id;
}
get('cap').value='5';
const context=vm.createContext({document:{createElement:()=>new Element(),getElementById:get}});
const evaluate=s=>vm.runInContext(s,context,{timeout:3000});
evaluate(html.match(/<script>([\s\S]*?)<\/script>/)[1]);
const numbers=id=>parseInt(get(id).textContent.replaceAll(',',''),10);
assert.equal(numbers('keys'),7546);
get('x8').click();
assert.equal(numbers('keys'),3773);
const settings=[];
for (let i=0;i<32;i++) {
    const word=i.toString(2).padStart(5,'0');
    for(let j=0;j<5;j++)if(evaluate('setting')[j]!==word[j])get('x'+(5+j)).click();
    assert.equal(evaluate('setting'),word);
    const pairs=Array.from(get('four').innerHTML.matchAll(/<b>(\d+) \/ 18/g),m=>Number(m[1]));
    assert.equal(pairs.length,4);
    assert.equal((get('clauses').innerHTML.match(/class="rule"/g)||[]).length,18);
    settings.push([word,numbers('keys'),numbers('covered'),pairs]);
}
for(const [id,count] of [['reset',0],['partial',3773],['restore',7546]]){
    get(id).click();
    assert.equal(numbers('keys'),count);
}
get('run').click();
assert.equal(get('trial').hidden,true);
assert.equal(get('trace').hidden,false);
const traces=[];
for(let cap=1;cap<=5;cap++){
    get('cap').value=String(cap);
    get('cap').onchange();
    traces.push(evaluate('result'));
    if(cap<5){
        assert.match(get('story').textContent,/UNKNOWN/);
        assert.equal(get('next').disabled,true);
        continue;
    }
    for(let i=1;i<=6;i++){
        get('next').click();
        assert.equal(evaluate('at'),i);
        assert.equal(get('steps').children[i].firstChild.attributes['aria-current'],'step');
    }
    assert.equal(get('next').disabled,true);
    assert.equal(get('story').firstChild.textContent,'1100010000010000010000010000');
    get('prev').click(); assert.equal(evaluate('at'),5);
    get('steps').children[1].firstChild.click();assert.equal(evaluate('at'),1);
    get('finish').click();assert.equal(evaluate('at'),6);
}
get('try').click();
assert.equal(get('trial').hidden,false);assert.equal(get('trace').hidden,true);
console.log(JSON.stringify({formula:evaluate('F'),settings,traces}));
