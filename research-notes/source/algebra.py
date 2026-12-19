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
c=canvas.Canvas(prepare('Algebraic-Lock.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Can algebra find the dial reversals? | Boolean Lock Lab')
c.setAuthor('Boolean Lock Lab | Analysis prepared with ChatGPT')
c.setSubject('Global elimination over the two-element field, tested on 1,000 random 3-SAT instances and a matched 31-dial pair.')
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
 txt(L+130,36,'/   RESEARCH NOTE  02','M',8.6,muted)
 txt(R,36,topic.upper(),'M',8.7,muted,'right')
 rule(47)
 rule(751)
 txt(L,768,'13 DEC 2026     /     EXPLORATORY ANALYSIS','M',8.1,muted)
 txt(R,768,f'{n:02d}  /  05','M',8.8,teal,'right')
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
head(1,'The idea')
title('Can algebra find the dial reversals?',25.1)
txt(L,108,'Turning a 3-SAT lock into one system of Boolean equations','S',14,teal)
y=p(127,'<b>Abstract.</b> A 12-dial lock opens at 010110101101. Can its written rules tell us which dials to reverse so the display reads all ones? We put all the rules into one matrix. The method recovers the key even for a version that defeated our first three-dial analysis. It also settles 1,000 small random instances at degree four with a completion step. Two 31-dial locks expose its limit. We show why flipping labels alone cannot remove that limit.',11.1,15.75)
y=sub(y+12,'Solve for the flips themselves')
y=p(y,'Write {xᵢ} for the original bit on dial <i>i</i> and {mᵢ} for whether we reverse that dial. On a display of all ones, the original bit must be {xᵢ = 1 + mᵢ}. We work modulo two, where addition means XOR. A flip of 1 changes 1 to 0, while a flip of 0 leaves it alone.')
y+=12
box(y,123,navy)
txt(L+16,y+19,'THE SAME KEY, READ TWO WAYS','SB',9.45,turquoise)
txt(R-15,y+19,'DIALS  1–12','M',8.8,mint,'right')
for j,(name,seq) in enumerate([('Original key','010110101101'),('Reverse these dials','101001010010'),('Displayed setting','111111111111')]):
 yy=y+29+28*j
 txt(L+16,yy+15,name,'S',11.5,paper)
 for i,b in enumerate(seq):
  x=L+165+27.7*i+3*(i//3)
  bg=turquoise if j==2 else ('#DAC7F1' if j==1 and b=='1' else '#24454E')
  rect(x,yy,23,21,bg,3)
  txt(x+11.5,yy+14.8,b,'M',12,navy if bg!='#24454E' else paper,'center')
y=caption(y+129,'The solver receives only the clauses. The two upper rows show its recovered answer. Dial 1 needs a reversal because the original lock requires 0 there.')
y=sub(y+12,'A rule becomes an equation')
y=p(y,'Consider the rule {x₁ ∨ ¬x₂ ∨ x₄}. It fails only when dial 1 is 0, dial 2 is 1 and dial 4 is 0. In flip coordinates the three failure indicators are {m₁}, {1 + m₂} and {m₄}. Their product is 1 only if all three alternatives fail. A working mask must therefore satisfy')
y=eq(y+9,'m₁ (1 + m₂) m₄ = 0,     or equivalently     m₁m₄ + m₁m₂m₄ = 0.')
y=p(y,'For each positive literal use the factor {mᵢ}. For each negative literal use {1 + mᵢ}. Multiply the three factors in each clause and set each product to zero. The resulting equations hold simultaneously exactly when the original lock opens.')
y=note(y+13,'<b>What makes this global?</b> Every occurrence of the same product shares one column. Equations from distant clauses can cancel terms through a chain of intermediate equations, even if no single group of dials reveals the answer.')
end(1,y)

head(2,'The algorithm')
title('How cancellation reveals a clue',25.8)
y=p(102,'Take rules 2 and 4 of the six-dial example from the first note [1]. Their failure products are {A = (1 + m₃)m₄(1 + m₅)} and {B = (1 + m₃)m₅m₆}. Both equal zero. Multiply A by {m₆}, multiply B by {m₄}, then add. The two copies of the four-bit product cancel.')
y=eq(y+11,'m₆A + m₄B = (1 + m₃)m₄m₆ [(1 + m₅) + m₅] = (1 + m₃)m₄m₆ = 0.')
y=p(y,'Dial 5 has disappeared. If dial 3 is 1 and dial 4 is 0 in the original lock, dial 6 must be 1. This new rule holds regardless of dial 5. Temporarily allowing a four-bit term made a three-bit deduction possible.')
y=sub(y+12,'A limit on product size')
y=p(y,'The procedure uses bounded-degree polynomial calculus [2]. The degree limit <i>d</i> caps the number of distinct flips in any one product. One equation can still involve all <i>n</i> dials. A bit squared equals itself, so repeated factors count only once.')
y=step(y+11,1,'Build the matrix.','Make one column for each product of at most <i>d</i> different flips, including the constant 1. Put each expanded failure equation in a row. A 1 marks a term that occurs an odd number of times.')
y=step(y,2,'Eliminate and multiply.','Use XOR to cancel leading terms, taking highest degree first. Multiply each new independent row of degree below <i>d</i> by each flip, reduce squares and insert the results. Stop when the span no longer grows or the equation {1 = 0} appears. That contradiction proves the lock is impossible.')
y=step(y,3,'Read a candidate.','Use the equations containing only individual flips and constants. Set free flips to 0, solve for the rest and check the resulting key against every original clause. A passing key proves satisfiability.')
y=step(y,4,'Try to complete a failed candidate.','Treat the product columns as unknown values, with the constant fixed to 1. Take dials in index order. Try flip 0, then 1, keeping the first choice consistent with the linear system and all earlier choices. For a chosen bit <i>b</i>, require {z(S ∪ &#123;i&#125;) = b z(S)} for every product S of degree below <i>d</i>. Verify the final key. If stuck, return <b>unknown</b>.')
y=sub(y+5,'What the result certifies')
y=p(y,'A row holds for every valid key because addition and multiplication preserve equations equal to zero. A failed completion is inconclusive because the linear system may admit product values that no actual bits realize. Only the unconditioned contradiction proves impossibility here. A provisional choice is never used to reject the whole lock.',10.9,15.4)
y=caption(y+10,'Here z(S) represents the product of flips indexed by S. Adding index i to S includes that flip once, even if it was already present.')
end(2,y)
head(3,'Measured results')
title('Where the algebra helped')
y=p(102,'Two 12-dial locks have the same unique key. One uses the lab’s original pattern of clauses. The other joins two six-dial puzzles, changing how the rules overlap.')
y=table(y+12,['Test case','Degree 3','Degree 4','Verified key or result'],[
 ('Lab, 16 rules','Solved','Solved','010110101101'),
 ('Same key, 22 rules','Unknown','Solved','010110101101'),
 ('Six dials, 11 rules','Unknown','Solved','101101'),
 ('Six dials, 12 rules','Unknown','Impossible','No key exists')],[163,92,91,170],20)
y=p(y+10,'On the 22-rule lock, degree three gives no linear constraints on the flips. Degree four gives 793 independent equations across 794 columns. Fixing the constant to 1 leaves one vector. Its twelve flip bits yield the verified key directly.',10.8,15.3)
y=sub(y+12,'The same 600 formulas, rerun')
y=table(y+2,['Procedure','Key found','No key','Unknown','Settled'],[
 ('Local groups of 3 [1]','156','71','373','227'),
 ('Local groups of 4 [1]','330','130','140','460'),
 ('Algebra, degree 3, direct','382','137','81','519'),
 ('Degree 3 with completion','463','137','0','600'),
 ('Degree 4 with completion','463','137','0','600')],[186,89,78,84,79],20)
y=caption(y+7,'Exhaustive enumeration confirmed 463 satisfiable and 137 impossible formulas. Of the 382 direct keys at degree three, 150 had every flip forced by linear equations. For the others the default choice of free bits happened to work. The 81 completed keys required a further step.')
y=sub(y+11,'Another 400 formulas at larger sizes')
y=table(y+2,['Dials','Cases','Degree 3 settled','Degree 4 settled','Degree 4 columns'],[
 ('10','100','96','100','386'),('12','100','78','100','794'),('14','100','58','100','1,471'),('16','100','42','100','2,517')],[67,63,128,128,130],19)
y=p(y+8,'Both methods include completion. At degree four, 157 keys came directly, 190 needed completion and 53 formulas gave contradictions. A separate exact search confirmed all results. These counts measure how often each method reached a decision.',10.65,14.9)
y=caption(y+8,'Sampling. For each dial count, draw 100 independent samples of 4n different signed clauses uniformly without replacement within each formula. The first set uses n = 4 through 9 and seed 20261213. The second uses the sizes above and seed 20261214. See reproduce.py and the result files.')
end(3,y)

head(4,'A stress test')
title('One sign changes the answer')
y=p(102,'To test where cancellation fails, we constructed two locks with 31 dials and 155 clauses. They differ in one literal of rule 3. Both defeat the degree-four procedure, including the completion step. Only one has an opening combination.')
y+=12
box(y,103,navy)
for j,(name,eqn,status,details) in enumerate([('LOCK S','¬x₁ ∨ x₆ ∨ x₇','One key','0110000011001111000010111001101'),('LOCK U','x₁ ∨ x₆ ∨ x₇','No key','All remaining rules are identical.')]):
 x=L+16+j*255
 txt(x,y+20,name+'   /   RULE 3','M',9.3,turquoise)
 txt(x,y+45,eqn,'D',16,paper)
 txt(x,y+67,status,'SB',11.4,turquoise if not j else '#DDC9F6')
 txt(x,y+86,details,'S' if j else 'M',10.1,paper)
y=caption(y+109,'The key for S has zeros at dials 1, 6 and 7. Reversing the sign on dial 1 eliminates that key. A separate exact check is essential because changing the sign might also admit new keys.')
y=sub(y+11,'Why degree four cannot find the difference')
y=p(y,'Label the dials 1 through 31. For distinct labels, form each triple {&#123;i, j, i ⊕ j&#125;} once, using bitwise XOR on the labels. Every distinct pair belongs to exactly one triple because any two labels determine the third. There are {31 × 30 / 6 = 155} triples. Select signs with the recorded seed 7. We chose this pair as a stress test after checking the solution counts.',10.9,15.4)
y=p(y+7,'Each original equation has a different cubic term. Multiplying by one of the three variables in that term gives the same equation or zero. Multiplying by an outside variable creates a four-variable term. Two different triples cannot fit in one four-element set, since that would make them share a pair. Thus each new highest-degree term belongs to exactly one such row.',10.9,15.4)
y=p(y+7,'Without a duplicate leading term there is no way to cancel down to a new lower-degree equation. The degree-four rank is exactly {155 × (1 + 28) = 4,495}. Neither a linear equation nor a contradiction is in the span, regardless of signs. Completion also failed on these two inputs.',10.9,15.4)
y=sub(y+11,'What worked after the solver stalled')
y=p(y,'Split on the first original dial. For each value, simplify the clauses and rerun degree three. Split on the next dial only if the current equations leave any bit free and do not contradict each other. On S, eight branches close by contradiction and one yields a unique key. On U, all eight close by contradiction. The deepest branches fix five and four dials, respectively.',10.9,15.4)
y=note(y+11,'<b>One concrete shortcut.</b> For S, the prefix 01100 leaves 26 unset dials, or 67,108,864 possible endings. Elimination forces all 26. Nine terminal branches still require substantial matrix work, so counting them as nine guesses would overstate the gain.',10.85)
end(4,y)

head(5,'What follows')
title('What relabeling cannot change',25.8)
y=p(102,'<b>Proposition.</b> For a fixed degree cap, reversing any subset of dial labels preserves the dimension of the fully closed equation space and whether it contains a contradiction. It may change which candidate a heuristic tries first.')
y=p(y+8,'<i>Proof.</i> A reversal substitutes {mᵢ + 1} for {mᵢ}. This is an invertible linear map on polynomials of degree at most <i>d</i>, and applying it twice restores the original. It preserves sums and maps a permitted multiplication {mᵢp} to either {mᵢp′} or {mᵢp′ + p′}, where {p′} is the transformed row of degree below <i>d</i>. Both are permitted. Thus it carries the entire closure to the new closure in both directions. The constant 1 is unchanged. This proves the claim.',10.9,15.4)
y=sub(y+11,'The price of a complete method')
y=p(y,'The matrix has {M(n,d) = Σ C(n,j)} columns, summing from {j = 0} through <i>d</i>. There are at most M independent rows. A highest-degree-first basis spans all lower-degree consequences using its lower-degree rows alone, since distinct higher pivots cannot cancel. Processing each new lower row once therefore suffices. For fixed <i>d</i>, this and the linear completion checks take polynomial time.',10.8,15.1)
y=p(y+7,'At {d = n}, the method is exact. For each invalid setting, multiply a violated clause’s failure product by factors fixing every remaining bit to that setting. The result is 1 there and 0 everywhere else. If no key exists, adding these indicators yields 1, a contradiction. If a key exists, the consistency check can only retain prefixes containing a key. Indeed, the indicator of any impossible prefix is a sum of invalid-setting indicators, yet fixing that prefix requires its value to be 1. This exact construction has {2ⁿ} columns.',10.8,15.1)
y=sub(y+11,'Why a fixed limit cannot settle P versus NP')
y=p(y,'Known polynomial-calculus lower bounds give families of unsatisfiable 3-CNFs requiring degree proportional to <i>n</i>, including over the two-element field [3, 4]. Our only unconditional rejection rule derives 1. For example, the degree-four matrix already needs 4,087,976 columns at 100 dials. The fact that a problem is written as polynomial equations does not make its solution time polynomial.',10.8,15.1)
y=p(y+7,'Even allowing <i>b</i> levels of splitting only raises the refutation degree bound to {d + b}. Multiply each leaf’s derivation by the indicator of its prefix. The indicator enforces the substituted values, so each restricted starting equation follows from its original clause. The resulting leaf indicators sum to 1. This argument limits the stated proof method, leaving other algorithms open.',10.8,15.1)
y+=13
rule(y)
txt(L,y+16,'REFERENCES   /   CLICK TO OPEN','SB',9.4,teal)
y+=22
y=cite(y,1,'Boolean Lock Lab. <i>Can every lock open on all ones?</i> Research note 01, 13 December 2026. Examples and baseline.','https://boolean-lock-lab.helen-ristov.chatgpt.site/paper.html')
y=cite(y,2,'M. Clegg, J. Edmonds and R. Impagliazzo. <i>Using the Groebner Basis Algorithm to Find Proofs of Unsatisfiability.</i> STOC, 1996. DOI 10.1145/237814.237860.','https://doi.org/10.1145/237814.237860')
y=cite(y,3,'M. Alekhnovich and A. Razborov. <i>Lower Bounds for Polynomial Calculus: Nonbinomial Case.</i> Proc. Steklov Inst. Math. 242 (2003), 18–35. See §4.3 for characteristic two.','https://www.mathnet.ru/eng/tm403')
y=cite(y,4,'A. Razborov. <i>Propositional proof complexity.</i> European Congress of Mathematics, EMS Press, 2023. Theorem 6.9. DOI 10.4171/8ECM/03.','https://doi.org/10.4171/8ECM/03')
end(5,y)
c.save()
