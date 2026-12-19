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
c=canvas.Canvas(prepare('One-Safe-Dial.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Can we open any 3-SAT lock? | Boolean Lock Lab')
c.setAuthor('Boolean Lock Lab | Analysis prepared with ChatGPT')
c.setSubject('The safe-choice criterion, a counterexample for algebraic probing and an encoding into binary projective lines.')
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
 txt(L+130,36,'/   RESEARCH NOTE  03','M',8.6,muted)
 txt(R,36,topic.upper(),'M',8.7,muted,'right')
 rule(47)
 rule(751)
 txt(L,768,'13 DEC 2026     /     EXPLORATORY ANALYSIS','M',8.1,muted)
 txt(R,768,f'{n:02d}  /  06','M',8.8,teal,'right')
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
def body(y,s,sz=10.9,ld=15.2):
 return p(y,s,sz,ld)
def finish(n,y):
 print('end',n,round(y,1),'space',round(751-y,1))
 c.showPage()
def band(y,lines,header,sz=10.5):
 ht=31+len(lines)*15
 box(y,ht,navy)
 txt(L+14,y+16,header,'SB',9.2,turquoise)
 for idx,a in enumerate(lines):
  assert fm.stringWidth(a,'M',sz)<U-26
  txt(L+14,y+32+idx*15,a,'M',sz,paper)
 return y+ht
def ref(y,n,s,u):
 return cite(y,n,s,u)

head(1,'The question')
title('Can we open any 3-SAT lock?',27)
txt(L,108,'One safe dial setting would be enough to start.','S',14,teal)
y=body(127,'Each dial is a bit. Each written rule lists three alternatives, such as “dial 1 is on, dial 2 is off, or dial 5 is on.” At least one alternative in <i>every</i> rule must hold. We can check a proposed key in one pass. Can we also find a key, whenever one exists, in time polynomial in the input size?',11.35,16)
y=sub(y+12,'A safe choice need not be forced')
y=body(y,'Suppose the only keys are `0101` and `1010`. No dial has a fixed value across the two keys. Yet it is safe to set dial 1 to 0 because `0101` is still possible. After that choice, dial 2 must be 1. Every new choice must respect all earlier ones.')
y=note(y+12,'<b>The target.</b> Use the written rules to choose one unset dial and a value that preserves at least one complete key whenever a key exists. Repeat on the simplified rules. A deterministic polynomial-time way to guarantee that single step on every instance would prove P = NP [1, 2].')
y+=11
box(y,68,fog)
txt(L+12,y+18,'TWO POSSIBLE KEYS','SB',9.0,muted)
txt(L+12,y+41,'0101   1010','M',13.6,navy)
txt(L+172,y+18,'CHOOSE DIAL 1','SB',9.0,muted)
txt(L+172,y+41,'0','M',13.6,teal)
txt(L+326,y+18,'ONE POSSIBLE KEY','SB',9.0,muted)
txt(L+326,y+41,'0101','M',13.6,teal)
for x in [L+136,L+289]:
 txt(x,y+40,'→','D',15,teal)
txt(L+12,y+58,'Choosing 1 instead would preserve 1010. Either first move is safe.','S',9.3,muted)
y=sub(y+80,'A shortcut on the 31-dial locks')
y=body(y,'The two locks in research note 02 differ by one sign in rule 3. Dials <b>1, 2 and 5</b> have eight joint settings. Each fixes three positions and leaves {2²⁸ = 268,435,456} possible endings. Algebra can sometimes settle all of those possibilities at once.')
y+=10
box(y,121,navy)
txt(L+15,y+19,'VALUES ON DIALS  1, 2, 5','SB',9.3,turquoise)
txt(R-15,y+19,'SAME TEST ON BOTH LOCKS','M',8.3,mint,'right')
for idx in range(8):
 x=L+84+idx*52.6
 txt(x+24,y+37,format(idx,'03b'),'M',10.7,paper,'center')
 for j in range(2):
  ok=idx==2 and j==0
  rect(x,y+43+j*24,48,20,turquoise if ok else '#25454E',3)
  txt(x+24,y+56.6+j*24,'Key' if ok else 'Closed','SB' if ok else 'S',9.15,navy if ok else '#E8F5F5','center')
for j,label in enumerate(('Lock S','Lock U')):
 txt(L+15,y+57+j*24,label,'SB',10.7,paper)
txt(L+15,y+108,'KEY FOR S','SB',9.2,turquoise)
txt(L+85,y+108,'0110000011001111000010111001101','M',11.6,paper)
y=caption(y+127,'Closed means the rules imply a contradiction. The winning 010 refers to positions 1, 2 and 5. The key starts with 011 because its third dial is 1. The equations force all 28 remaining bits.')
y=body(y+10,'We also found a 28-dial lock with <b>26,411 working keys</b> that defeats the proposed shortcut. An exact fallback recovers a key, but its tables can grow exponentially. The method leaves P versus NP open. Pages 5–6 show why the particular wiring of the 31-dial examples deserves further study.')
finish(1,y)

head(2,'The experiment')
title('How to test a group of dials',26)
y=body(104,'A combination has no preferred pattern. If a lock opens at x, reversing every dial where x is 0 makes it display all ones. Conversely, the reversal mask immediately recovers x by flipping every bit of the mask. The two search tasks differ by one pass through the dials.')
y=sub(y+11,'Why one safe move is equivalent to solving 3-SAT')
y=body(y,'Consider formulas with at most three literals per clause, so simplifying a rule stays in the same class. Suppose a deterministic polynomial-time procedure picks an unset bit and a value on each nonterminal input. On solvable inputs it must preserve solvability. On other inputs it can return any choice.')
y=body(y+6,'<i>Proof.</i> If a solution exists, induction preserves one after every choice. Drop satisfied clauses, remove false literals and stop after at most n choices. Fill unused bits arbitrarily. Check the final key against the original rules, rejecting any failure. No impossible input can pass this check. Conversely, a polynomial-time 3-SAT decider could test one bit at 0 and keep it if feasible, choosing 1 otherwise. This is SAT self-reducibility [2].')
y=sub(y+12,'The polynomial-time attempt')
y=step(y+3,1,'Try a small group.','Take groups of zero to three unset dials in order of size, then lexicographically. For each group, try its possible settings and simplify the original clauses under those settings and all committed choices.')
y=step(y,2,'Derive consequences.','Over the two-element field, use failure factors {1 + xᵢ} for a positive literal and {xᵢ} for a negative one. Set their product to 0 in each clause. Eliminate by XOR, highest degree first. Multiply independent rows of degree below three by each bit, using {xᵢ² = xᵢ}, until the span stops growing. A row {1 = 0} closes that case.')
y=step(y,3,'Try a key.','Solve the linear rows with free bits initially all 0, then all 1. Also try both preferences in a greedy pass (page 3). Verify each key against the original rules. A failed guess leaves that case open.')
y=step(y,4,'Commit only what is proved.','If all cases for one group close, reject. If all surviving cases agree on a dial in the group, fix it and restart. Otherwise continue. Return unknown if no group makes progress.')
y=body(y+4,'The matrix has {1 + n + C(n,2) + C(n,3)} columns. Each independent row needs processing once because distinct higher pivots cannot cancel to give a lower-degree row. At most eight cases per group, a cubic number of groups, and at most n commitments keep the work polynomial. This approach is related to SAT backdoors [3].',10.6,14.7)
y=note(y+11,'<b>Finding the three positions also costs work.</b> Under the stricter test on page 1, every case must close or force all remaining bits. On each 31-dial lock, no set of size zero, one or two worked. All 465 pairs failed this test. The third triple in order, (1, 2, 5), worked on both.',10.8)
finish(2,y)

head(3,'A counterexample')
title('26,411 keys and no forced dial',25.7)
y=body(102,'Construct a lock with r main dials, called gates, and six private dials per gate. For {r ≥ 3}, connect each triple of gates in increasing index order with the rule {gᵢ ∨ gⱼ ∨ ¬gₖ}. Each gate also affects its own six-dial block.')
y=sub(y+11,'The six-dial block')
y=body(y,'Number the private dials 1 through 6 within a block. Each parenthesis below is an OR clause. A minus sign means the corresponding dial should read 0. All clauses must hold.')
y=band(y+9,[
' ( 2  3 -6)   (-2 -4  6)   (-1 -4  6)   (-3 -4 -6)',
' (-1  3  5)   ( 1 -3  6)   (-1  5 -6)   ( 2 -4 -5)',
' (-3  5  6)   ( 4 -5 -6)   (-3 -4 -5)   ( 2  3  4)',
' (-1  2  5)   (-2 -5  6)   ( 2  3  5)   (-1  2 -6)'],'16 PRIVATE RULES  /  REPEAT FOR EACH GATE',11.2)
y=body(y+9,'For gate g, add {g ∨ ¬x₁ ∨ x₂} and {¬g ∨ ¬x₁ ∨ ¬x₄}. Setting g keeps one extra rule. The table lists all local keys, verified by testing the 64 private settings for each gate value.')
y=table(y+9,['Gate','All seven private keys','Rank','Linear rank'],[
 ('0','010000   010001   001001   011001   010101   010111   110111','19','0'),
 ('1','010000   101010   010001   001001   011001   010101   010111','20','0')],[49,329,54,84],21)
y=body(y+9,'For {r = 4}, exactly 11 of the 16 gate settings satisfy the four gate rules. Each block has seven options. Thus {11 × 7⁴ = 26,411} keys work. All gates at 0 with `010101` in every block and all gates at 1 with `101010` are complementary keys. Every dial takes both values across these two keys.',10.8,15.0)
y=sub(y+11,'How greedy completion gets trapped')
y=body(y,'The relaxation gives each product of at most three bits a column value {z(S)} with constant value 1. To set bit i to b, impose {z(S ∪ &#123;i&#125;) = b z(S)} for all sets S of size at most two. Take dials in index order and keep the preferred bit whenever the linear equations stay consistent. Use the other bit only if necessary.',10.8,15.0)
y=body(y+7,'For either gate value, the relaxed system admits the private prefix `000` in one pass and `111` in the other. Both attempts fail on the fourth dial. The key table shows why. No genuine key begins with either prefix. The linear system permits product values that actual bits cannot realize.',10.8,15.0)
y=body(y+6,'The full sweep tried 3,683 groups, including the empty group, and 27,777 settings. It found no key and no forced move. An independent exact counter confirmed the solution count above.',10.8,15.0)
y=note(y+10,'<b>A way through this example.</b> The private setting `010000` works with either gate value. Choose it in every block, then set all gates to 0. This finds a key without needing any dial to be forced.',10.8)
finish(3,y)
head(4,'The general method')
title('Where the shortcut runs out',26)
y=body(102,'<b>Proposition.</b> Fix a probe budget b. Use the procedure on page 2 with groups of up to b dials. Whenever r &gt; b, it returns unknown on the family on page 3.')
y=body(y+8,'<i>Proof.</i> Every group of b dials or fewer leaves a private block untouched. Consider a tested case that could yield a genuine key. Fix everything outside that block to the values in the supposed key. This maps each algebraic derivation to a valid derivation on the isolated block. Substitution can only lower the degree. Every outside clause becomes true, and the block reduces to one of the two systems on page 3.')
y=body(y+8,'Neither local system has a nonzero row of degree at most one. Thus no global linear row in this case can involve a private bit of that block. Direct readout there defaults to six identical bits, which never opens the block.')
y=body(y+8,'For greedy completion, suppose a pass returned a valid key. Keep its outside bits fixed. A local relaxed solution with the preferred three-bit prefix extends to the full system by replacing outside factors by their fixed values. This follows from the same substitution argument and respects earlier choices. So the preferred bit was feasible at each of the first three private dials. The pass must choose all three, contradicting the local key list. Finally the complementary global keys rule out both rejection and any forced first move.')
y=sub(y+12,'An exact fallback for arbitrary rules')
y=body(y,'Eliminate one dial at a time [4]. Gather every current rule mentioning that dial. For each setting of the other dials in those rules, record whether 0 or 1 works and store one successful choice. Replace the gathered rules by the table of feasible rows. A surviving row has an extension by construction. Reversing the elimination order recovers a key. An empty set of feasible rows proves impossibility.')
y=body(y+7,'If the largest table depends on w other dials, it has 2<super>w</super> rows. This is polynomial for a computed order with {w = O(log n)}. In our family every pair of gates appears together. The first gate eliminated still has at least {r − 1} gate neighbors in the filled graph. The full-table implementation therefore visits at least {2<super>(r−1)</super>} rows on these solvable locks, where {n = 7r}. This bound applies to explicit tables.',10.8,15.1)
y=table(y+10,['Dials','Gate count','Peak width','Largest table','Total rows'],[
 ('28','4','5','32','351'),('56','8','7','128','815'),('77','11','10','1,024','2,817')],[83,91,100,121,121],20)
y=caption(y+7,'Measured with minimum current degree, breaking ties by the lowest index. Counts include projected table rows. The command-line solver can cap the table width by branching instead. That option remains exact, but may explore exponentially many branches.')
y=note(y+10,'<b>Cross-check.</b> On the 1,000 formulas sampled in note 02 (4–16 dials), the probe found 810 keys and proved 190 locks impossible. The tables and an independent count agreed on every verdict. These tests measured correctness alone.',10.4)
finish(4,y)

head(5,'A reduction')
title('One wiring pattern can encode 3-SAT',24.2)
y=body(102,'The 31-dial locks used the lines of a binary projective space. Label the dials by the nonzero binary strings of a fixed length. For every pair of different labels p and q, use the triple {&#123;p, q, p ⊕ q&#125;} exactly once. The XOR acts on the <i>labels</i>. Each rule is an ordinary OR with three chosen signs. For example, labels 1 and 6 give label 7, and the rule on S is {¬x₁ ∨ x₆ ∨ x₇}.')
y=note(y+11,'<b>Claim.</b> Deciding solvability remains NP-complete for this pattern as the label length grows. The following construction encodes any 3-SAT instance with three distinct variables per clause. For the variables that occur, it preserves every key and gives each a unique extension.',10.9)
y=sub(y+12,'Place a separate dial at every occurrence')
y=body(y,'Let m be the number of clauses and s the number of variables occurring exactly twice. Choose the smallest {k ≥ 2} with {2ᵏ ≥ m + s}. Labels have a marker bit, two type bits and two k-bit fields. For each clause i, numbered from zero, use three active labels with the original signs.')
y=table(y+10,['Label','Marker','Type','First field','Second field'],[
 ('A(i)','0','01','i','0'),('B(i)','0','10','0','i'),('C(i)','0','11','i','i')],[83,89,84,130,130],21)
y=body(y+9,'For each twice-occurring variable reserve one extra copy A(j) in its own unused slot. All other labels outside the selected copies are inactive. An all-active triple must have one of each type because the types XOR to zero. Since {A(i) ⊕ B(j)} has fields i and j, it can be active only if {i = j} and the third point is C(i). Thus the only all-active triples are the intended clauses.',10.8,15.0)
y=sub(y+11,'Make the copies agree')
y=body(y,'Group copies by variable, ignoring signs. A single copy needs no action. Each remaining group has at least three copies. Put them on a directed cycle. For each consecutive pair p, q use the clause below, writing {X(p)} for the bit on label p.')
y=eq(y+8,'¬X(p)  ∨  X(q)  ∨  X(p ⊕ q)')
y=body(y,'The third point is inactive. Otherwise two copies of one variable would share an intended clause. The next page forces every inactive bit to zero. Each cycle rule then reads “if p is on, q is on.” The cycle forces all copies to agree. Distinct edges have distinct active pairs, so their triples never conflict. No solution to the source puzzle is needed to specify any of these signs.',10.8,15.0)
y=caption(y+10,'Restricting 3-SAT to three distinct variables per clause preserves NP-hardness. Remove tautologies and duplicate literals. Pad a two-literal clause with a fresh bit in both signs in two clauses. Pad a unit clause using all four sign pairs on two fresh bits. An empty clause can be sent to a fixed impossible instance.')
finish(5,y)

head(6,'Verification')
title('Force the unused dials to zero',25.8)
y=body(102,'Start with lock S on the nonzero five-bit labels. Invert the signs for every dial whose unique key bit is 1. The resulting fixed set of 155 rules has one key, all zeros. The code counts keys by propagating unit clauses and splitting on both values of an unset variable. A violated clause contributes zero. When all clauses hold, count every setting of the free dials.')
y=band(y+9,['3517331136524356477412473574573411264613721645264412',
'3331752121447177163155422544116577747265163517311716',
'313243712577222673654133112477341772167241373312341'],'ZERO-FORCING RULES  /  ONE OCTAL DIGIT PER TRIPLE',10.55)
y=caption(y+6,'List triples in increasing lexicographic order with the smallest label first, then the middle, then the largest. Add 1, 2 or 4 for a negative sign in positions one, two or three, respectively. Concatenate the three lines.')
y=sub(y+11,'Use the same 31-point pattern many times')
y=body(y,'Let L be the 16 labels with only the last four bits allowed to vary, including the zero vector for indexing. For each marker-1 label u ending in four zeros, copy the fixed pattern onto L and {u ⊕ L}, omitting zero. Map five-bit label {16a + t} to {au ⊕ t} for a bit a and {0 ≤ t &lt; 16}. This preserves XOR. All copies agree on their shared 15 points. These copies force every marker-1 dial and every nonzero label in L to zero. All active labels lie outside L because their type bits are nonzero.',10.7,14.9)
y=body(y+7,'Let d have just its marker bit on. For each still inactive marker-0 dial h outside L, impose {¬X(h) ∨ X(d) ∨ X(d ⊕ h)}. The two marker-1 labels lie in distinct copies, so this is an unused triple. It forces h to zero. Give every remaining unused triple three negative signs. Each contains an inactive point and therefore passes.',10.7,14.9)
y=body(y+7,'<b>Conclusion.</b> A source key extends by copying its bits and setting every inactive bit to 0. Conversely, the forced zeros and cycles recover a source key from every output key. There are {N = 8 × 4ᵏ − 1} dials and {N(N − 1) / 6} rules. Since {2s ≤ 3m}, this takes polynomial time and uses {O(m⁴)} clauses. Checking a key is polynomial. Together these facts prove the claim on page 5.',10.7,14.9)
y=sub(y+12,'Checks and scope')
y=body(y,'The encoder was checked on five source formulas, including one with a unique key and one with none. For each, we projected all output clauses and tested every source assignment, 96 in total. The proof above covers arbitrary sizes. This exploratory construction makes no priority claim. A polynomial-time solver for all signs on this pattern would still be needed to prove P = NP.',10.6,14.8)
y+=12
rule(y)
txt(L,y+15,'REFERENCES   /   CLICK TO OPEN','SB',9.4,teal)
y+=21
y=ref(y,1,'Clay Mathematics Institute. <i>P vs NP.</i> Problem statement and status.','https://www.claymath.org/millennium/p-vs-np/')
y=ref(y,2,'J. Aspnes. <i>Notes on Computational Complexity Theory.</i> Yale, 2024, §5.3.1, search and decision for 3-SAT.','https://cs.yale.edu/homes/aspnes/classes/468/notes.pdf')
y=ref(y,3,'R. Williams, C. Gomes and B. Selman. <i>On the connections between backdoors, restarts, and heavy-tailedness in combinatorial search.</i> 2003, §2.','https://www.cs.cornell.edu/gomes/papers/sat03.pdf')
y=ref(y,4,'R. Dechter. <i>Bucket elimination: A unifying framework for reasoning.</i> Artificial Intelligence 113 (1999), 41–85.','https://ics.uci.edu/~dechter/publications/r76A.pdf')
finish(6,y)
c.save()
