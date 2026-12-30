import {verificationCost,bitString,literalValue,evaluate,solve,presets,smartSolve,shortcutFilterGroups,partialClauseValues} from './sat.mjs';
const $ = id => document.getElementById(id);
const num = n => n.toLocaleString('en-US');
const sub = n => String(n).replace(/\d/g,c=>'₀₁₂₃₄₅₆₇₈₉'[Number(c)]);
const sup = n => String(n).replace(/\d/g,c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[Number(c)]);
const labelLiteral = z => (z<0?'¬':'')+'x'+sub(Math.abs(z));
const {n,clauses} = presets('shortcut');
let bits=Array(n).fill(false);
function hideResult(){const el=$('solveResult');el.hidden=true;el.replaceChildren();el.classList.remove('unsat')}
let smartResult=null,traceIndex=0;
const flipDefault=()=>{$('flipInsight').innerHTML='<span class="micro">SHARED DEPENDENCIES</span><p>Flip a dial to see which clauses it changes.</p>'};
function flip(i){
  const before=evaluate(clauses,bits);bits[i]=!bits[i];const after=evaluate(clauses,bits);
  const connected=clauses.map((c,j)=>c.some(l=>Math.abs(l)===i+1)?'C'+sub(j+1):null).filter(Boolean);
  const fixed=[],broken=[];after.forEach((v,j)=>{if(v&&!before[j])fixed.push('C'+sub(j+1));if(!v&&before[j])broken.push('C'+sub(j+1))});
  const message=$('flipInsight');message.innerHTML='<span class="micro">SHARED DEPENDENCIES</span><p></p>';
  message.querySelector('p').textContent='x'+sub(i+1)+' → '+Number(bits[i])+' · '+(connected.length?'Linked to '+connected.join(', ')+'. ':'Not linked to any rules. ')+(fixed.length?'Satisfied '+fixed.join(', ')+'. ':'')+(broken.length?'Broke '+broken.join(', ')+'. ':'')+(!fixed.length&&!broken.length?'No clause changed truth value.':'');
  hideResult();refresh();
}
function renderDials(){
  $('dials').replaceChildren();
  bits.forEach((_,i)=>{
    const button=document.createElement('button');
    button.className='dial';button.type='button';
    button.innerHTML='<span class="dial-name">x'+sub(i+1)+'</span><span class="dial-bit">0</span><small>FLIP</small>';
    button.addEventListener('click',()=>flip(i));
    $('dials').append(button);
  });
}
function renderClauses(){
  const container=$('clauses');container.replaceChildren();
  clauses.forEach((clause,i)=>{
    if(i===0||i===7){const group=document.createElement('div');group.className='rule-group-title';group.textContent=i===0?'CORE CONSTRAINTS · C₁–C₇':'LINKED CONSTRAINTS · C₈–C₁₆';container.append(group)}
    const row=document.createElement('div');row.className='clause';row.dataset.clause=i;
    const idx=document.createElement('span');idx.className='clause-index';idx.textContent='C'+sub(i+1);idx.title='Rule '+(i+1);
    const literalRow=document.createElement('div');literalRow.className='literal-row';
    clause.forEach((lit,j)=>{
      if(j){const or=document.createElement('span');or.className='or-mark';or.textContent='∨';or.setAttribute('aria-hidden','true');literalRow.append(or)}
      const term=document.createElement('span');term.className='fixed-literal';term.dataset.literal=String(lit);term.textContent=labelLiteral(lit);literalRow.append(term);
    });
    const end=document.createElement('div');end.className='clause-end';const status=document.createElement('span');status.className='clause-status';end.append(status);
    row.append(idx,literalRow,end);container.append(row);
  });
}
function refresh(){
  refreshSmartContext();
  const results=evaluate(clauses,bits),satisfied=results.filter(Boolean).length,open=satisfied===clauses.length;
  const percent=clauses.length?Math.round(100*satisfied/clauses.length):100;
  $('assignment').textContent=bitString(bits);
  Array.from($('dials').children).forEach((d,i)=>{
    d.dataset.value=Number(bits[i]);d.querySelector('.dial-bit').textContent=Number(bits[i]);d.setAttribute('aria-pressed',String(bits[i]));d.setAttribute('aria-label','Dial x'+(i+1)+', '+Number(bits[i])+', '+(bits[i]?'true':'false')+'. Flip dial.');
  });
  $('lockBadge').classList.toggle('unlocked',open);
  $('lockBadge').innerHTML='<span class="status-dot"></span> '+(open?'UNLOCKED':'LOCKED');
  $('lockVisual').classList.toggle('unlocked',open);
  $('lockTitle').textContent=open?'Click! The lock is open.':'The lock is closed.';
  $('lockHint').textContent=open?'All rules are satisfied by these dials.':(clauses.length-satisfied)+' '+(clauses.length-satisfied===1?'rule still needs':'rules still need')+' to be satisfied.';
  $('satisfiedBar').style.width=percent+'%';
  $('satisfactionText').textContent=satisfied+' / '+clauses.length+' rules satisfied';
  $('satisfactionPercent').textContent=percent+'%';
  $('clauseCount').textContent=clauses.length+' '+(clauses.length===1?'rule':'rules');
  $('formula').textContent=clauses.length?clauses.map(c=>'('+c.map(labelLiteral).join(' ∨ ')+')').join(' ∧ '):'TRUE (empty conjunction)';
  $('clauses').querySelectorAll('.clause').forEach((row,i)=>{
    row.querySelectorAll('.fixed-literal').forEach((term,j)=>{
      const val=literalValue(clauses[i][j],bits);
      term.classList.toggle('true-literal',val);term.classList.toggle('false-literal',!val);
      term.setAttribute('aria-label',labelLiteral(clauses[i][j])+' is '+(val?'true':'false'));
    });
    const state=row.querySelector('.clause-status');state.textContent=results[i]?'✓ TRUE':'× FALSE';state.classList.toggle('satisfied',results[i]);state.setAttribute('aria-label',results[i]?'Satisfied':'Unsatisfied');
  });
}
$('zeroBtn').addEventListener('click',()=>{bits=bits.map(()=>false);hideResult();flipDefault();refresh()});
$('randomBtn').addEventListener('click',()=>{bits=bits.map(()=>Math.random()<.5);hideResult();flipDefault();refresh()});
$('solveBtn').addEventListener('click',()=>{
  const r=solve(n,clauses),el=$('solveResult');
  el.hidden=false;el.classList.toggle('unsat',!r.satisfiable);el.replaceChildren();
  const title=document.createElement('strong'),body=document.createElement('p'),detail=document.createElement('p');
  if(r.satisfiable){bits=r.bits;flipDefault();refresh();title.textContent='SAT — A satisfying assignment exists';body.textContent='Combination: '+bitString(bits)+' · '+bits.map((b,i)=>'x'+sub(i+1)+'='+Number(b)).join(', ');detail.textContent=num(r.attempts)+' of '+num(r.total)+' candidates checked in binary order. Stopped at the first solution.'}
  else{title.textContent='UNSAT — No satisfying assignment';body.textContent='Every possible combination fails at least one rule.';detail.textContent='All '+num(r.total)+' candidates checked. The formula is unsatisfiable.'}
  el.append(title,body,detail);
});
const traceNames={start:'All dials undecided',force:'Forced dial',conflict:'Contradiction found',decide:'Try a branch',backtrack:'Backtrack',sat:'Satisfying assignment',unsat:'No solution exists'};
const activeName=()=>'12-dial shortcut lock';
const traceVar=i=>'x'+sub(i);
const traceLiteral=l=>(l<0?'¬':'')+traceVar(Math.abs(l));
function refreshSmartContext(){
  $('activeLockName').textContent=activeName();
  $('activeLockSize').textContent=n+' dials · '+clauses.length+' '+(clauses.length===1?'clause':'clauses');
  $('activeLockFormula').textContent=clauses.length?clauses.map(c=>'('+c.map(traceLiteral).join(' ∨ ')+')').join(' ∧ '):'TRUE (empty conjunction)';
  const sample=$('activeExampleNote');sample.hidden=false;
  sample.textContent='Seven clauses force x₁, x₂ and x₃ to 1. Nine overlapping rules force the other dials to 1 once x₁ and x₂ are 1. Both solvers run this exact formula.';

}
function renderClauseProof(item){
  const proof=$('traceProof');proof.hidden=item.kind==='unsat';$('traceFree').hidden=true;
  if(item.kind==='unsat')return;
  const rows=$('traceClauseRows');rows.replaceChildren();
  let verified=0;
  clauses.forEach((clause,i)=>{
    const {values,state}=partialClauseValues(clause,item.bits);if(state==='true')verified++;
    const row=document.createElement('div');row.className='trace-clause-row '+state+(item.rule===i+1?' trace-active-clause':'');
    const title=document.createElement('span');title.className='trace-clause-name';title.textContent='C'+sub(i+1);
    const terms=document.createElement('div');terms.className='trace-terms';
    clause.forEach((lit,j)=>{
      if(j){const or=document.createElement('span');or.className='trace-or';or.textContent='∨';terms.append(or)}
      const term=document.createElement('span');term.className='trace-term '+(values[j]===null?'unknown':values[j]?'true':'false');
      const name=document.createElement('b');name.textContent=traceLiteral(lit);
      const value=document.createElement('small');value.textContent=values[j]===null?'UNKNOWN':values[j]?'TRUE':'FALSE';
      term.append(name,value);terms.append(term);
    });
    const status=document.createElement('span');status.className='trace-clause-status '+state;status.textContent=state==='true'?'✓ TRUE':state==='false'?'× FALSE':'? UNDECIDED';
    row.append(title,terms,status);rows.append(row);
  });
  $('traceProofCount').textContent=verified+' / '+clauses.length+' clauses true';
  if(!clauses.length){const p=document.createElement('p');p.textContent='There are no clauses, so every assignment satisfies the formula.';rows.append(p)}
  if(item.kind==='sat'&&item.freeVariables?.length){
    const names=item.freeVariables.map(traceVar),count=2**names.length;
    $('traceFree').hidden=false;$('traceFree').textContent=names.join(', ')+' '+(names.length===1?'was':'were')+' unconstrained after the other decisions. The solver fills '+(names.length===1?'it':'them')+' with 0, but all '+num(count)+' completions of that partial assignment satisfy every rule.';
  }
}
function renderTrace(){
  if(!smartResult)return;
  const item=smartResult.trace[traceIndex],last=smartResult.trace.length-1;
  $('traceBox').hidden=false;$('traceStep').textContent='Step '+(traceIndex+1)+' / '+(last+1);
  $('traceKind').textContent=traceNames[item.kind];$('traceMessage').textContent=item.message;
  $('traceLockName').textContent=activeName()+' · '+n+' dials · '+clauses.length+' '+(clauses.length===1?'clause':'clauses');
  $('traceBits').replaceChildren();
  item.bits.forEach((value,i)=>{
    const node=document.createElement('div');node.className='trace-bit '+(value===null?'unknown':value?'one':'zero')+(item.variable===i+1?' highlight':'');
    const name=document.createElement('small');name.textContent=traceVar(i+1);
    const text=document.createElement('span');text.textContent=value===null?'?':Number(value);
    node.append(name,text);$('traceBits').append(node);
  });
  renderClauseProof(item);
  $('traceTotal').textContent=num(smartResult.total);$('traceExcluded').textContent=num(item.excluded);
  const pct=100*item.excluded/smartResult.total;$('tracePct').textContent=pct.toLocaleString('en-US',{maximumFractionDigits:2})+'%';$('traceBar').style.width=pct+'%';
  $('traceDecisions').textContent=num(item.decisions);$('traceForced').textContent=num(item.forced);$('traceConflicts').textContent=num(item.conflicts);$('traceWork').textContent=num(item.literalChecks);
  $('stepPrev').disabled=traceIndex===0;$('stepNext').disabled=traceIndex===last;$('stepEnd').disabled=traceIndex===last;$('stepConflict').disabled=!smartResult.trace.some(x=>x.kind==='conflict');
  $('applySmart').hidden=item.kind!=='sat';
}
function runComparison(){
  const brute=solve(n,clauses);smartResult=smartSolve(n,clauses);traceIndex=0;
  $('bruteMetric').textContent=num(brute.attempts);
  $('bruteSummary').textContent=(brute.satisfiable?'SAT · first solution '+bitString(brute.bits):'UNSAT · every candidate failed')+' · '+num(brute.total)+' total possibilities';
  $('smartMetric').textContent=num(smartResult.excluded);
  $('smartSummary').textContent=(smartResult.satisfiable?'SAT · solution '+bitString(smartResult.bits):'UNSAT · all branches ruled out')+' · '+num(smartResult.decisions)+' branch decisions, '+num(smartResult.forced)+' forced assignments';
  $('bruteWork').textContent=num(brute.literalChecks);$('smartWork').textContent=num(smartResult.literalChecks);
  const work=$('workComparison');work.hidden=false;
  if(brute.literalChecks===0&&smartResult.literalChecks===0)work.textContent='Neither algorithm inspected a literal: the empty formula is immediately satisfied.';
  else if(brute.literalChecks>smartResult.literalChecks)work.textContent='DPLL performed '+num(brute.literalChecks-smartResult.literalChecks)+' fewer literal inspections ('+(100*(1-smartResult.literalChecks/brute.literalChecks)).toFixed(1)+'% fewer) on this formula. It eliminated groups of assignments without individually testing them.';
  else if(brute.literalChecks<smartResult.literalChecks)work.textContent='Brute force performed '+num(smartResult.literalChecks-brute.literalChecks)+' fewer literal inspections on this formula. A small or easy instance does not necessarily benefit from extra deduction work.';
  else work.textContent='Both algorithms performed the same number of literal inspections on this formula.';
  renderTrace();
}
$('compareBtn').addEventListener('click',runComparison);
$('stepPrev').addEventListener('click',()=>{if(smartResult&&traceIndex>0){traceIndex--;renderTrace()}});
$('stepNext').addEventListener('click',()=>{if(smartResult&&traceIndex<smartResult.trace.length-1){traceIndex++;renderTrace()}});
$('stepConflict').addEventListener('click',()=>{if(smartResult){const first=smartResult.trace.findIndex(x=>x.kind==='conflict');if(first>=0){traceIndex=first;renderTrace()}}});
$('stepEnd').addEventListener('click',()=>{if(smartResult){traceIndex=smartResult.trace.length-1;renderTrace()}});
$('applySmart').addEventListener('click',()=>{if(smartResult?.satisfiable&&smartResult.trace[traceIndex].kind==='sat'){bits=[...smartResult.bits];hideResult();flipDefault();refresh();$('lab').scrollIntoView({behavior:'smooth'})}});
const filterToggles=[];
const filterList=$('filterRuleList');
for(let i=0;i<7;i++){
  const label=document.createElement('label');label.className='filter-rule filter-core-rule';
  const checkbox=document.createElement('input');checkbox.type='checkbox';checkbox.checked=i<2;checkbox.id='filterRule'+(i+1);
  const copy=document.createElement('span');const strong=document.createElement('strong');strong.textContent='C'+sub(i+1)+' · '+clauses[i].map(labelLiteral).join(' ∨ ');
  const small=document.createElement('small');small.textContent='Excludes '+i.toString(2).padStart(3,'0')+'… (512 combinations)';
  copy.append(strong,small);label.append(checkbox,copy);filterList.append(label);filterToggles.push(checkbox);
}
function refreshFilters(){
  const enabled=filterToggles.map(x=>x.checked),rows=shortcutFilterGroups(enabled,$('filterLinks').checked);
  const container=$('filterCombinations');container.replaceChildren();
  rows.forEach(({prefix,total,allowed,excludedBy})=>{
    const cell=document.createElement('div');cell.className='filter-cell group-cell '+(allowed===total?'allowed':allowed===0?'excluded':'partial');
    const code=document.createElement('code');code.textContent=prefix+'…';
    const status=document.createElement('span');status.textContent=num(allowed)+' / '+num(total)+' allowed';
    const reason=document.createElement('small');reason.textContent=excludedBy?(allowed===0?'Excluded by ':'Filtered by ')+excludedBy:'All 512 possible';
    const bar=document.createElement('div');bar.className='group-bar';const fill=document.createElement('div');fill.style.width=allowed/total*100+'%';bar.append(fill);
    cell.setAttribute('aria-label',prefix+' prefix: '+allowed+' of '+total+' combinations allowed');
    cell.append(code,status,bar,reason);container.append(cell);
  });
  const remaining=rows.reduce((sum,r)=>sum+r.allowed,0),excluded=4096-remaining;
  $('filterAllowed').textContent=num(remaining);$('filterExcluded').textContent=num(excluded);
  $('filterAllowedBar').style.width=remaining/4096*100+'%';$('filterExcludedBar').style.width=excluded/4096*100+'%';
  $('filterConclusion').textContent=remaining===1?'One combination remains: 111111111111. All 16 rules identify a unique solution.':num(remaining)+' combinations remain under the enabled subset of rules.';
}
[...filterToggles,$('filterLinks')].forEach(input=>input.addEventListener('change',refreshFilters));
function setFilters(mode){filterToggles.forEach((input,i)=>input.checked=mode==='all'||mode==='first'&&i<2);$('filterLinks').checked=mode==='all';refreshFilters()}
$('filterNone').addEventListener('click',()=>setFilters('none'));
$('filterFirstTwo').addEventListener('click',()=>setFilters('first'));
$('filterAll').addEventListener('click',()=>setFilters('all'));
refreshFilters();
for(let i=1;i<=12;i++){
  const dial=document.createElement('span');dial.className='schematic-dial';dial.textContent='x'+sub(i);(i<=3?$('coreDiagram'):$('linkedDiagram')).append(dial);
}
function estimate(candidates){
  const sec=candidates/1e6;
  if(sec<.001)return Number((sec*1e6).toPrecision(3)).toString()+' µs';
  if(sec<1)return (sec*1000).toPrecision(3).replace(/\.0+$/,'')+' ms';
  if(sec<60)return sec.toLocaleString('en-US',{maximumFractionDigits:2})+' s';
  if(sec<3600)return (sec/60).toFixed(1)+' min';
  if(sec<86400)return (sec/3600).toFixed(1)+' hours';
  return (sec/86400).toFixed(1)+' days';
}
const chart=$('growthChart');
function drawChart(current){
  const small=chart.parentElement.clientWidth<530;
  const W=small?380:720,H=small?250:290;
  const L=small?46:62,R=small?14:28,T=15,B=40,plotW=W-L-R,plotH=H-T-B;
  chart.setAttribute('viewBox','0 0 '+W+' '+H);
  const x=i=>L+(i-12)/28*plotW;
  const y=v=>T+(12.5-Math.log10(v))/12.5*plotH;
  const series=fn=>Array.from({length:29},(_,i)=>(i?'L':'M')+x(i+12).toFixed(1)+' '+y(fn(i+12)).toFixed(1)).join(' ');
  let grid='';
  const ticks=small?[0,3,6,9,12]:[0,2,4,6,8,10,12];
  const tickLabels=['1','10','100','1k','10k','100k','1M','10M','100M','1B','10B','100B','1T'];
  ticks.forEach(i=>{grid+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(10**i)+'" y2="'+y(10**i)+'" stroke="#26383b"/><text x="'+(L-8)+'" y="'+(y(10**i)+4)+'" text-anchor="end">'+tickLabels[i]+'</text>'});
  [12,20,30,40].forEach(i=>{grid+='<line x1="'+x(i)+'" x2="'+x(i)+'" y1="'+T+'" y2="'+(H-B)+'" stroke="#233336" stroke-dasharray="2 5"/><text x="'+x(i)+'" y="'+(H-B+18)+'" text-anchor="middle">'+i+'</text>'});
  chart.innerHTML='<g fill="#a3b4b4" font-family="ui-monospace,monospace" font-size="'+(small?11:12)+'">'+grid+'<text x="'+(L+plotW/2)+'" y="'+(H-4)+'" text-anchor="middle">n · Boolean variables</text></g>'+
    '<path d="'+series(i=>2**i)+'" fill="none" stroke="#b2a3ed" stroke-width="2.6" stroke-linecap="round"/>'+
    '<path d="'+series(verificationCost)+'" fill="none" stroke="#9ce6d2" stroke-width="2.6" stroke-linecap="round"/>'+
    '<line x1="'+x(current)+'" x2="'+x(current)+'" y1="'+T+'" y2="'+(H-B)+'" stroke="#d5e1dd" stroke-opacity=".65" stroke-dasharray="5 4"/>'+
    '<circle cx="'+x(current)+'" cy="'+y(2**current)+'" r="5" fill="#b2a3ed" stroke="#111a1e" stroke-width="2"/><circle cx="'+x(current)+'" cy="'+y(verificationCost(current))+'" r="5" fill="#9ce6d2" stroke="#111a1e" stroke-width="2"/>'+
    '<text x="'+(x(current)+(current>34?-7:7))+'" y="'+(T+11)+'" text-anchor="'+(current>34?'end':'start')+'" fill="#e8eee9" font-family="ui-monospace,monospace" font-size="12">n='+current+'</text>';
}
function updateGrowth(){
  const current=Number($('growthRange').value),candidates=2**current;
  $('growthN').textContent=current;
  $('growthRange').setAttribute('aria-valuetext',current+' variables, '+num(candidates)+' candidate assignments');
  $('verifyRules').textContent=num(verificationCost(current));
  $('combinationCount').textContent=num(candidates);
  $('powerLabel').textContent='2'+sup(current)+' assignments';
  $('timeEstimate').textContent=estimate(candidates);
  drawChart(current);
}
$('growthRange').addEventListener('input',updateGrowth);
window.addEventListener('resize',()=>drawChart(Number($('growthRange').value)));
renderDials();renderClauses();refresh();updateGrowth();
