from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from xml.sax.saxutils import escape
import re
from typeset import prepare

W,H=612,792
L,R=48,564
U=R-L
navy='#112C34'; ink='#1B3036'; muted='#455E65'; teal='#006C65'; turquoise='#6CE6CB'; mint='#DDF6EF'; paper='#FFFFFF'; line='#C8D8D8'; lavender='#EDEAF6'; purple='#6C4488'; fog='#F0F5F5'; rust='#9D422D'
c=canvas.Canvas(prepare('Hidden-Links.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Can we uncover hidden links between dials? | Boolean Lock Lab')
c.setAuthor('Boolean Lock Lab | Analysis prepared with ChatGPT')
c.setSubject('Hidden Boolean equivalences from short clauses under assumptions, with bounds and counterexamples.')
def col(h): return HexColor(h)
def rect(x,y,w,h,color,rad=0):
 c.setFillColor(col(color))
 c.roundRect(x,H-y-h,w,h,rad,stroke=0,fill=1)
def rule(y,x=L,w=U,color=line,s=.65):
 c.setStrokeColor(col(color));c.setLineWidth(s);c.line(x,H-y,x+w,H-y)
def txt(x,y,s,font='S',sz=11,color=ink,align='left'):
 face=fm.getFont(font).face
 missing=[a for a in s if ord(a) not in face.charWidths]
 if missing: print('missing',font,missing)
 c.setFillColor(col(color)); c.setFont(font,sz)
 if align=='right': c.drawRightString(x,H-y,s)
 elif align=='center': c.drawCentredString(x,H-y,s)
 else: c.drawString(x,H-y,s)
def p(y,s,fs=11.05,leading=15.65,f='L',x=L,w=U,color=ink,align=TA_LEFT):
 s=re.sub(r'\{([^}]+)\}',lambda m:'<font name="D" size="%.2f">%s</font>'%(fs*.963,m.group(1)),s)
 s=re.sub(r'`([^`]+)`',lambda m:'<font name="M" size="%.2f">%s</font>'%(fs*1.02,m.group(1)),s)
 st=ParagraphStyle('body',fontName=f,fontSize=fs,leading=leading,textColor=col(color),alignment=align,splitLongWords=0,allowWidows=1,allowOrphans=1)
 a=Paragraph(s,st)
 _,h=a.wrap(w,H*2)
 a.drawOn(c,x,H-y-h)
 return y+h
def sub(y,s):
 txt(L,y+14,s,'SB',15.1,navy)
 return y+21
def head(n,topic):
 c.bookmarkPage('pg'+str(n));c.addOutlineEntry(topic,'pg'+str(n))
 rect(L,26,5,11,teal);rect(L+7,30,5,7,purple);rect(L+14,23,5,14,teal)
 txt(L+28,36,'BOOLEAN LOCK LAB','SB',9.6,teal)
 txt(L+130,36,'/   RESEARCH NOTE  05','M',8.6,muted)
 txt(R,36,topic.upper(),'M',8.7,muted,'right')
 rule(47)
 rule(751)
 txt(L,768,'13 DEC 2026     /     EXPLORATORY ANALYSIS','M',8.1,muted)
 txt(R,768,f'{n:02d}  /  06','M',8.8,teal,'right')
def end(n,y):
 print('page',n,'ends at',round(y,1)); assert y < 742; c.showPage()
def title(s,sz=26.8):
 assert fm.stringWidth(s,'LB',sz)<U,(s,fm.stringWidth(s,'LB',sz))
 txt(L,84,s,'LB',sz,navy)
def caption(y,s):
 return p(y,s,9.7,12.5,'S',color=muted)
def step(y,i,name,s):
 txt(L,y+11,str(i).zfill(2),'M',11,teal)
 return p(y,'<b>'+name+'</b> '+s,10.8,14.7,'S',x=L+28,w=U-28)+7
def box(y,h,fill=fog):
 rect(L,y,U,h,fill,6)
def center(y,s,sz=12.5,color=teal):
 txt(W/2,y,s,'D',sz,color,'center')
def cite(y,num,s,url):
 txt(L,y+9,'['+str(num)+']','M',8.5,teal)
 bottom=p(y,s,9.05,11.3,'S',x=L+20,w=U-22,color=muted)
 c.linkURL(url,(L,H-bottom-1,R,H-y+2),relative=0,thickness=0)
 return bottom+2.5
def note(y,body,fs=11.2):
 height=Paragraph(re.sub(r'[{}]','',body),ParagraphStyle('measure',fontName='S',fontSize=fs,leading=15.3)).wrap(U-32,1000)[1]+22
 box(y,height,mint)
 bottom=p(y+9,body,fs,15.3,'S',x=L+14,w=U-28,color=navy)
 return max(bottom+10,y+height)
def table(y,heads,rows,widths,ht=24):
 assert sum(widths)==U
 for j,row in enumerate([heads]+rows):
  rect(L,y,U,ht,navy if j==0 else (fog if j%2 else paper),2)
  x=L
  for i,(a,width) in enumerate(zip(row,widths)):
   font='SB' if j==0 or i==0 else 'S'
   sz=10.3 if j else 9.65
   assert fm.stringWidth(a,font,sz)<width-8,(a,width)
   txt(x+(10 if i==0 else width/2),y+ht/2+3.6,a,font,sz,paper if j==0 else (teal if i==0 else ink),'left' if i==0 else 'center')
   x+=width
  y+=ht
 rule(y)
 return y
def eq(y,s):
 box(y,34,fog)
 center(y+21.6,s,12,navy)
 return y+43

from pathlib import Path
import json
from collections import Counter
root=Path(__file__).resolve().parents[2] / 'experiments' / 'hidden-links'
data=json.loads((root/'results/trials.json').read_text())
example=json.loads((root/'results/shuffled1152.json').read_text())
def body(y,s):
 return p(y,s,10.95,15.3)
def eyebrow(y,s):
 txt(L,y+10,s.upper(),'SB',9.6,teal)
 return y+16
def banner(y,items):
 box(y,71,navy)
 for j,(a,b) in enumerate(items):
  x=L+(j+0.5)*U/len(items)
  txt(x,y+32,a,'M',19.5,turquoise,'center')
  txt(x,y+52,b,'S',10.3,paper,'center')
 return y+71
def arrow(x1,x2,y):
 c.setLineWidth(1.25)
 c.setStrokeColor(col('#88BEBC'))
 for a,b in [(x1,y),(x2-4,y-3),(x2-4,y+3)]:
  c.line(a,H-b,x2,H-y)

# 1
head(1,'A link no rule states')
title('Can we uncover hidden links between dials?',23.5)
y=p(99,'Dials 1 and 1,098 never appear together in any of 11,520 rules. Yet whenever this lock opens, the two dials point in opposite directions. Here is how a program discovered that.',13,17.6,'S',color=teal)
y=body(y+11,'A literal is a test such as “dial 46 reads 1.” Each three-literal rule needs one true test. A key must pass every rule. The program first proves small implications by ruling out impossible settings, then follows those implications across the lock.')
y+=12
box(y,157,navy)
facts={tuple(c) for c in example['recovered']['history'][0]['facts']}
for i,(row,subtitle) in enumerate([([1,46,-130,-689,209,-1098],'IF DIAL 1 IS ON'),([-1098,676,-774,-481,-1127,1],'IF DIAL 1,098 IS OFF')]):
 for a,b in zip(row,row[1:]):
  assert tuple(sorted((-a,b),key=abs)) in facts
 yy=y+14+67*i
 txt(L+15,yy+6,subtitle,'M',9,turquoise)
 for j,x in enumerate(row):
  xx=L+14+j*84
  rect(xx,yy+15,68,34,'#22454C' if j not in (0,5) else '#265C5A',5)
  txt(xx+34,yy+36.2,str(abs(x))+'='+str(int(x>0)),'M',11.4,paper,'center')
  if j<5:arrow(xx+70,xx+82,yy+32)
txt(L+15,y+147,'An arrow means the test on the left forces the one on the right in every valid key.','S',9.8,'#C1D9D9')
y=body(y+169,'The top path rules out both dials being 1. The return path rules out both being 0. Two possibilities remain, {01} and {10}. Both occur in valid keys. We can now represent these two dials by one bit and recover the other by flipping it.')
y=sub(y+12,'What the search recovered')
y=body(y+2,'The solver received a shuffled list of clauses with no group labels or answer key. It recovered all 24 groups of 48 dials, including which dials in each group had reversed labels. Any one dial in a group determines the other 47. The lock has exactly {2²⁴} valid keys by construction.')
y=banner(y+12,[('1,152','dials in the input'),('24','independent choices'),('27,072','equal or opposite pairs')])
y=body(y+12,'We designed this lock to test whether the relationships could be recovered. On 100 random 64-dial locks, the stronger version of the method decided only one and missed every nonconstant equal or opposite pair. Both findings matter for understanding the limits of this approach.')
y=caption(y+12,'Boolean Lock Lab  /  Prepared with ChatGPT. This study builds on Note 04 [1]. The method combines established SAT techniques. The examples and results describe this implementation, with no claim of priority.')
end(1,y)

# 2
head(2,'The algorithm')
title('Turn an impossible pair into a rule')
y=body(100,'Suppose we want to know if turning on A requires B to be on. Try the one setting that would disprove it, {A = 1} and {B = 0}. A contradiction proves the implication. When the check finds no contradiction, the question stays open.')
y=sub(y+10,'A link hidden in six rules')
y=body(y+1,'These six rules never mention A and B together. The symbols {¬} and {∨} mean NOT and OR. Under the trial setting, each first alternative fails. Each resulting pair gives the implication shown.')
y+=10
box(y,144,fog)
txt(L+14,y+17,'ORIGINAL RULE','M',9,teal)
txt(L+231,y+17,'TEST THAT REMAINS','M',9,teal)
txt(L+400,y+17,'IMPLICATION','M',9,teal)
for i,(x,z,b) in enumerate([('¬A ∨ ¬h ∨ r','¬h ∨ r','h → r'),('B ∨ ¬r ∨ s','¬r ∨ s','r → s'),('B ∨ ¬s ∨ ¬h','¬s ∨ ¬h','s → ¬h'),('¬A ∨ h ∨ t','h ∨ t','¬h → t'),('¬A ∨ ¬t ∨ u','¬t ∨ u','t → u'),('B ∨ ¬u ∨ h','¬u ∨ h','u → h')]):
 if i==3:rule(y+81,L+11,U-22)
 for x0,v in [(14,x),(231,z),(400,b)]:
  txt(L+x0,y+36+i*18.4,v,'D',11.35,(purple if i>=3 else teal) if x0==400 else ink)
y=body(y+156,'If h is on, the first three rules force it off. If h is off, the last three force it on. Neither value works. We have proved {A → B}. This proof works even when the five intermediate dials appear in other rules.')
y=sub(y+10,'How to find the links without knowing which dials matter')
y=step(y+2,1,'Test one or two dials.','Keep all rules that become unit or binary under the assumptions, together with the existing short rules. Ignore the remaining triples for this test. A contradiction in this subset rules out the trial in the full lock.')
y=step(y,2,'Record a consequence.','For a failed single setting, record its opposite. For a failed pair, record that at least one setting must change. Check each short formula with a 2-SAT implication graph [2]. A literal and its negation reaching each other certify a contradiction.')
y=step(y,3,'Connect the implications.','In the graph of recorded rules, two mutually reachable literals always agree. Collapse each strongly connected component, carrying signs along. If a literal implies its own negation, set it false. Simplify and repeat until no new facts appear [3].')
y=step(y,4,'Try one more dial when stalled.','Choose the most frequent unfixed dial, breaking ties by lowest index. Run both values separately. Keep a relationship only when every case still possible proves it. An unresolved case counts as possible. This bounded look-ahead is related to earlier SAT work [4].')
y=caption(y+5,'The detector checks every reported key against the input. A contradiction rules out a branch. Anything left unresolved is UNKNOWN. Learning that some settings are impossible can help even if no complete key is found.')
end(2,y)
# 3
head(3,'Controlled experiments')
title('What survives the disguise?')
y=body(100,'The old six-dial ring has two keys. A 1 forces the next dial to 1 around the ring. A 0 forces its predecessor to 0. Note 04 needed all six positions to settle a fixed group. Now the program discovers all 15 pairwise equalities in one sweep and returns {000000}.')
y=body(y+9,'<b>Break one link.</b> Remove the last implication. The zeros can now precede a run of ones. A six-dial path has seven keys and no pair of dials that always agrees or always disagrees. The program correctly reports zero such pairs. The same comparison passed on 12, 30 and 60 dials.')
y=sub(y+12,'Shuffle the clauses and reverse the labels')
y=body(y+1,'To construct the larger lock, arrange 24 separate rings of 48 dials. Replace each directed link by the six clauses on page 2, drawing the intermediate dials from the same ring. This uses 6,912 rules. The implications force the ring to be uniform. Both uniform settings satisfy all six clauses of each link.')
y=body(y+9,'Add 4,608 distractors. Each contains two dials of one ring in opposite signs and a third dial chosen from the entire lock. They pass for every uniform ring setting. Every triple of dial positions is distinct. Permute dial labels, flip selected polarities everywhere, then shuffle clauses and literals. The detector receives only this final list.')
y+=11
y=table(y,['Input','Dials','Rules','Pairs recovered','Outcome'],[
 ['Ring','6','12','15','Key verified'],
 ['Open path','6','10','0','Key verified'],
 ['24 rings','1,152','11,520','27,072','Key verified'],
 ['28 rings + puzzle','1,120','11,276','21,840','28 dials left']],[124,62,82,121,127],21)
y=caption(y+7,'Pair counts include transitive consequences. One 48-dial group gives 48 × 47 / 2 = 1,128 pairs. They express 47 independent equalities or oppositions. We also recovered every group in ten smaller randomized constructions.')
y=sub(y+10,'Can the method uncover a second puzzle?')
y=body(y+1,'We repeated the experiment with 28 rings of 40 dials. For each of the 76 rules in the 28-dial lock from Note 04, we picked one representative of each relevant ring. This embeds the old puzzle in the larger formula. The solver found all 28 groups but could not decide the remaining puzzle.')
y=body(y+8,'Using just the discovered equalities and reversals, we rewrote the original rules on the representatives. The 76 surviving clauses encode the original problem up to relabeling. The fixed-group method from Note 04 solved it in five moves in this order. Reconstructing the full key passed all 11,276 rules.')
y=caption(y+10,'The large locks are constructed controls. The detector was given no hidden labels. Verification compared the discovered groups with the generator’s map and separately replayed the deductions from the shuffled clauses.')
end(3,y)

# 4
head(4,'A failure and a recovery')
title('When every pair test misses')
y=body(100,'A striking failure occurs when every clause uses three distinct dials and any two dials occur together in at most one clause. Such a formula is called linear 3-CNF. Regardless of the signs, our initial one- and two-dial tests derive nothing.')
y=sub(y+11,'Proof for the short-clause test')
y=step(y+4,1,'Set one dial.','Each new binary clause connects two remaining dials. Two such clauses cannot share a dial because that dial would occur with the assumed one twice. The edges are a matching, which is always satisfiable.')
y=step(y,2,'Set a second dial.','The binary part is now the union of at most two matchings. A shared triple can also produce one unit clause, but its remaining dial then appears in neither matching. It can be set independently.')
y=step(y,3,'Follow the edges.','Each component is a path or a cycle, possibly with two parallel edges. Orient the edges along the path or around the cycle. For each edge, set the dial at its head to satisfy that literal. No vertex receives two assignments. Thus all the retained clauses can pass.')
y=body(y+2,'The untouched triples may still be impossible. This proof applies to the partial 2-SAT test on page 2. The 31-dial locks S and U from Note 03 both give zero deductions. S has a unique key, while U has none. Allowing two levels of outer case splits decides both.')
y=sub(y+12,'A 10,795-rule puzzle with two keys')
y=body(y+1,'Label the dials 1 through 255. For distinct labels a and b, add the triple {(a, b, a ⊕ b)} once, ignoring order. Here {⊕} means bitwise XOR. Use a mix of positive and negative signs in each triple so that both constant keys work. Finally permute and flip labels. Each pair occurs exactly once. Independent counting found exactly two complementary keys.')
y+=11
y=table(y,['Stage','Trials','Deductions','Dials forced'],[
 ['Before splitting','130,050','0','0'],
 ['Assume dial 1 = 0','129,032','1,031','255'],
 ['Assume dial 1 = 1','129,032','809','255']],[192,109,107,108],22)
y=body(y+10,'The first assumption turns some original triples into permanent binary rules for that case. A pair trial can now combine evidence from three dials. Each case produced a unique verified key. Comparing their bits recovered all 32,385 equal or opposite pairs with no globally forced dial.')
y=note(y+11,'<b>Why two keys are enough here.</b> The verifier checked both keys and proved every bit forced in each branch. Merely seeing two examples would leave open the possibility of a third key that breaks a proposed relationship.',10.7)
end(4,y)

# 5
head(5,'Random formulas')
title('Does it work on unplanted locks?')
y=body(100,'We reused the 1,500 formulas from Note 04 and matched each hash and solution count. At each of 15 sizes, 100 formulas contain 4n distinct signed triples sampled without replacement. These cases carry no planted groups. A separate exact search supplied the answers for auditing only.')
def totals(lo,hi):
 a=Counter()
 for n,r in data.items():
  if lo<=int(n)<=hi:a.update(r)
 return a
ranges=[('4–9',4,9),('10–16',10,16),('20–32',20,32),('48',48,48),('64',64,64),('Total',4,64)]
def display(v):return f'{v:,}'
a=totals(4,64)
y=sub(y+11,'Locks decided by each version')
rows=[]
for label,lo,hi in ranges:
 a=totals(lo,hi)
 rows.append([label]+[display(v) for v in [a['sat']+a['unsat']]+[a[m+'_SAT']+a[m+'_UNSAT'] for m in ('one','closure','split')]+[a['split_UNKNOWN']]])
y=table(y+4,['Dials','Locks','One sweep','Repeat','One split','Unresolved'],rows,[77,73,97,83,91,95],20.4)
y=caption(y+7,'Repeat runs to a fixed point. One split adds one two-way case analysis only after a stall. The last column belongs to that version. Each decided lock has either a checked key or a refutation confirmed by the independent counter.')
y=body(y+9,'The strongest version found 999 keys and proved 251 locks impossible. It left 250 unresolved. Among the 900 locks with 10 to 64 dials, it decided 651. Note 04’s reductions alone fully solved none of those 900. The new procedure does more work and can also prove impossibility. These counts do not establish a speed advantage.')
y=sub(y+10,'How many real relationships did it find?')
rows=[]
for label,lo,hi in ranges:
 a=totals(lo,hi)
 rows.append([label]+[display(a[k]) for k in ('true_pairs','one_pairs','closure_pairs','split_pairs')]+[f"{100*a['split_pairs']/a['true_pairs']:.1f}%"])
y=table(y+4,['Dials','True pairs','One sweep','Repeat','One split','Recovered'],rows,[77,86,96,79,87,91],20.4)
y=caption(y+7,'A pair counts when both dials vary across valid keys but their XOR stays constant. Fixed bits and impossible locks are excluded. A large group contributes many pairs. The percentage compares One split with True pairs.')
y=body(y+9,'Of 683 locks containing such a pair, the one-split version found at least one pair on 531 and every pair on 523. We observed no false relationships on satisfiable cases. On the 64-dial sample, 74 locks had a real relationship and the procedure found none of them.')
y=caption(y+11,'Sizes tested were 4 through 10, then 12, 14, 16, 20, 24, 32, 48 and 64. Fixed seeds and all measurements appear in the experiment bundle. This is a single clause density and a reused benchmark.')
end(5,y)

# 6
head(6,'The general question')
title('What would a perfect detector imply?',25.8)
y=body(100,'Do two named dials agree in <i>every</i> valid key? A polynomial-time test that always answers correctly would settle P versus NP, even for locks guaranteed to open.')
y=sub(y+11,'Hide an arbitrary 3-SAT puzzle behind two dials')
y=body(y+1,'Take any 3-SAT formula F. Introduce two fresh dials s and t. The new lock G opens if s and t agree or if F opens. For each clause C of F include both rules below.')
y=eq(y+9,'(¬s ∨ t ∨ C)       and       (s ∨ ¬t ∨ C)')
y=table(y,['Dials s and t','What happens to the original puzzle?','Can G open?'],[
 ['00 or 11','The extra literals already pass every rule.','Always'],
 ['01 or 10','One copy of every clause C must pass.','Exactly when F can']],[112,276,128],23)
y=body(y+11,'G always opens and both dials vary. They must agree exactly when F is unsatisfiable. Negating the detector’s answer would decide 3-SAT. A key where they differ certifies a “no” answer to equality, so the general equality test is coNP-complete [5, 6].')
y=body(y+9,'<b>Return to 3-SAT.</b> Replace each five-literal rule with these three clauses. Use fresh helper dials u and v per rule. Letters a through e denote its literals.')
y=eq(y+9,'(a ∨ b ∨ u)       (¬u ∨ c ∨ v)       (¬v ∨ d ∨ e)')
y=body(y,'If all five fail, the first two clauses force both helpers on and the last fails. Otherwise set u on exactly when a and b fail, and v on exactly when a, b and c fail. All three clauses pass.')
y=sub(y+11,'Cost and remaining question')
y=body(y+1,'A sweep runs at most {2n²} short tests, each polynomial. Until the variable count drops, each productive sweep adds a new short rule from {O(n²)} possibilities. Fixed split depth keeps the cost polynomial. Unrestricted splitting can be exponential.')
y=body(y+8,'A solver needs only one key. Can we certify a safe choice cheaply even when we miss a true relationship? Our experiments leave that question open.')
y=eyebrow(y+13,'Sources   /   select a line to open')
for i,(label,url) in enumerate([
 ('Boolean Lock Lab. Note 04 and the original benchmark. Repository snapshot 01aadf0.', 'https://github.com/helenristov/pnp-lab/tree/01aadf0b003115e47b92a70391f2a62351fb3e76/experiments/safe-groups'),
 ('Aspvall, Plass and Tarjan (1979). A linear-time algorithm for testing the truth of certain quantified Boolean formulas.', 'https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/2SAT.pdf'),
 ('Biere, Järvisalo and Kiesl (2021). Preprocessing in SAT Solving. Probing and equivalent-literal substitution.', 'https://fmv.jku.at/papers/BiereJarvisaloKiesl-SAT-Handbook-2021-Preprocessing-Chapter-Manuscript.pdf'),
 ('Heule and van Maaren. Effective Incorporation of Double Look-Ahead Procedures.', 'https://www.cs.cmu.edu/~mheule/publications/doublelook.pdf'),
 ('Trevisan. Complexity theory lecture notes, §2.4. Reductions to 3-SAT.', 'https://theory.stanford.edu/~trevisan/notes/complexitynotes01.pdf#page=14'),
 ('Cook. The P versus NP Problem. Clay Mathematics Institute.', 'https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf')]):
 y=cite(y,i+1,label,url)
end(6,y)
c.save()
