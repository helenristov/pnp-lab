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
from statistics import median
from collections import Counter
import json
arch=records('classification.csv')
rings=records('rings.csv')
stats=json.loads((root/'data/checks.json').read_text())
assert Counter(t['verdict'] for t in arch)=={'proved above cap':2068,'SAT':50,'UNSAT':42}
assert len(arch)==2160 and all(a['expected']==a['unified'] for a in arch)
assert sum(a['first']!='OUTSIDE' for a in arch)==81
assert all(int(a['new_pairs'])==0 for a in records('algebra.csv'))
assert sum(int(a['initial_pairs'])>0 for a in records('algebra.csv'))==313
assert len(rings)==52 and sum(a['route']=='checked' for a in rings)==41
assert all(a['width']=='8' for a in rings if a['route']=='checked')
assert stats['closure']['outside_all']==12
assert len(records('recovered.csv'))==48
assert len(records('residuals.csv'))==245 and len(records('partial.csv'))==2068
times=records('times.csv')
def ms(name,method):
    a=[int(t['ns']) for t in times if t['case']==name and t['engine']==method]
    assert len(a)==7
    return median(a)/1e6
dest=prepare('LockLab-Coordinated-Reductions.pdf')
c=Canvas(str(dest),pagesize=(612,792),pageCompression=1,invariant=1)
c.setTitle('When many dials can move together | Boolean Lock Lab')
c.setSubject('Checked CNF retractions, interface tables and a complete width-cap audit of 2,160 cases')
c.setCreator('Boolean Lock Lab / Research note 16')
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
    txt=re.sub(r'([ⱼᵢᵏ⊕ʳ∣⌊⌋∧↦∨∃∀→≤≥≠ρλ∈∧¬∪⊆≡⇒×₂])',r'<font name="D">\1</font>',txt)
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
    text(48,39,'BOOLEAN LOCK LAB   /   RESEARCH NOTE 16',9.0,'M',teal)
    text(564,39,sect.upper(),9,'M',slate,'right');line(48,51,564,51)
    text(47,92,title,25 if len(title)<34 else 23,'LB')
    p(48,107,desc,516,12.3,17.3,slate,149)
    line(48,747,564,747)
    text(48,767,'15 DEC 2026    /     EXPLORATORY STUDY     /     PREPARED WITH CHATGPT',8,'M',slate)
    text(564,767,'%02d  /  09'%n,9,'M',teal,'right')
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

header(1,'Finding a smaller lock','When many dials can move together',
       'Can a solver simplify a lock when no two dials have to agree? Yes, on a structured family. A separate audit identifies exactly where this method stops on 2,160 earlier problems.')
rect(48,157,516,94,dark,10)
num(66,200,'672 to 21','dials in one test')
num(245,200,'83,328 to 84','distinct clauses')
num(448,200,'8','peak neighbors')
line(226,177,226,230,'#456264',.7);line(427,177,427,230,'#456264',.7)
para(284,'The shortcut','A SAT solver needs one working key. That gives it permission to discard some valid keys if it can prove that at least one survives whenever the lock opens. On the ring below, every pair of dials allows all four settings. Even so, whole groups can safely copy one representative in their own layer.',366)
rect(48,367,516,132,bg,8)
label(63,389,'Three adjacent layers')
label(365,389,'What remains')
for i in range(2):
    for a in range(4):
        for b in range(4):
            if a!=b:line(87+83*i,408+19*a,170+83*i,408+19*b,'#C7D7D6',.7)
path=[0,2,1]
for i in range(2):
    line(87+83*i,408+19*path[i],170+83*i,408+19*path[i+1],teal,2.7)
for i in range(3):
    for a in range(4):
        dot(87+83*i,408+19*a,6,teal if a==path[i] else '#A7C0BD')
arrow(286,438,339,438)
for i in range(2):line(384+i*68,438,452+i*68,438,teal,2.4)
for i in range(3):dot(384+68*i,438,8,teal)
text(64,486,'Each circle holds three Boolean dials.',9.4,'S',slate)
text(363,486,'One cell per layer survives.',9.4,'S',slate)
para(530,'What the audit established','The first pass solved 81 archived formulas. Trying other orders added 11. For the other 2,068 we ruled out every permitted rewrite followed by every order at the chosen table limit. Of those blocked cases, 1,045 have working keys. An obstruction to this method says nothing about whether a key exists.',615)
box(632,'Keep Unified as the default','Unified decided all 2,160 earlier formulas. The new technique gives a mathematical guarantee on the rings and helps on selected examples. The general question of polynomial time for every 3-SAT input remains open.',90)
end()

header(2,'The example','A ring with room to disagree',
       'A cell holds three bits. Consecutive layers are connected wherever the column numbers differ. Every connection must obey the same rule, including the return to the first layer.')
sub(175,'A cell may stay still or take one step forward')
rect(48,192,516,110,dark,9)
seq=['001','011','010','110','100','101']
for j,v in enumerate(seq):
    x=67+j*80
    rect(x,212,55,31,mint,6)
    text(x+27.5,233,v,13,'M',ink,'center')
    if j<5:arrow(x+59,227,x+76,227,mint)
line(494,244,494,264,mint,1.1);line(494,264,94,264,mint,1.1)
arrow(94,264,94,245,mint)
text(306,287,'Every listed state can also repeat. The states 000 and 111 are excluded.',10.3,'S',white,'center')
small(320,'Use seven layers and give every cell in a layer the same value shown below. In layer B, each cell can independently choose either listed value because both fit between the states of A and C.',374)
for i,(name,v) in enumerate(zip('ABCDEFG',['001','001','011','010','110','100','101'])):
    x=48+i*75
    rect(x,382,66,81,pale if i==1 else bg,6)
    text(x+33,401,name,10,'SB',teal,'center')
    text(x+33,425,v,12,'M',ink,'center')
    if i==1:text(x+33,448,'011',12,'M',teal,'center')
note(474,'The final transition goes from 101 back to 001. With 32 cells in B, these choices alone give at least 4,294,967,296 full keys. A solver can discard many of them safely.',521)
para(549,'What a pairwise test would see','The six constant patterns give all four settings to any two different bit positions. For two dials in the same position of different cells, choose the step that flips that bit. Move the flexible layer to the first dial, flip it alone and complement the whole key if needed. This gives both unequal settings too.',639)
box(645,'No hidden linear equality','Each individual dial can change while all other dials stay fixed in a suitable pair of keys. Subtract those keys modulo two. Any parity equation true of every key must have coefficient zero on that dial. The argument applies to every dial.',86)
end()

header(3,'The clauses and the algebra','What the two-dial tests miss',
       'The diagram is implemented as strict 3-SAT. “Not all equal,” written NAE, means that a triple contains both bit values. Two opposite clauses enforce that condition.')
formula(154,'NAE(a,b,c)  =  (a ∨ b ∨ c) ∧ (¬a ∨ ¬b ∨ ¬c)',13.8)
small(216,'On an arrow from X to Y, take u from position j of X. Read c, a, b from Y starting at j in cyclic order. For each of the three positions, require both rules below. This uses twelve clauses per arrow.',271)
formula(276,'NAE(u,a,b)   ∧   NAE(¬u,b,c)',15)
small(339,'If a and b agree, the first rule forces u to be different. If b and c agree, the second forces u to equal them. Both demands conflict when a, b and c all agree. In each other target state one source bit remains free. The 64 input pairs give exactly the twelve allowed arrows on page 2.',414)
sub(439,'A short algebraic explanation')
small(452,'Use arithmetic modulo two. The polynomial q equals one precisely on all-equal triples. Let A = q(u,a,b) and B = q(1+u,b,c). Multiplying and adding gives the identity below.',506)
formula(514,'q(a,b,c) = (1+a+b)(1+b+c) = (1+b+c)A + (1+a+b)B',12.6)
small(577,'When A and B vanish, the three target bits satisfy q = 0. This is a quadratic constraint even though no global linear equation survives. Equivalently, resolve the two pairs of opposite clauses on u.',634)
box(644,'The experiment also found a limit','One round of this rule recovered all 224 target-cell constraints on the 672-dial ring. Among 2,160 archived formulas, 313 contained an opposite clause pair. The same rule added zero new NAE triples anywhere in that archive.',86)
end()

header(4,'Recognition and proof','How the solver finds the rewrite',
       'The program sees only clauses, including randomly shuffled variable names, signs and clause order. It receives no cell IDs, ring diagram, target key or solution count.')
para(174,'1   Recover the cells','Count distinct unsigned clause triples containing each pair of dials. Two bits of the same cell occur together in 2(t − 1) triples, for t cells per layer. An external pair occurs together at most twice. Joining pairs with count above two recovers each three-dial cell for t ≥ 3.',256)
para(276,'2   Find a closed path','A clause names one source bit and two target bits. This reveals the directed edges. Cells sharing a successor form a layer. Follow the layers in order and keep one cell in each, checking that the last can reach the first. A path exists even for an odd ring because three columns suffice.',359)
para(379,'3   Align the bits, then check every clause','For each cell and its chosen representative, take a common successor. Try the six possible coordinate orders and eight possible sign choices against that successor. Apply every proposed substitution at once. Reject the proposal unless every image is an actual clause of the original formula.',466)
formula(476,'ρ(¬x) = ¬ρ(x)     ρ(ρ(x)) = ρ(x)     G = ρ(F) ⊆ F',13.5)
small(538,'Every key of F restricts to a key of G because G is a subset. Conversely, give each original dial x the value of the signed literal ρ(x) under a key of G. Every original clause then evaluates exactly like its image. This works even when no key exists, because the two formulas must agree on existence.',620)
box(632,'Why one cell at a time fails','On the flexible rings, fixing a whole layer forces its predecessor to stay fixed too. The missing connection in each column pins down the source cell. This propagates around the ring. Any strict reduction must therefore move at least one whole cell in every layer. The proof is in the companion notes.',98)
end()

header(5,'Mathematical guarantee','What controls the work',
       'The number of dials left in the entire problem can grow. What matters here is how many other dials a single elimination step must consult.')
para(172,'How a table replaces one dial','Take all remaining conditions that mention x. Call their conjunction D and their other variables S. For each setting of S, ask whether either setting of x works. Keep a witness so a full key can be rebuilt in reverse order. An empty table of allowed settings proves impossibility.',260)
formula(266,'M(S) = D(0,S) ∨ D(1,S)           w = max |S|',14)
small(329,'Each removal joins the remaining neighbors. On the reduced ring, two neighbors share the same cell and six are in adjacent cells. Removing the whole cell connects its two neighbors into a shorter ring. The final three cells form a clique of nine dials. The largest outgoing table has 256 entries.',406)
sub(429,'Flexible rings with seven layers')
growth=[]
for t in [3,4,8,16,32]:
    a=next(z for z in rings if z['mode']=='free' and z['L']=='7' and z['seed']=='16071' and z['t']==str(t))
    growth.append([str(t),a['n'],f"{int(a['m']):,}",a['raw_first'],a['variables'],a['width']])
table(445,['Cells / layer','Dials','Clauses','First degree','Dials left','Width'],growth,
      [97,64,91,102,91,71],22,10.4,right=(0,1,2,3,4,5),hi=(4,))
note(590,'First degree is a lower bound on width before rewriting. At 97 layers and four cells per layer the reduction left 291 dials. Width was still eight. The bound holds for every layer count L ≥ 7 and t ≥ 3.',636)
formula(647,'T(N) ≤ poly(N) · 2^{w}        w ≤ c log₂ N   ⇒   2^{w} ≤ N^{c}',14)
note(703,'N counts bits in normalized DIMACS. The bound includes discovery for this particular recognizer and ordering rule. An unrestricted search for the best order carries its own cost.',739)
end()

header(6,'The full archive','Which cases actually fit?',
       'We used a fixed cap of the integer part of log₂ N, allowing 12 to 14 neighbors on this archive. A fit means a checked substitution and an elimination order exist within that cap.')
table(162,['Archive','Inputs','First pass','All fits','Above cap','Unified'],[
    ['SATLIB','2,000','0','0','2,000','2,000'],
    ['Parity','80','74','80','0','80'],
    ['Mixed','80','7','12','68','80'],
    ['Total','2,160','81','92','2,068','2,160']],
    [100,76,88,78,97,77],26,10.7,right=(1,2,3,4,5),hi=(3,))
note(304,'The 92 fits include 50 SAT and 42 UNSAT results. All used the original variables. Wider tables supplied the gain over Note 15, which solved two at its default private-group cap. Unified has no comparable table restriction.',355)
para(383,'Why 81 became 92','The first pass removed the dial with the fewest neighbors. Alternative orders found ten more fits. An exhaustive check over the final nine small graphs found the last one. That check can take exponential time. It is a diagnostic and is excluded from the polynomial-time claim.',471)
para(489,'Why no other order or strict rewrite fits','For each of the remaining 2,068 formulas we checked that the only allowed retraction is the identity. Graph contractions certified excessive width for 2,060 of them. For eight 24-dial graphs we exhausted all eligible prefixes, merging those that left the same dials. A second implementation checked the results.',582)
box(602,'A method limit is different from a locked door','Of the 2,068 excluded inputs, 1,045 admit a key and 1,023 are impossible. For all 2,000 SATLIB formulas, every permitted order needs at least 20 neighbors. Their chosen limit was 14. A different representation or a different cap changes the question.',103)
end()

header(7,'Practical comparison','Where the tables helped',
       'Seven timed calls per solver and formula, after a warm-up. The table gives median milliseconds on selected examples. Each pair of solver calls ran in randomized order.')
spec=[('linked-69-unsat','Linked · 69','Impossible'),('linked-69-sat','Linked · 69','Solvable'),
      ('cross-89-unsat','Cross-group · 89','Impossible'),('cross-89-sat','Cross-group · 89','Solvable'),
      ('cross-53-unsat','Cross-group · 53','Impossible'),('cross-53-sat','Cross-group · 53','Solvable'),
      ('free-84','Flexible ring · 84','Solvable'),('twist-84','Twisted ring · 84','Impossible')]
table(160,['Example and dials','Ground truth','Unified (ms)','Tables (ms)'],
      [[name,truth,f"{ms(k,'unified'):.3f}",f"{ms(k,'tables'):.3f}"] for k,name,truth in spec],
      [166,131,110,109],24,10.7,right=(2,3),hi=(0,2))
note(391,'Python 3.12.16 and GCC 14.2 on one AMD EPYC 9V74 CPU affinity slot. The comparison includes solving and key production. It excludes compilation, generation, file I/O and external checks. Unified uses compiled C++ with a Python wrapper. The new solver uses Python.',451)
para(477,'Where the time went','The earlier 69- and 89-dial examples have widths four and five in the chosen orders. Their impossible versions force Unified to search through irrelevant choices. The tables combine those choices locally. The paired solvable cases favor Unified. No cell substitution fired on these earlier examples.',565)
para(583,'How the constructed cases behaved','On the 41 regular ring tests, the new method found a valid reduction every time. The earlier block method and unmodified table pass both declined all 41. On 11 controls, reversing a single arrow invalidated the rewrite. The verifier rejected it every time. These are related tests, including signed permutations.',678)
note(687,'Unified was faster on all nine rings timed at 63, 84 and 126 dials. Its current input limit is 128 dials. The 672-dial reduction establishes a structural result and supplies no direct speed comparison.',734)
end()


header(8,'Trying a different rule','Can part of a key do the work?',
       'A partial assignment that satisfies every clause it touches is called an autarky. Delete those clauses, solve the rest and put the assigned bits back. This preserves whether any key exists.')
sub(171,'A small example that defeats the strict rewrite')
small(185,'Take any strict 3-SAT formula H on n dials. Add fresh dials z and w. For each pair i &lt; j add the first two clauses below. For each i add the second two.',238)
formula(244,'(xᵢ ∨ xⱼ ∨ z)  ∧  (¬xᵢ ∨ ¬xⱼ ∨ w)',14)
formula(296,'(xᵢ ∨ ¬z ∨ w)  ∧  (¬xᵢ ∨ z ∨ ¬w)',14)
small(360,'Every pair of dials shares a clause. Any merge creates a repeated variable in a clause, so no strict merge passes. Every elimination order starts with n + 1 neighbors. Yet setting z and w to one satisfies all added clauses. Removing this two-dial assignment recovers H exactly.',439)
sub(456,'Searching for small partial keys')
small(470,'Try each starting literal. Whenever a touched clause still needs a true literal, it has at most two unset dials. Branch on those options. Stop at k assigned dials. The complete search for one such assignment takes polynomial work times 2 to the power k. Repeat until no further step is available.',546)
table(558,['Earlier exclusions','Unchanged','Simplified','New fits'],[
    ['2,068 formulas','1,823','245','0']],[161,121,118,116],26,11,right=(1,2,3),hi=(0,))
box(629,'What happened after the simplification','We used k = ⌊log₂ N⌋ from the original input throughout. For each of the 245 smaller formulas we verified again that no strict retraction could shrink it and that every full-table order still exceeded the cap. The next family defeats every fixed multiple of log₂ N.',100)
end()

header(9,'An exact bound','Half the dials, one simple rule',
       'For any strict 3-SAT formula H on n dials, add n guard dials. A nonempty autarky must now set at least n of the 2n dials. We can still find that entire assignment in polynomial time.')
small(155,'For every ordered pair of different indices i and j, append three clauses. The first two have the same three underlying dials. The last clause connects two guards.',208)
formula(215,'(xᵢ ∨ xⱼ ∨ zⱼ) ∧ (¬xᵢ ∨ ¬xⱼ ∨ zⱼ) ∧ (¬zᵢ ∨ zⱼ ∨ xⱼ)',13)
para(292,'Why the minimum is exactly n','If fewer than n dials are assigned, some pair xⱼ, zⱼ is untouched. Any assigned xᵢ leaves one of the first two clauses touched and unsatisfied. With all x dials unset, a zero guard fails an incoming clause. A one guard fails the last clause into the untouched pair. Conversely, all guards set to one work.',386)
para(405,'How to discover the guards','Each pair xⱼ, zⱼ appears in 2(n − 1) distinct unsigned triples. Every other pair appears in at most n. After pairing, look at each dial when it occurs beside another complete pair. A guard occurs once per other pair with one sign. The ordinary dial occurs twice per other pair. Read the signs, propose the guard values and check all touched clauses.',508)
small(516,'All 48 scrambled tests recovered H. Every pair of dials shares a clause, so strict rewrites alone leave width 2n − 1. On sparse H, both n and 2n − 1 outgrow every fixed multiple of log₂ N.',571)
box(580,'The research question that remains','A long assignment can have a short, discoverable description. The next question is whether a rule can also guarantee enough progress on the remaining formula, including when there is no key. This study establishes no such general bound and leaves P versus NP open.',87)
url(48,696,'Szeider · CNF homomorphisms','https://ac.tuwien.ac.at/files/pub/szeider-2003.pdf',10.1)
url(316,696,'Dechter · Bucket elimination','https://ics.uci.edu/~dechter/publications/r48b.pdf',10.1)
url(48,718,'Gogate & Dechter · Minor bounds','https://arxiv.org/abs/1207.4109',10.1)
url(316,718,'Cook · The P versus NP problem','https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf',10.1)
end()
c.save()
