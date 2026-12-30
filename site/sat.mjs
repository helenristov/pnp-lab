export const MIN_VARS = 3;
export const MAX_VARS = 12;
export const MAX_CLAUSES = 32;
export const bitString = bits => bits.map(Number).join('');
export const literalValue = (lit, bits) => lit > 0 ? Boolean(bits[lit-1]) : !bits[-lit-1];
export const evaluate = (clauses, bits) => clauses.map(c => c.some(l => literalValue(l, bits)));
export function partialClauseValues(clause,bits) {
  const values=clause.map(l=>bits[Math.abs(l)-1]===null?null:literalValue(l,bits));
  return {values,state:values.includes(true)?'true':values.includes(null)?'unknown':'false'};
}
export function validateFormula(n, clauses) {
  return Number.isInteger(n) && n >= MIN_VARS && n <= MAX_VARS &&
    Array.isArray(clauses) && clauses.length <= MAX_CLAUSES &&
    Array.from(clauses).every(c => Array.isArray(c) && c.length === 3 &&
      Array.from(c).every(l => Number.isInteger(l) && Math.abs(l) >= 1 && Math.abs(l) <= n) &&
      new Set(c.map(Math.abs)).size === 3);
}
export function assignmentAt(n, index) {
  return Array.from({length:n}, (_, i) => Boolean((index >> (n-i-1)) & 1));
}
export function solve(n, clauses) {
  if (!validateFormula(n, clauses)) throw new Error('Invalid 3-SAT formula');
  const total = 2 ** n;
  let literalChecks=0;
  for (let i=0; i<total; i++) {
    const bits = assignmentAt(n, i);
    if (Array.from(clauses).every(c => c.some(l => {literalChecks++;return literalValue(l,bits)}))) {
      return {satisfiable:true,bits,attempts:i+1,total,literalChecks};
    }
  }
  return {satisfiable:false,bits:null,attempts:total,total,literalChecks};
}
export function presets(id) {
  if(id==='target0101'||id==='shortcut'){
    const target=id==='target0101'?2:7;
    const core=Array.from({length:8},(_,i)=>assignmentAt(3,i).map((b,j)=>b?-(j+1):j+1)).filter((_,i)=>i!==target);
    return id==='target0101'?{n:4,clauses:[...core,[1,-2,4]]}:{n:12,clauses:[...core,...Array.from({length:9},(_,i)=>[-1,-2,i+4])]};
  }
  if(id==='mechanical') return {n:4,clauses:[[1,2,-3],[-1,3,4],[-2,-3,4]]};
  if(id==='unique') return {n:3,clauses:Array.from({length:8},(_,i)=>assignmentAt(3,i).map((b,j)=>b?-(j+1):j+1)).filter((_,i)=>i!==5)};
  if(id==='impossible') return {n:3,clauses:Array.from({length:8},(_,i)=>assignmentAt(3,i).map((b,j)=>b?-(j+1):j+1))};
  return {n:4,clauses:[[1,2,-3],[-1,3,4],[-2,-3,4],[1,-2,-4],[2,3,-4],[1,3,4]]};
}
export function randomFormula(n, count, random=Math.random) {
  const clauses = Array.from({length:count},()=>{
    const pool=Array.from({length:n},(_,i)=>i+1);
    return Array.from({length:3},()=>{
      const v=pool.splice(Math.floor(random()*pool.length),1)[0];
      return random()<0.5 ? v : -v;
    });
  });
  return clauses;
}
export function resizeFormula(n, clauses, bits) {
  const kept=clauses.filter(c=>c.every(l=>Math.abs(l)<=n));
  return {clauses:kept,bits:Array.from({length:n},(_,i)=>Boolean(bits[i])),removed:clauses.length-kept.length};
}

// Complete DPLL search with unit propagation and conflict pruning.
// A trace tracks disjoint eliminated subcubes; a satisfying witness stops the search.
export function smartSolve(n,clauses) {
  if(!validateFormula(n,clauses)) throw new Error('Invalid 3-SAT formula');
  const total=2**n; const trace=[];
  let excluded=0,decisions=0,forced=0,conflicts=0,literalChecks=0;
  function record(kind,bits,message,extra={}) {
    trace.push({kind,bits:[...bits],message,excluded,decisions,forced,conflicts,literalChecks,...extra});
  }
  const unknowns=b=>b.reduce((s,v)=>s+(v===null),0);
  const val=(l,b)=>{literalChecks++;return b[Math.abs(l)-1]===null?null:(l>0?b[l-1]:!b[-l-1])};
  const vn=l=>'x'+Math.abs(l);
  record('start',Array(n).fill(null),'Start with all dials unknown. The solver can reason about entire groups of combinations.');
  function visit(input) {
    const b=[...input]; let changed;
    do {
      changed=false;let all=true;
      for(let i=0;i<clauses.length;i++){
        const c=clauses[i],values=c.map(l=>val(l,b));
        if(values.includes(true))continue;
        all=false;
        const unassigned=c.filter((_,j)=>values[j]===null);
        if(!unassigned.length){
          const removed=2**unknowns(b);excluded+=removed;conflicts++;
          record('conflict',b,'Rule C'+(i+1)+' is false for every completion of this partial assignment. Eliminate '+removed+' combination'+(removed===1?'':'s')+'.',{rule:i+1,removed});
          return null;
        }
        if(unassigned.length===1){
          const l=unassigned[0],removed=2**(unknowns(b)-1);b[Math.abs(l)-1]=l>0;excluded+=removed;forced++;changed=true;
          record('force',b,'Rule C'+(i+1)+' has only one undecided literal. It forces '+vn(l)+'='+Number(l>0)+', eliminating '+removed+' incompatible completion'+(removed===1?'':'s')+'.',{rule:i+1,variable:Math.abs(l),removed});
        }
      }
      if(all){
        const witness=b.map(v=>v??false),freeVariables=b.flatMap((v,i)=>v===null?[i+1]:[]);
        record('sat',witness,'All clauses are satisfied. '+(freeVariables.length?'The remaining '+freeVariables.length+' undecided dial'+(freeVariables.length===1?' is':'s are')+' set to 0 to display a complete witness.':'A valid combination has been found.'),{freeVariables});
        return witness;
      }
    }while(changed);
    const counts=Array(n).fill(0);
    for(const c of clauses)if(!c.some(l=>val(l,b)===true))for(const l of c)if(b[Math.abs(l)-1]===null)counts[Math.abs(l)-1]++;
    const max=Math.max(...counts);const index=counts.findIndex((count,j)=>count===max&&b[j]===null);
    for(const option of [false,true]){
      const next=[...b];next[index]=option;decisions++;
      record('decide',next,'Try x'+(index+1)+'='+Number(option)+'; it appears in '+counts[index]+' currently unresolved rule'+(counts[index]===1?'':'s')+'. This is a search decision, not a logical deduction.',{variable:index+1});
      const witness=visit(next);if(witness)return witness;
      record('backtrack',b,'Backtrack from the contradictory branch; its ruled-out combinations stay excluded.',{variable:index+1});
    }
    return null;
  }
  const bits=visit(Array(n).fill(null));
  if(!bits)record('unsat',Array(n).fill(null),'Every branch was ruled out; no satisfying assignment exists.');
  return {satisfiable:bits!==null,bits,total,excluded,decisions,forced,conflicts,literalChecks,trace};
}


// Each 4-bit assignment is retained exactly when every enabled clause is true.
export function filterAssignments(enabled) {
  const {n,clauses}=presets('mechanical');
  return Array.from({length:2**n},(_,i)=>{
    const bits=assignmentAt(n,i);
    const failed=evaluate(clauses,bits).flatMap((v,j)=>enabled[j]&&!v?[j+1]:[]);
    return {combination:bitString(bits),failed,allowed:failed.length===0};
  });
}

// The fixed 12-dial puzzle has 8 core-prefix groups, each initially 512 completions.
export function shortcutFilterGroups(coreEnabled,linkedEnabled) {
  return Array.from({length:8},(_,i)=>{
    const prefix=bitString(assignmentAt(3,i));
    const coreBlocked=i<7&&Boolean(coreEnabled[i]);
    const linkRestricts=linkedEnabled&&prefix.startsWith('11');
    return {prefix,total:512,allowed:coreBlocked?0:linkRestricts?1:512,excludedBy:coreBlocked?'C'+(i+1):linkRestricts?'C8–C16':null};
  });
}

// One check per rule in the tutorial family.
export const verificationCost = n => n + 4;
