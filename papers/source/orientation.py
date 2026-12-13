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
c=canvas.Canvas(prepare('All-Ones-Orientation.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Can every lock open on all ones? | A 3-SAT research note')
c.setAuthor('Boolean Lock Lab | Analysis prepared with ChatGPT')
c.setSubject('A polynomial-time partial algorithm, a six-variable counterexample and a local limitation for 3-SAT.')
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
 txt(L+130,36,'/   RESEARCH NOTE','M',8.6,muted)
 txt(R,36,topic.upper(),'M',8.7,muted,'right')
 rule(47)
 rule(751)
 txt(L,768,'13 DEC 2026     /     EXPLORATORY ANALYSIS','M',8.1,muted)
 txt(R,768,f'{n:02d}  /  04','M',8.8,teal,'right')
def end(n,y):
 print('page',n,'ends at',round(y,1));c.showPage()
def title(s,sz=26.8):
 assert fm.stringWidth(s,'LB',sz)<U,(s,fm.stringWidth(s,'LB',sz))
 txt(L,84,s,'LB',sz,navy)
def caption(y,s):
 return p(y,s,9.7,12.5,'S',color=muted)
def step(y,i,name,s):
 txt(L,y+11,str(i).zfill(2),'M',11,teal)
 return p(y,'<b>'+name+'</b> '+s,10.95,15.1,'S',x=L+28,w=U-28)+7
def box(y,h,fill=fog):
 rect(L,y,U,h,fill,6)
def center(y,s,sz=12.5,color=teal):
 txt(W/2,y,s,'D',sz,color,'center')
def cite(y,num,s,url):
 txt(L,y+9,'['+str(num)+']','M',8.5,teal)
 bottom=p(y,s,9.05,11.3,'S',x=L+20,w=U-22,color=muted)
 c.linkURL(url,(L,H-bottom-1,R,H-y+2),relative=0,thickness=0)
 return bottom+2.5
head(1,'The question')
title('Can every lock open on all ones?',27.4)
txt(L,106,'Finding which Boolean dials to reverse in a 3-SAT formula','S',14,teal)
y=p(123,'<b>Abstract.</b> We test whether a lock’s written rules can tell us which dials to reverse. The method recovers all 4,096 relabelings of a structured 12-dial lock. A second lock has exactly the same opening combination, yet the same three-dial analysis learns nothing. We prove why even larger fixed groups can fail. The result limits this method and leaves P versus NP open.',11.15,15.8)
y=sub(y+13,'What a reversal buys us')
y=p(y,'Each dial is a bit. A 3-SAT clause lists three alternatives on distinct dials, such as {x₁ ∨ ¬x₂ ∨ x₃}. It passes if any one is true. The whole lock opens only if every clause passes. A reversal swaps 0 and 1 on a dial everywhere it appears, including in the written rules.')
y=p(y+7,'Let <i>m</i> be the flip mask, with 1 meaning “reverse.” The new display is {y = x ⊕ m}, where XOR ({⊕}) flips a bit exactly when its mask is 1. Call the original rules <i>F</i>. Substituting gives {Fₘ(y) = F(y ⊕ m)}.')
y+=14
box(y,131,navy)
txt(L+16,y+20,'ONE LOCK, TWO WAYS TO LABEL ITS DIALS','SB',9.5,turquoise)
txt(R-17,y+20,'DIALS  1–12','M',8.4,'#B9D5D2','right')
for j,(label,seq) in enumerate([('Opening combination','010110101101'),('Flip mask','101001010010'),('New display','111111111111')]):
 yy=y+31+30*j
 txt(L+16,yy+16,label,'SB' if j==2 else 'S',11.4,'#FFFFFF')
 for i,a in enumerate(seq):
  xx=L+166+27.7*i+(i//3)*3
  clr=turquoise if j==2 else ('#D9C1EA' if (j==1 and a=='1') else '#25454E')
  rect(xx,yy,23,22,clr,3)
  txt(xx+11.5,yy+15.4,a,'M',12.2,navy if clr!='#25454E' else '#FFFFFF','center')
y=caption(y+137,'Read down a column. Dial 1 changes from 0 to 1. Dial 2 already reads 1, so its mask is 0. The display changes, but the set of physical settings that open the lock stays the same.')
y=sub(y+12,'Proposition 1. A working mask contains the solution')
y=p(y,'Let <b>1</b> denote the all-ones vector. The reversed lock opens at <b>1</b> exactly when {F(1 ⊕ m) = 1}. So every working mask gives a solution {x = 1 ⊕ m}, and every solution gives a working mask {m = 1 ⊕ x}. In plain terms, reverse exactly the zero bits of the solution. Both conversions take one pass over the dials. If no combination works, no relabeling can make the lock open.')
y=p(y+8,'A deterministic polynomial-time algorithm guaranteed to return a working mask whenever one exists would decide 3-SAT by checking its answer. Conversely, a polynomial-time SAT decider could build a solution by fixing one dial at a time to a value that preserves satisfiability. By NP-completeness of 3-SAT [1], such a method exists exactly when P = NP.')
y+=14
box(y,53,mint)
p(y+8,'<b>The test that matters</b> &nbsp; Give the solver only the clauses. Can it recover the reversals without being handed the opening combination or trying every possible mask?',11.5,15.7,'S',x=L+13,w=U-26,color=navy)
end(1,y+53)

head(2,'The method')
title('What the rules reveal')
y=p(102,'Seven rules in the lab lock use the same first three dials. Each rejects a different row. For the relabeled lock on page 1, only 010 survives.')
y+=12
for j in range(8):
 x=L+65.2*j
 rect(x,y,59.5,28,mint if j==2 else fog,4)
 txt(x+29.75,y+18.5,format(j,'03b'),'M',13.3,teal if j==2 else muted,'center')
 if j!=2: rule(y+13.7,x+12,35.5,'#966575',1.1)
y=p(y+37,'Each crossed-out row removes 512 of the 4,096 combinations. In the next rule, {x₁ ∨ ¬x₂ ∨ x₄}, the first two alternatives are now false, so dial 4 must be 1. The remaining rules work the same way. Before relabeling, each link is {¬x₁ ∨ ¬x₂ ∨ xᵢ} for {i = 4, …, n}. Reading the seven exclusions and then the links takes linear time for this family.',10.95,15.35)
y=sub(y+12,'A general attempt using groups of k dials')
y=p(y,'Choose {3 ≤ k ≤ n}. A <b>parity</b> is the XOR of a nonempty subset of dials. For example, {x₁ ⊕ x₂} is 1 when the two dials differ. We look for fixed parities and forbidden pairs using affine approximation [2] and implication graphs [3].',10.85,15.25)
y=step(y+10,1,'List local possibilities.','Start with no equations. For every group of <i>k</i> dials containing a complete clause, keep the rows that satisfy all clauses inside the group and can extend to a solution of the current XOR equations. An empty table proves impossibility.')
y=step(y,2,'Record what survives.','If a parity has one value in all surviving rows, record that equation. For each pair of distinct parities, turn every missing value pair into implications. If {P = 1} and {Q = 0} never occur together, then {P = 1 ⇒ Q = 1} and {Q = 0 ⇒ P = 0}.')
y=step(y,3,'Combine groups.','Use the same graph vertex for the same parity value everywhere. Add each fixed value as an implication from its opposite. Mutually reachable statements are equivalent. If a statement is equivalent to its opposite, reject. For equivalent statements {P = a} and {Q = b}, record {P ⊕ Q = a ⊕ b}.')
y=step(y,4,'Solve and repeat.','Use Gaussian elimination modulo 2 to combine all equations. Reject an inconsistency. Repeat while the number of independent equations increases. Set free bits to 1, solve for the others and check every original clause. Return the mask if it works. If it fails, report <b>unsatisfiable</b> only if no free bits remain. Otherwise report <b>unknown</b>.')
y=sub(y+4,'Why the deductions are safe')
y=p(y,'Any true solution survives every table and obeys every implication. It therefore satisfies every learned equation. At most <i>n</i> rounds can raise the rank. For fixed <i>k</i> there are at most {nᵏ} groups, each with at most {2ᵏ} rows and fewer than {4ᵏ} parity pairs. Row extension, graph analysis and elimination take polynomial time. This proves soundness and a polynomial runtime for the partial procedure.',10.75,15.1)
y+=10
box(y,47,mint)
p(y+7,'<b>When it is complete</b> &nbsp; If every group’s allowed rows are exactly the solutions of XOR equations, step 2 recovers those equations. Elimination then gives a valid setting or proves none exists.',10.7,14.3,'S',x=L+12,w=U-24,color=navy)
end(2,y+47)

head(3,'Experiments')
title('Same key, different clues')
y=p(101,'The solver received only signed clauses. At three dials per group it recovered all 4,096 possible hidden keys of the lab family, learning three independent equations in the first round and nine more in the next. Each run solved one relabeled formula. The 4,096 runs were a validation test, not a search inside the solver.',10.9,15.35)
y=sub(y+10,'A six-dial counterexample you can check')
y=p(y,'Each triple is a clause. Positive entries ask for 1, negative entries for 0. One match is enough. Lock A uses the first 11 clauses. Adding the highlighted clause gives lock B.',10.7,15.1)
y+=9
six=[(-2,-4,-6),(-3,4,-5),(1,-2,6),(-3,5,6),(2,3,-4),(2,3,6),(4,5,-6),(-1,3,6),(3,4,-6),(1,2,-4),(-1,-3,-5),(2,-3,5)]
for i,t in enumerate(six):
 xx=L+(i%4)*130
 yy=y+int(i/4)*23.3
 rect(xx,yy,125.5,20.7,lavender if i==11 else fog,2)
 txt(xx+6,yy+14,'%02d'%(i+1),'SB',8.6,purple if i==11 else muted)
 txt(xx+28,yy+14,'('+', '.join('%2d'%v for v in t)+')','M',10.2,purple if i==11 else ink)
y=p(y+77,'Checking the 64 settings leaves just <b>101101</b> for A. Its bits on dials 2, 3 and 5 are 0, 1 and 0, so clause 12 rejects it. B has no solution. Yet no two clauses use the same three dials. A three-dial table loses just one of eight rows. Each pair of distinct parities realizes each value pair twice before that deletion, so all four pairs remain possible. No implication or fixed parity emerges.',10.6,14.9)
y=p(y+7,'<b>Back to twelve dials.</b> Put two copies of A side by side, numbering the second 7 to 12. Reverse the dials marked by `111011000000`. The unique key becomes `010110101101`, exactly as on page 1. The three-dial procedure still learns nothing. Four-dial groups solve it.',10.6,14.9)
y+=12
cols=[L+9,L+236,L+313,L+416]
rect(L,y,U,21,navy,2)
for xx,a in zip(cols,['Formula','Solutions','3 dials','4 dials']):
 txt(xx,y+14.5,a,'SB',9.8,paper)
entries=[('Relabeled lab lock  /  16 clauses','1','Found key','Found key'),
         ('Two copies of A  /  22 clauses','1','Unknown','Found key'),
         ('Lock B  /  12 clauses','0','Unknown','Impossible'),
         ('Linked ring  /  19 clauses','8','Found key','Found key'),
         ('Linked ring  /  20 clauses','0','Impossible','Impossible')]
for i,row in enumerate(entries):
 yy=y+21+i*19
 if i%2==0:rect(L,yy,U,19,fog)
 for j,(xx,a) in enumerate(zip(cols,row)):
  txt(xx,yy+13.1,a,'SB' if j>=2 else 'S',10.15,(purple if a=='Unknown' else teal) if j>=2 else ink)
y+=121
y=caption(y,'Ring test. Link terminals 1, 5 and 9 in a directed cycle. Each link uses three fresh bits and the chain {p ⇒ (a ⊕ b) ⇒ (b ⊕ c) ⇒ q}. Forbid the two failing rows per arrow. The cycle makes all states equal. One positive terminal clause forces 1. Adding the all-negative clause forces 0 as well. Keeping only fixed parities misses both cases at width 3.')
y=sub(y+10,'A check on 600 additional formulas')
y=p(y,'For each <i>n</i> from 4 to 9, we sampled 100 formulas, each with {4n} distinct signed clauses drawn uniformly without replacement. Exhaustive search found 463 satisfiable and 137 impossible. With three-dial groups the solver found 156 keys, proved 71 impossible and left 373 unknown. With four, the counts were 330, 130 and 140. Every definite answer agreed with enumeration. These small tests measure coverage, not runtime at scale.',10.6,14.9)
y=caption(y+8,'Run <font name="M">python orientation.py</font> with Python 3.12 to repeat the tests and exhaustive checks. Seed 20261213.')
end(3,y)

head(4,'General limitation')
title('Why a fixed group size can fail',26.2)
y=p(100,'<b>Proposition 2.</b> For all sufficiently large <i>n</i>, some unsatisfiable 3-SAT formulas on <i>n</i> dials yield no deduction at all in the procedure on page 2, even for every group size {3 ≤ k ≤ ⌊n/1000⌋}. The constant is conservative. The argument uses matching and expansion ideas [4, 5].',11,15.25)
y=sub(y+11,'1   Leave two dials available')
y=p(y,'Write {K = ⌊n/1000⌋}. Suppose every set of <i>t</i> clauses, for {1 ≤ t ≤ K}, uses at least {t + 2} distinct dials. Any group of at most <i>K</i> dials contains fewer than <i>K</i> whole clauses, since <i>K</i> of them would need at least {K + 2} dials.',10.75,15.1)
y=p(y+6,'Choose two distinct nonempty parities in the group. Their coefficient rows are linearly independent over the two-element field. Reserve two pivot dials whose columns form an invertible two-by-two matrix. Every set of <i>t</i> local clauses still has at least <i>t</i> available dials. By Hall’s theorem [4], each clause can be matched to its own unreserved dial.',10.75,15.1)
y=p(y+6,'Set each matched dial to satisfy its clause and choose the other unreserved bits freely. The two pivots can now realize any requested pair of parity values without spoiling a clause. Thus no local table is empty, no parity is fixed and no pair is excluded. There is nothing for the graph or elimination to combine. On an impossible lock the final guess fails, leaving “unknown.”',10.75,15.1)
y=sub(y+11,'2   Show that impossible locks can have this property')
y=p(y,'Take {6n} independent uniform triples of distinct dials with independent fair signs. The expected solution count {2ⁿ(7/8)⁶ⁿ = [2(7/8)⁶]ⁿ} tends to zero, so the probability of any solution does too.',10.75,15.1)
y=p(y+6,'One clause uses three dials. For {2 ≤ t ≤ K}, a violation puts <i>t</i> clauses on at most {t + 1} dials. Take a union bound over choices of clauses and dials, writing {C(a,b)} for a binomial coefficient.',10.75,15.1)
y+=9
box(y,33,fog)
center(y+21.5,'C(6n, t) C(n, t + 1) ((t + 1)/n)³ᵗ  ≤  e n (100 t/n)ᵗ  =  Bₜ',12.25,navy)
y+=41
y=p(y,'Use {C(a,b) ≤ (ea/b)ᵇ} and {6e²(1 + 1/t)² &lt; 100}. The first term {B₂} is {O(1/n)}. Successive terms have ratio at most {100e(t + 1)/n ≤ e/10} up to <i>K</i>, so their sum tends to zero. With probability tending to one, the formula is both impossible and locally uninformative. This proves the claim.',10.75,15.1)
y+=11
box(y,53,mint)
p(y+7,'<b>What remains open</b> &nbsp; Checking all completions of <i>d</i> free bits would finish the solver, but can take {2ᵈ} checks. Here <i>d</i> can equal <i>n</i>. The proof rules out this particular route to P = NP. It places no lower bound on other SAT algorithms.',10.65,13.3,'S',x=L+12,w=U-24,color=navy)
y+=62
txt(L,y+10,'REFERENCES   /   CLICK TO OPEN','SB',9.35,teal)
y+=16
y=cite(y,1,'S. Cook. <i>The P versus NP Problem.</i> Clay Mathematics Institute, pp. 4–5.','https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf')
y=cite(y,2,'K. Henshall et al. <i>An Algorithm for Affine Approximation of Binary Decision Diagrams.</i> CJTCS, 2010, article 11.','https://doi.org/10.4086/cjtcs.2010.011')
y=cite(y,3,'B. Aspvall, M. Plass and R. Tarjan. <i>A linear-time algorithm for testing the truth of certain quantified boolean formulas.</i> Information Processing Letters 8 (1979), 121–123.','https://doi.org/10.1016/0020-0190(79)90002-4')
y=cite(y,4,'P. Hall. <i>On Representatives of Subsets.</i> Journal of the London Mathematical Society 10 (1935), 26–30.','https://doi.org/10.1112/jlms/s1-10.37.26')
y=cite(y,5,'E. Ben-Sasson and A. Wigderson. <i>Short Proofs Are Narrow—Resolution Made Simple.</i> JACM 48 (2001), 149–169, §6.','https://doi.org/10.1145/375827.375835')
end(4,y)
c.save()
