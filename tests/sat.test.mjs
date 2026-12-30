import test from 'node:test';
import assert from 'node:assert/strict';
import {verificationCost,assignmentAt,bitString,literalValue,evaluate,validateFormula,solve,presets,randomFormula,resizeFormula} from '../site/sat.mjs';
test('literal polarity and OR and AND behavior',()=>{
  assert.equal(literalValue(1,[true]),true);
  assert.equal(literalValue(-1,[true]),false);
  assert.equal(literalValue(-2,[true,false]),true);
  assert.deepEqual(evaluate([[1,2,3],[-1,-2,-3]],[false,false,false]),[false,true]);
  assert.deepEqual(evaluate([[1,2,3],[-1,-2,-3]],[true,false,false]),[true,true]);
});
test('starter and unique preset witness',()=>{
  for (const id of ['starter','unique']) {
    const p=presets(id);assert(validateFormula(p.n,p.clauses));
    const r=solve(p.n,p.clauses);assert(r.satisfiable);assert(evaluate(p.clauses,r.bits).every(Boolean));
  }
  const p=presets('unique'), r=solve(p.n,p.clauses);
  assert.equal(bitString(r.bits),'101');assert.equal(r.attempts,6);
  assert.equal(Array.from({length:8},(_,i)=>evaluate(p.clauses,assignmentAt(3,i)).every(Boolean)).filter(Boolean).length,1);
});
test('impossible lock requires exactly 8 checks',()=>{
  const p=presets('impossible');const {literalChecks,...result}=solve(p.n,p.clauses);assert(literalChecks>0);assert.deepEqual(result,{satisfiable:false,bits:null,attempts:8,total:8});
});
test('empty formula and input constraints',()=>{
  assert.deepEqual(solve(3,[]),{satisfiable:true,bits:[false,false,false],attempts:1,total:8,literalChecks:0});
  assert.equal(validateFormula(3,[[1,-1,2]]),false);
  assert.equal(validateFormula(3,[[1,2,4]]),false);
  assert.equal(validateFormula(3,[[1,2]]),false);
  assert.equal(validateFormula(3,Array.from({length:33},()=>[1,2,3])),false);
  assert.throws(()=>solve(2,[]));
});
test('resize keeps valid rules and assignments',()=>{
  assert.deepEqual(resizeFormula(3,[[1,2,3],[1,-2,4]],[true,false,true,true]),{clauses:[[1,2,3]],bits:[true,false,true],removed:1});
  assert.deepEqual(resizeFormula(5,[[1,2,3]],[true,false,true]).bits,[true,false,true,false,false]);
});
test('enumeration covers all 4096 distinct assignments',()=>{
  let set=new Set(Array.from({length:4096},(_,i)=>bitString(assignmentAt(12,i))));
  assert.equal(set.size,4096);assert(set.has('000000000000'));assert(set.has('111111111111'));
});
test('random solver cross-check against independent direct truth table',()=>{
  for(let n=3;n<=8;n++)for(let trial=0;trial<50;trial++){
    const cs=randomFormula(n,Math.min(32,trial));assert(validateFormula(n,cs));
    const expected=Array.from({length:2**n},(_,i)=>i.toString(2).padStart(n,'0')).find(b=>cs.every(c=>c.some(l=>b[Math.abs(l)-1]===(l>0?'1':'0'))));
    const r=solve(n,cs);assert.equal(r.satisfiable,expected!==undefined);
    if(expected!==undefined){assert.equal(bitString(r.bits),expected);assert.equal(r.attempts,parseInt(expected,2)+1)}
    else assert.equal(r.attempts,2**n);
  }
});

import {smartSolve} from '../site/sat.mjs';
test('smart solver correctly handles both example presets and UNSAT',()=>{
 for(const id of ['starter','unique','impossible','mechanical']){
   const p=presets(id),r=smartSolve(p.n,p.clauses),brute=solve(p.n,p.clauses);
   assert.equal(r.satisfiable,brute.satisfiable);
   if(r.satisfiable){assert(evaluate(p.clauses,r.bits).every(Boolean));assert(r.excluded<2**p.n)}
   else assert.equal(r.excluded,2**p.n);
   assert.equal(r.trace.at(-1).kind,r.satisfiable?'sat':'unsat');
 }
});
test('DPLL enumerates only valid forced and excluded subcubes; cross-check 600 random formulas',()=>{
 for(let n=3;n<=8;n++)for(let trial=0;trial<100;trial++){
   const cs=randomFormula(n,Math.min(32,trial));const r=smartSolve(n,cs),b=solve(n,cs);
   assert.equal(r.satisfiable,b.satisfiable);
   if(r.satisfiable)assert(evaluate(cs,r.bits).every(Boolean));
   else assert.equal(r.excluded,2**n);
   const pruned=new Set();
   for(const t of r.trace){
     if(t.kind!=='force'&&t.kind!=='conflict')continue;
     const prefix=t.bits.slice();
     if(t.kind==='force')prefix[t.variable-1]=!prefix[t.variable-1];
     let removed=0;
     for(let i=0;i<2**n;i++){
       const candidate=assignmentAt(n,i);
       if(prefix.every((v,j)=>v===null||v===candidate[j])){
         assert(!pruned.has(i));assert(!evaluate(cs,candidate).every(Boolean));
         pruned.add(i);removed++;
       }
     }
     assert.equal(removed,t.removed);
     assert.equal(pruned.size,t.excluded);
   }
   assert.equal(pruned.size,r.excluded);
 }
});
test('empty formula smart search returns immediately without false pruning',()=>{
 const r=smartSolve(12,[]);assert.equal(r.excluded,0);assert.equal(r.decisions,0);assert(r.satisfiable);assert.equal(r.trace.length,2);
});

import {filterAssignments} from '../site/sat.mjs';
test('combination filter has 16 exact assignments and excludes each intended pair',()=>{
 assert.equal(filterAssignments([false,false,false]).filter(x=>x.allowed).length,16);
 for(const [i,expected] of [[0,['0010','0011']],[1,['1000','1100']],[2,['0110','1110']]]){
   const enabled=[false,false,false];enabled[i]=true;
   const rows=filterAssignments(enabled);assert.equal(rows.filter(x=>x.allowed).length,14);
   assert.deepEqual(rows.filter(x=>!x.allowed).map(x=>x.combination),expected);
 }
 for(let i=0;i<8;i++){
   const enabled=assignmentAt(3,i);
   const rows=filterAssignments(enabled);
   const k=enabled.filter(Boolean).length;
   assert.equal(rows.filter(x=>x.allowed).length,16-2*k);
   assert.equal(new Set(rows.map(x=>x.combination)).size,16);
 }
});

import {partialClauseValues} from '../site/sat.mjs';
test('mechanical zero witness verifies every clause with negations',()=>{
 const p=presets('mechanical'),r=smartSolve(p.n,p.clauses),final=r.trace.at(-1);
 assert.equal(bitString(r.bits),'0000');assert.equal(r.decisions,2);assert.equal(r.excluded,0);
 assert.deepEqual(final.freeVariables,[2,4]);
 assert.deepEqual(p.clauses.map(c=>partialClauseValues(c,r.bits)),[
 {values:[false,false,true],state:'true'},{values:[true,false,false],state:'true'},{values:[true,true,false],state:'true'}]);
 assert.deepEqual(p.clauses.map(c=>partialClauseValues(c,[false,null,false,null]).state),['true','true','true']);
 assert.deepEqual(partialClauseValues(p.clauses[0],[false,null,true,null]),{values:[false,null,false],state:'unknown'});
 assert.equal(partialClauseValues(p.clauses[0],[false,false,true,null]).state,'false');
 for(const b of [false,true])for(const d of [false,true])assert(evaluate(p.clauses,[false,b,false,d]).every(Boolean));
});

test('target 0101 and 12-dial shortcut have unique witnesses, sound pruning, shared work counts',()=>{
 for(const [id,expected,attempts] of [['target0101','0101',6],['shortcut','111111111111',4096]]){
   const p=presets(id),b=solve(p.n,p.clauses),r=smartSolve(p.n,p.clauses);
   assert.equal(bitString(b.bits),expected);assert.equal(bitString(r.bits),expected);assert.equal(b.attempts,attempts);
   assert.equal(Array.from({length:2**p.n},(_,i)=>evaluate(p.clauses,assignmentAt(p.n,i)).every(Boolean)).filter(Boolean).length,1);
   assert(r.literalChecks>0);assert(b.literalChecks>0);assert.equal(r.trace.at(-1).literalChecks,r.literalChecks);
   if(id==='shortcut'){assert.equal(r.excluded,4095);assert(r.literalChecks<b.literalChecks);assert(r.trace.some(x=>x.excluded===1024));}
   else assert(r.trace.some(x=>x.excluded===4));
 }
});

import {shortcutFilterGroups} from '../site/sat.mjs';
test('twelve-dial group filter is exact for every core rule subset and links toggle',()=>{
 const p=presets('shortcut');
 for(let mask=0;mask<256;mask++){
  const enabled=Array.from({length:7},(_,i)=>Boolean(mask&(1<<i))),links=Boolean(mask&128);
  const groups=shortcutFilterGroups(enabled,links),cs=p.clauses.filter((_,i)=>i<7?enabled[i]:links);
  const expected=Array(8).fill(0);
  for(let i=0;i<4096;i++){const bits=assignmentAt(12,i);if(evaluate(cs,bits).every(Boolean))expected[i>>9]++}
  assert.deepEqual(groups.map(g=>g.allowed),expected);
 }
 assert.equal(shortcutFilterGroups([true,true,false,false,false,false,false],false).reduce((a,g)=>a+g.allowed,0),3072);
 assert.equal(shortcutFilterGroups(Array(7).fill(true),true).reduce((a,g)=>a+g.allowed,0),1);
});

test('sparse formulas and sparse clauses fail validation',()=>{
  for (const clauses of [Array(1), [[1,,3]], [[1,undefined,3]]])
    assert.equal(validateFormula(3,clauses),false);
  assert.equal(validateFormula(3,[[1,-2,3]]),true);
});
test('growth curve, marker and label all use the tutorial rule count',async()=>{
  for(let n=12;n<=40;++n) assert.equal(verificationCost(n),n+4);
  const {readFile}=await import('node:fs/promises');
  const app=await readFile(new URL('../site/app.mjs', import.meta.url),'utf8');
  for (const call of ['series(verificationCost)','y(verificationCost(current))','num(verificationCost(current))'])
    assert.ok(app.includes(call),call);
});
