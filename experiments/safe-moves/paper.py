"""Regenerate the illustrated note with ReportLab and the specified open fonts."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from typeset import prepare

from pathlib import Path
import csv

import re
root=Path(__file__).resolve().parent
def records(name):
    with (root/'data'/name).open(newline='') as f:
        return list(csv.DictReader(f))
import json
from statistics import median
sizes=records('sizes.csv')
arch=[a for a in records('summary.csv') if a['subset']=='all']
blocks=[a for a in records('summary.csv') if a['subset']=='blocked']
budget=records('budget_summary.csv')
odd=records('odd_summary.csv')
keys=records('settings.csv')
moves=records('moves.csv')
assert len(moves)==32768 and sum(r['preserved']=='50' for r in moves)==15637
assert sum(r['preserved']=='50' and r['changed']!='0' for r in moves)==996
sample=next(a for a in records('backbones.csv') if a['seed']=='17012809')
fixed={abs(i):int(i>0) for i in map(int,sample['fixed'].split())}
assert len(fixed)==121 and sum(int(a['opens']) for a in keys)==50
assert sample['proof_nodes']=='1939'
assert [int(a['decided']) for a in arch]==[81,84,213,1539,2065]
assert blocks[-1]['decided']=='1979'
assert [int(a['finished']) for a in sizes]==[39,39,10,0,0,0,0]
assert sum(int(a['direct']) for a in budget)==319
assert sum(int(a['probe']) for a in budget)==256
assert [a['sat'] for a in odd if a['group']=='planted']==['24','24','24','0']
dest=prepare('LockLab-Safe-Moves.pdf')
c=Canvas(str(dest),pagesize=(612,792),pageCompression=1,invariant=1)
c.setDateFormatter(lambda *args: 'D:20261215091700Z')
c.setTitle('A key before a safe turn | Boolean Lock Lab')
c.setSubject('Local substitutions, global parity witnesses and resolution proof limits for 3-SAT')
c.setCreator('Boolean Lock Lab / Research note 17')
c.setAuthor('Boolean Lock Lab · Research note prepared with ChatGPT')
ink='#112D34'; dark='#133940'; teal='#006D65'; mint='#BDF2E0'; pale='#E4F4EF'; bg='#F2F5F4'; slate='#445D64'; grey='#D6E1E0'; white='#FFFFFF'; amber='#F5CA7D'; warm='#FFF2D9'
def fill(a):c.setFillColor(HexColor(a))
def rect(x,y,w,h,col,r=0):
    fill(col)
    if r:c.roundRect(x,792-y-h,w,h,r,fill=1,stroke=0)
    else:c.rect(x,792-y-h,w,h,fill=1,stroke=0)
def line(x,y,u,v,col=grey,width=.6):
    c.setStrokeColor(HexColor(col));c.setLineWidth(width);c.line(x,792-y,u,792-v)
def text(x,y,s,sz=11,font='S',col=ink,mode='left'):
    c.setFont(font,sz);fill(col)
    sw=pdfmetrics.stringWidth(s,font,sz)
    pos=x-(sw if mode=='right' else sw/2 if mode=='center' else 0)
    if pos<36 or pos+sw>576:raise ValueError(('bounds',pg,s,pos,sw))
    fn={'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[mode]
    fn(x,792-y,s)
def p(x,y,txt,w=516,sz=11.5,lead=16,col=ink,limit=None):
    txt=re.sub(r'([ⱼᵢᵏ⊕ʳ∣⌊⌋∧↦∨∃∀→≤≥≠ρλ∈∧¬∪⊆≡⇒×₂ΩδΘμ∅∥⌈⌉ⁿ⁶])',r'<font name="D">\1</font>',txt)
    style=ParagraphStyle('z',fontName='S',fontSize=sz,leading=lead,textColor=HexColor(col),splitLongWords=False)
    obj=Paragraph(txt,style)
    _,h=obj.wrap(w,900)
    obj.drawOn(c,x,792-y-h)
    if limit and y+h>limit:raise ValueError(('overflow',pg,txt[:45],y+h,limit))
    return y+h
def header(n,sect,title,desc):
    global pg
    pg=n
    c.bookmarkPage('p'+str(n));c.addOutlineEntry(title,'p'+str(n))
    text(48,39,'BOOLEAN LOCK LAB   /   RESEARCH NOTE 17',9.0,'M',teal)
    text(564,39,sect.upper(),9,'M',slate,'right');line(48,51,564,51)
    text(47,92,title,25 if len(title)<34 else 23,'LB')
    p(48,107,desc,516,12.3,17.3,slate,149)
    line(48,747,564,747)
    text(48,767,'15 DEC 2026    /     EXPLORATORY STUDY     /     PREPARED WITH CHATGPT',8,'M',slate)
    text(564,767,'%02d  /  10'%n,9,'M',teal,'right')
def h(y,title):
    text(48,y,title,15,'SB')
def label(x,y,v):text(x,y,v.upper(),9,'M',teal)
def table(y,titles,rows,widths,lh=25,sz=10.2,mono=(),right=(),hi=(),head=24):
    x=48;total=sum(widths)
    rect(x,y,total,head,ink)
    for i,(s,w) in enumerate(zip(titles,widths)):
        text(x+(w-10 if i in right else 10),y+head*.68,s,9,'SB',white,'right' if i in right else 'left')
        x+=w
    y+=head
    for j,row in enumerate(rows):
        x=48
        rect(x,y,total,lh,pale if j in hi else (bg if j%2==0 else white))
        for i,(s,w) in enumerate(zip(row,widths)):
            font='M' if i in mono else ('SB' if j in hi else 'S')
            if pdfmetrics.stringWidth(s,font,sz)>w-17:raise ValueError(('width',pg,s))
            text(x+(w-10 if i in right else 10),y+lh*.5+sz*.34,s,sz,font,teal if j in hi else ink,'right' if i in right else 'left')
            x+=w
        y+=lh
    line(48,y,48+total,y)
    return y
def box(y,title,txt,height=77):
    rect(48,y,516,height,pale,8)
    text(62,y+22,title,12.4,'SB',teal)
    p(62,y+30,txt,487,10.8,14,ink,y+height-4)
def end():c.showPage()
def eq(y,s,size=12,col=ink):
    text(306,y,s,size,'D',col,'center')
def small(y,s,limit,sz=11.25):
    return p(48,y,s,516,sz,15.4,ink,limit)
def chip(x,y,w,s,col=teal,txt=white,sz=11):
    rect(x,y,w,29,col,5)
    text(x+w/2,y+18.7,s,sz,'SB',txt,'center')
def url(x,y,s,link,sz=10.6):
    text(x,y,s,sz,'SB',teal)
    w=pdfmetrics.stringWidth(s,'SB',sz)
    line(x,y+2,x+w,y+2,teal,.4)
    c.linkURL(link,(x,792-y-3,x+w,792-y+sz),relative=0,thickness=0)
def num(x,y,v,note):
    text(x,y,v,23,'LB',mint)
    text(x,y+18,note,10.8,'S',white)
def sub(y,title):text(48,y,title,13.2,'SB',teal)

def mathbar(y,s,sz=13):
    rect(48,y,516,45,bg,7)
    eq(y+27,s,sz,teal)
def note(y,s,limit):
    p(48,y,s,516,10.3,14,slate,limit)




def formula(y,s,size=14,panel=True):
    if panel:rect(48,y,516,46,bg,7)
    groups=[]
    for part in re.split(r'([_^]\{[^{}]+\})',s):
        if not part:continue
        shift=0
        if part[:2] in ('^{','_{'):
            shift= -size*.46 if part[0]=='^' else size*.22
            part=part[2:-1]
        fs=size*.7 if shift else size
        groups.append((part,fs,shift,pdfmetrics.stringWidth(part,'D',fs)))
    width=sum(g[-1] for g in groups)
    assert width<501,(pg,s,width)
    x=306-width/2
    for part,fs,shift,w in groups:
        text(x,y+28+shift,part,fs,'D',teal)
        x+=w

def para(y,title,txt,limit):
    sub(y,title)
    small(y+12,txt,limit)




def dot(x,y,r,col):
    fill(col)
    c.circle(x,792-y,r,fill=1,stroke=0)
def arrow(x,y,u,v,col=teal):
    import math
    line(x,y,u,v,col,1.2)
    a=math.atan2(v-y,u-x)
    for b in (a+.52,a-.52):
        line(u,v,u-5*math.cos(b),v-5*math.sin(b),col,1.3)


def fmt(n):return f'{int(n):,}'
def rows(a,fields):return [[fmt(t[k]) for k in fields.split()] for t in a]

header(1,'Findings','A key before a safe turn',
       'Can a solver keep shrinking every Boolean lock by proving a few dials safe to set? A family of examples shows why it may be easier to find a whole key first.')
rect(48,161,516,95,dark,8)
num(65,201,'1,979 / 2,068','Note 16 exclusions solved')
num(266,201,'0 / 160','Fresh tests at 80–128 dials')
num(446,201,'121 / 128','Fixed in one lock')
para(290,'The experiment','We let a solver replace a dial by a constant or by another dial, possibly reversed. Each changed rule needed a proof. Small tables handled some remaining cases. This solved 95.7% of the cases beyond Note 16’s rules, but all 160 larger random locks remained undecided. Unified solved those 160.',376)
para(396,'The surprise','On one 128-dial lock, the short proof test certified zero first moves. A separate search plus enumeration identified all 50 keys. We tried each of 32,768 replacements against them. Exactly 15,637 were safe, including 996 that changed at least one working key.',482)
para(501,'The mathematical result','The proposed proof constructs locks with a unique key that linear algebra can find efficiently. Yet any first substitution affecting up to one eighth of the dials requires an exponentially long proof in the specified resolution model. On a separate family of impossible locks, the obstruction extends to substitutions of every size.',603)
box(620,'What this changes for Lock Lab','Look for a key directly when algebra can exploit the rules. Keep a complete solver for unresolved cases. The results rule out one guarantee for one proof method. They give no general polynomial algorithm or lower bound for 3-SAT.',91)
note(720,'Research draft for review. Pages 8–9 outline the proof. The companion archive includes the full derivation.',742)
end()

header(2,'Worked example   /   17012809','Seven dials can still move',
       'This 128-dial lock has 545 clauses. After an independent search proved 121 values fixed, those values alone satisfied 541 clauses. Each amber cell is a dial that varies across keys.')
label(49,165,'All dials in numerical order')
text(559,165,'0 / 1  fixed      ?  varies',9,'M',slate,'right')
for j in range(8):
    text(49,188+j*22,str(16*j+1).rjust(3),10,'M',slate)
    for i in range(16):
        index=16*j+i+1
        x=78+i*30.35
        y=174+j*22
        known=index in fixed
        rect(x,y,27.5,19.3,pale if known else amber,3)
        text(x+13.75,y+13.5,str(fixed.get(index,'?')),11,'M',teal if known else ink,'center')
sub(379,'The four surviving rules')
formula(392,'(¬x_{39} ∨ ¬x_{66}) ∧ (¬x_{66} ∨ ¬x_{49}) ∧ (¬x_{31} ∨ x_{76}) ∧ (¬x_{31} ∨ x_{98})',13)
table(452,['Dials','If the first dial is 0','If the first dial is 1','Choices'],[
    ['66, 39, 49','Any of four pairs','Only 00','4 + 1'],
    ['31, 76, 98','Any of four pairs','Only 11','4 + 1'],
    ['63 alone','Allowed','Allowed','1 + 1']],[111,155,163,87],25,10.6,mono=(0,),right=(3,))
formula(565,'Number of keys  =  5 × 5 × 2  =  50',15)
small(626,'The groups share no dials, so multiply their counts. The offline demo checks every setting against all 545 original clauses. It also tests a replacement on each key. Setting dial 31 to zero produces a valid key all 50 times. Setting it to one breaks 30.',694)
note(699,'If B dials are fixed, at least B² substitutions already hold. Each can take its own constant or copy one of B − 1 other fixed dials with the appropriate sign. Here 121² = 14,641 such rules leave all keys unchanged.',741)
end()

header(3,'Algorithm','What makes a turn safe?',
       'A safe turn preserves every extendible setting of the other dials. A forced dial takes the same value in every key. Safety allows more freedom.')
sub(165,'A two-dial example')
formula(178,'F = (x ∨ y)       x ← 1       G = true',14)
small(237,'Both values of y can still extend to a key. Setting x to one is safe, even though the original key (0, 1) shows that x was never forced. We only need to recover one valid full key.',292)
sub(312,'The check for an arbitrary formula')
formula(325,'G = F[x ← b]     b ∈ {0, 1, y, ¬y}     y ≠ x',14)
small(385,'Every key for G lifts to a key for F by setting x to the indicated expression. For the reverse direction, take each changed clause D that survives. Assume all its literals are false and try to force a contradiction in F. If that works for every D, the projection is exact.',459)
formula(468,'F ⇒ G       and       G ⇒ ∃x F       give       G ≡ ∃x F',14)
para(545,'How a short proof works','Propagate clauses with just one possible true literal. If propagation stalls, pick another dial. Both of its settings must lead to contradictions. The solver tries all eligible pivots up to depth two for constants and depth one for copies. Each changed clause gets its own proof.',635)
box(646,'What happens after a move','Save the substitution and repeat. Each success deletes at least one live dial without adding clauses. If no move works, try small tables. When a key emerges, undo the substitutions in reverse order and check the original lock.',87)
end()

header(4,'Archive and scale','What survived the larger tests?',
       'All runs start from the same 2,160 formulas. Rules accumulate down the table. Direct decisions include immediate contradictions and completed rewrites.')
desc=['Constants, propagation','Add signed copies','Add one split for constants','Add one split for copies','Add two splits for constants']
table(155,['Permitted proofs','Moved','Direct','Tables add','Decided','Missed'],
      [[name]+r for name,r in zip(desc,rows(arch,'moved direct table_added decided open'))],
      [182,65,64,76,70,59],23,10.2,right=(1,2,3,4,5),hi=(4,))
small(307,'Note 16 found 92 table fits after testing alternative elimination orders. Of the 2,068 exclusions, the new run solved 1,757 directly and 222 more by tables, including 969 SAT and 1,010 UNSAT in total. Its single greedy order missed six earlier parity fits.',368)
sub(391,'Fresh random triples at 4.26 clauses per dial')
label(48,415,'Dials')
label(121,415,'Of 40 runs per size')
text(562,415,'Decided   /   Moved',9,'M',slate,'right')
for j,r in enumerate(sizes):
    y=428+j*23
    a,b=int(r['finished']),int(r['changed'])
    text(52,y+12,str(r['n']),10.8,'M',ink)
    rect(120,y,302,15,bg,3)
    if b:rect(120,y,302*b/40,15,amber,2)
    if a:rect(120,y,302*a/40,15,teal,2)
    text(558,y+12,f'{a:2}     /     {b:2}',10.7,'M',ink,'right')
for x,col,s in [(49,teal,'Decided'),(155,amber,'Changed, then stalled'),(347,bg,'No first move')]:
    rect(x,600,12,12,col,2);text(x+18,610,s,10,'S',slate)
small(629,'All 88 decisions agreed with Unified. At 80–128 dials, 123 locks resisted the first move and 37 stalled after one to three moves. This is a sample of four sizes. It does not establish a sharp transition at 80.',688)
note(697,'The archive mixes 2,000 SATLIB formulas at 50 dials with 80 mixed and 80 parity cases. Its strongest pass made 722,013,077 propagation calls, excluding witness reconstruction. These are counts of solved cases.',740)
end()

header(5,'Independent checks','How much was hidden?',
       'Of the 123 larger locks where no first move passed, 61 were impossible and 62 had keys. A separate search then found the dials fixed in every key.')
rect(48,159,516,84,dark,8)
num(65,194,'62 / 62','Had forced dials')
num(239,194,'53.0%','Median fraction fixed')
num(419,194,'32 / 62','At least half fixed')
para(274,'How the count was certified','A separate search found witness keys showing both values for every varying dial. A proof tree splits on a dial at each branch. Each leaf either reaches a contradiction or forces all the claimed fixed values by unit propagation. Four keys and 1,939 tree nodes suffice to verify the example on page 2. Finding this proof can take exponential work.',374)
sub(395,'A second experiment with a fixed search allowance')
small(407,'One procedure spent up to 2n² search nodes on the original problem. The other spent up to n nodes for each value of each unfixed dial. It could repeat a sweep after proving new values. Either procedure could return a key or a refutation.',470)
table(477,['Dials','Inputs','One search','Probe each dial','Both missed'],
      [['32–128','280','280','238','0']]+rows(budget[7:],'n count direct probe neither'),
      [92,78,105,142,99],22,10.6,right=(1,2,3,4),hi=(4,))
small(623,'Across 328 inputs, one search decided 319 and probing decided 256. Nine at 256 dials remain unresolved by both. On the 128-dial example one search found a key in 221 nodes, without proving which dials had to be fixed.',685)
note(697,'Each probe sweep can spend up to 2n² nodes. Multiple sweeps can cost more than one search. These are separate procedures with different total allowances. The comparison measures coverage only.',742)
end()

header(6,'Global shortcut','Solve for a whole key',
       'A three-literal rule passes if one, two or three literals are true. Requiring an odd count accepts one or three. This stronger condition gives a linear system over bits.')
formula(158,'(x ∨ ¬y ∨ z)     becomes     x ⊕ (1 ⊕ y) ⊕ z = 1',14)
small(216,'In this example x, y and z must have even parity. Build one equation per clause. The row of A records which variables occur. The corresponding bit of b is one flipped once for each negative sign. A solution to Ax = b opens the lock.',285)
sub(301,'Allow two errors in the stronger condition')
formula(314,'Ax = b ⊕ e       HA = 0       He = Hb',15)
small(372,'Rows of H form a basis for all linear dependencies among the rows of A. The vector Hb, called a syndrome, tells us which dependencies fail. Look for zero, one or two columns of H whose XOR equals Hb. Flip those entries of b, solve once, then check the original clauses. If the check fails, the answer is still unknown.',462)
table(470,['Test group','Inputs','Keys found','Unresolved'],[
    ['Planted, no altered rows','24','24','0'],
    ['Planted, one or two altered rows','48','48','0'],
    ['Planted, three altered rows','24','0','24'],
    ['Archived parity formulas','80','40','40'],
    ['Other archived formulas','2,080','0','2,080'],
    ['Fresh random formulas, 32–256 dials','328','0','328']],
    [230,78,104,104],21,10.3,right=(1,2,3),hi=(1,))
note(634,'Planted tests used 24 base locks, four each at 32, 64, 96, 128, 256 and 512 dials. Each variant keeps the same key. Unified solved all 64 variants in its supported range through 128. Three archived parity keys closed gaps in the rewrite run. No speed advantage was established.',699)
note(700,'Unified extracts implied equations. This experiment deliberately strengthens clauses to propose a key. Inconsistency of the stronger system never proves that the original lock is impossible.',742)
end()

header(7,'Limit of the shortcut','How many errors are needed?',
       'For any working key, a parity error means a clause has exactly two true literals. The number of these exceptions can grow in direct proportion to the size of a solvable lock.')
sub(166,'A counterexample you can repeat')
formula(178,'(a ∨ b ∨ c) ∧ (¬a ∨ b ∨ c)',15)
small(237,'Set b to one and both clauses pass. Exactly one clause has even truth count because the two differ on a single literal. Repeat this pair t times with disjoint variables. The lock has 3t dials and every working key has exactly t parity exceptions.',304)
sub(325,'The same obstruction arises with random clauses')
small(337,'Fix a candidate assignment and choose independent signs. With uniform signs the probability of even truth count is 1/2. To guarantee a working key, first plant a key and sample uniformly from its seven allowed sign patterns per clause. At least three patterns still give an even count for the candidate. This gives a lower bound p = 3/7.',422)
formula(430,'Pr[min_{x} |Ax ⊕ b| ≤ qm]  ≤  2^{ n − m D₂(q ∥ p)}',14)
formula(478,'D_{2}(q ∥ p) = q log₂(q / p) + (1 − q) log₂((1 − q) / (1 − p))',12,False)
small(530,'Here the bars count errors, m counts clauses and q is below p. Bound the lower tail for one candidate, then sum that probability over every assignment. At 4.26 clauses per dial the following bounds decay exponentially, up to rounding of m.',593)
table(600,['Distribution','Error fraction q','Probability of so few errors'],[
    ['Uniform signs','20%','At most 2 to the power −0.1845n*'],
    ['Seven patterns, key planted','15%','At most 2 to the power −0.1066n*']],
    [169,104,243],23,10.3,right=(1,))
note(683,'* A constant factor covers rounding. The planted distribution here differs from the deliberately odd rows on page 6. Many exceptions could still have a short description. Counting them gives no lower bound on all possible algorithms.',740)
end()

header(8,'Proof sketch   /   1 of 2','A limit on short proofs',
       'Consider replacing dials with constants or signed copies of surviving dials. For each new clause, demand an ordinary resolution proof from the current clauses. Allow weakening.')
sub(168,'Two claims under this requirement')
small(180,'There exist arbitrarily large locks with a unique key recoverable by linear algebra, yet a first rewrite of one through ⌊n/8⌋ dials requires an exponentially long proof. There also exist impossible locks for which the same holds for every positive rewrite size. This bound concerns the length of the specified proofs.',260)
sub(282,'Why a clause only three literals wide can be expensive')
small(294,'Connect each original clause to its three variables. Choose a graph without cycles of length ten or less. Require every set of t clauses, up to δn for some fixed δ &gt; 0, to touch more than 7t/4 variables. If v are touched and b occur only once, counting occurrences gives',365)
formula(371,'3t ≥ 2v − b       so       b ≥ 2v − 3t > t / 2',14)
small(429,'For sets of two through five clauses the graph is a forest. Then b is at least t + 2. Together the bounds give more than three variables occurring once in every set of size two through δn.',482)
small(497,'Let μ(C) be the minimum number of input clauses implying C. Every variable occurring once in a minimum set must appear in C. Otherwise remove its only clause, find an assignment falsifying C while satisfying the rest, then adjust that variable to restore the clause. This contradicts implication.',574)
small(588,'Every new nontrivial clause of width at most three therefore needs more than δn inputs. Resolution can at most add the costs of its parents. The first proof line above δn/2 has cost at most δn, hence width greater than δn/4.',653)
box(658,'From width to length','Falsify the target. A narrow refutation would lift to a proof of the target with at most three extra literals per line. The width–length theorem of Ben-Sasson and Wigderson then implies exponential length. See the appendix for the transfer.',80)
end()

header(9,'Proof sketch   /   2 of 2','How to build the two families',
       'This existence argument describes large theoretical examples. The finite planted tests used the initial random rows. They did not assume or verify the asymptotic graph properties.')
sub(166,'Start with clauses having an odd number of positive literals')
formula(179,'(x_{i} ∨ ¬x_{j} ∨ ¬x_{k})        (¬x_{i} ∨ x_{j} ∨ ¬x_{k})',15)
small(237,'For each i choose eight rows of each kind with fresh independent draws of distinct partners j and k. Add 20n random triples with signs uniform among the four odd patterns. The all-ones key works. Relabeling dials and reversing their signs can hide it.',298)
small(310,'With probability tending to one, the expansion condition holds. Short cycles are sparse and separated. Removing one row per short cycle costs at most one row per variable. For any nonempty group of at most n/8 dials there is an i inside it with at least two surviving rows of each kind whose partners are outside. The appendix gives the probability bounds.',401)
sub(420,'Why the full key is easier to present')
small(432,'Changing a small group away from all ones breaks a positive row for such an i. The extra random rows rule out all larger changes with high probability. The unique key solves the odd equations, so Gaussian elimination recovers it.',496)
small(504,'A constant replacement for i shortens a surviving row to a new binary clause. For a copy, choose a partner pair that avoids the copied dial. The resulting triple shares two variables with an input row, so it cannot also be an input row without a four-cycle. Either rewrite needs the long proof on page 8.',583)
sub(604,'Why larger groups cannot always save an impossible lock')
small(616,'Resample signs uniformly. With at least 6n rows the probability of any key is at most 2ⁿ(7/8)⁶ⁿ, which tends to zero. Take a minimal impossible subset. A rewrite with no new clause would leave a proper subset, now solvable by minimality. Lifting that key would solve the original, a contradiction.',699)
note(703,'This is a proof draft for independent review. Neither family rules out a more expressive proof system.',742)
end()

header(10,'Implications and sources','What would count as progress?',
       'If a single uniform algorithm could always decide a lock or safely remove even one live dial in polynomial time, an entire solution would take at most n successful rounds.')
formula(158,'T(N) ≤ poly(N) · 2^{r}     and     r ≤ c log₂ N     give     T(N) ≤ poly(N) · N^{c}',12.1)
small(216,'The argument requires intermediate sizes bounded by a polynomial in the original bit length N, efficient reconstruction and coverage of impossible locks. A terminal search can use r independent bits. The table stage limits each group of remaining neighbors to ⌊log₂ N⌋. This study gives no guarantee that every lock can meet either limit.',303)
para(320,'The next question','Can we describe many parity exceptions using a small number of independent bits? A list of k arbitrary positions among m clauses can cost about k log₂ m bits. A useful compression must be discovered from the clauses, support efficient checking and reconstruction, and handle inputs with no key.',410)
sub(429,'Reproduce the results')
small(440,'The archive includes the proof appendix, source, original inputs, seeds, decision logs and witnesses. Run the following inside its top folder with Python 3.12 and a C++17 compiler. The first command checks small cases. The second regenerates the study offline.',504)
rect(48,512,516,54,dark,7)
text(63,534,'python -B replay.py --quick',11,'M',mint)
text(63,552,'python -B replay.py --jobs 4',11,'M',white)
sub(597,'Research and data')
for j,(name,link) in enumerate([
    ('Ben-Sasson & Wigderson · Resolution width','https://people.inf.ethz.ch/emo/SatSem05/Papers/BensassonWidgerson01.pdf'),
    ('Eén & Biere · Variable elimination','https://www.cs.toronto.edu/~fbacchus/csc2512/Readings/EenBiere-SAT05.pdf'),
    ('Gwynne & Kullmann · Unit reasoning','https://arxiv.org/abs/1204.6529'),
    ('CadiBack · Backbone extraction','https://drops.dagstuhl.de/storage/00lipics/lipics-vol271-sat2023/LIPIcs.SAT.2023.3/LIPIcs.SAT.2023.3.pdf'),
    ('Pudlák et al. · Hard instances for PPSZ','https://drops.dagstuhl.de/storage/00lipics/lipics-vol080-icalp2017/LIPIcs.ICALP.2017.85/LIPIcs.ICALP.2017.85.pdf'),
    ('Heule et al. · Proof systems','https://pubmed.ncbi.nlm.nih.gov/32226181/'),
    ('Lock Lab · Pinned benchmark snapshot','https://github.com/helenristov/pnp-lab/tree/a0ae5e7474a4bf48d20ac6577c2b7d2af68aa306/benchmarks'),
    ('Cook · The P versus NP problem','https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf')]):
    url(48+(j%2)*281,622+(j//2)*24,name,link,10.25)
note(714,'The cited papers supply background and proof tools. The Lock Lab constructions and measurements are our own analysis for this draft.',744)
end()

c.save()
