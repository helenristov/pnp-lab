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
grow=records('growing.csv')
base=records('archive.csv')[:2160]
extra=records('followup.csv')
squares=records('faces.csv')
assert sum(r['status']!='OUTSIDE' for r in base)==102
assert len(extra)==58 and sum(int(r['nodes']) for r in extra)==142654431
assert sum(int(r['pairs']) for r in squares)==307286
assert sum(r['status']!='OUTSIDE' for r in extra)==28
assert len(grow)==50
urlbase='https://github.com/helenristov/pnp-lab/'
pinned=urlbase+'tree/a0ae5e7474a4bf48d20ac6577c2b7d2af68aa306'
dest = prepare("LockLab-Logarithmic-Choices.pdf")
c=Canvas(str(dest),pagesize=(612,792),pageCompression=1,invariant=1)
c.setTitle('How many bits must we branch on? | Boolean Lock Lab')
c.setSubject('An affine projection to 2-SAT, its discovery cost and a family of counterexamples')
c.setCreator('Boolean Lock Lab / Research note 14')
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
    txt=re.sub(r'([ᵢᵏ⊕ʳ∣⌊⌋∧↦∨∃∀])',r'<font name="D">\1</font>',txt)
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
    text(48,39,'BOOLEAN LOCK LAB   /   RESEARCH NOTE 14',9.0,'M',teal)
    text(564,39,sect.upper(),9,'M',slate,'right');line(48,51,564,51)
    text(47,92,title,25 if len(title)<34 else 23,'LB')
    p(48,107,desc,516,12.3,17.3,slate,149)
    line(48,747,564,747)
    text(48,767,'15 DEC 2026    /     EXPLORATORY STUDY     /     PREPARED WITH CHATGPT',8,'M',slate)
    text(564,767,'%02d  /  08'%n,9,'M',teal,'right')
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

def stage(x,y,n,t,w=140):
    rect(x,y,w,66,pale,7)
    text(x+w/2,y+26,n,14,'D',teal,'center')
    text(x+w/2,y+46,t,10,'S',ink,'center')

header(1,'Research summary','How many bits must we branch on?',
       'A solver can leave thousands of dials unset during search if the remaining rules are easy to solve. This note tests a precise version of that idea and proves where it stops working.')
rect(48,164,516,100,dark,9)
text(64,185,'ONE CONSTRUCTED LOCK    /    EXACT COUNTS',9,'M',mint)
num(64,222,'3,102','Boolean dials')
num(226,222,'10','bits to enumerate')
num(386,222,'1,024','binary cases at most')
h(299,'The proposed bound')
small(312,'Let N be the input length in bits. Suppose a deterministic reduction takes polynomial time p(N), leaving r choices of one bit each. Each trial takes polynomial time q(N), including any key reconstruction. The trials together must cover every solvable input and reject every impossible one.',376)
formula(383,'T(N) ≤ p(N) + 2^{r} q(N)       r ≤ c log₂ N    ⇒    2^{r} ≤ N^{c}',14.3)
small(442,'A fixed c on every input would give a polynomial algorithm for 3-SAT. Since 3-SAT is NP-complete [1], that would prove P = NP. Conversely, if P = NP, a polynomial SAT solver could decide the formula at the outset, leaving zero bits. Which specific reductions have such a guarantee?',511)
para(533,'What we can establish','A polynomial procedure finds a set of decisions whose rank is at most three times the best possible for a specified reduction to 2-SAT. That is enough for a polynomial algorithm on a family with logarithmic optimum rank. We also construct a family with a linear rank requirement for this method.',616)
box(627,'What remains open','The restricted method decided 130 of 2,160 archived inputs with a fixed logarithmic budget after an exact follow-up. Its limits leave other reductions open. The work supplies neither a proof of P = NP nor a proof of P ≠ NP.',83)
note(721,'Research draft for review. Proofs, code, certificates and replay instructions accompany this note.',740)
end()

header(2,'Method','A smaller set of decisions',
       'A three-literal clause that touches a fixed dial either passes or becomes a clause of at most two literals. A full collection of such shorter clauses can be solved efficiently.')
sub(172,'One example with three switches')
small(185,'Suppose the clauses prove that switch C is the XOR of A and B. The three switches each occur in a separate clause with two other dials. Assigning A and B determines all three switches.',235)
formula(241,'C = A ⊕ B      (A ∨ x ∨ y)     (B ∨ u ∨ v)     (C ∨ p ∨ q)',13.2)
table(302,['A','B','C','Clauses still to satisfy'],[
    ['0','0','0','(x OR y), (u OR v), (p OR q)'],
    ['0','1','1','(x OR y)'],
    ['1','0','1','(u OR v)'],
    ['1','1','0','(p OR q)']],[52,52,52,360],lh=23,sz=10.6,mono=(0,1,2),hi=(1,))
note(429,'Four settings replace eight. In the second row B and C are on, leaving just one binary clause.',456)
para(483,'Generalizing the example','Extract necessary linear equations Ax = b over the binary field. If they conflict, no key exists. Otherwise Gaussian elimination writes every dial as a constant plus a linear combination of free bits z. The vector vᵢ says which bits control dial i.',561)
formula(566,'x_{i} = d_{i} ⊕ ⟨v_{i}, z⟩       r = dim span { v_{i}  ∣  i ∈ B }',14.5)
small(627,'Choose a set B that touches every triple. Enumerate the r independent linear forms needed to fix B. Each setting leaves a 2-SAT instance. Solve it by an implication graph and verify any key. A real key must appear under its own projected setting. Keeping the original clauses prevents false completions.',704)
note(715,'This is a strong backdoor to 2-CNF, with rank counting the independent bits. See references 2–4.',740)
end()

header(3,'Theorem 1','Finding the choices efficiently',
       'Fix the equations that the procedure extracted. Write κ for the smallest rank of any set of dials that touches every three-literal clause. Stronger rules may reveal more equations.')
para(173,'A polynomial-time construction','Start with the zero subspace W. Scan the triples. If none of a triple’s three vectors is in W, add all three to its span. A covered triple stays covered. At the end, branch on a basis of W and determine every dial whose vector lies in W.',258)
stage(48,269,'L rounds','uncovered triples',144)
stage(233,269,'r dimensions','independent forms',146)
stage(421,269,'2ʳ settings','2-SAT completions',143)
text(213,309,'→',16,'D',teal,'center')
text(400,309,'→',16,'D',teal,'center')
para(364,'Why the approximation is guaranteed','Fix an optimal cover. Every time we add a triple, that cover must contain one of its variables. Its vector lies outside the span of everything added earlier. The L chosen vectors from the optimal cover are therefore independent. Each round adds at most three dimensions.',453)
formula(460,'L ≤ κ ≤ r ≤ 3L ≤ 3κ       ⇒       2^{r} ≤ 2^{3κ}',15.5)
small(519,'If κ ≤ c log₂ N throughout a family, at most N<super>3c</super> trials suffice on every member. Both selecting the cover and solving each trial take polynomial time. The implementation can also choose a smaller valid span from the extracted XOR equations.',582)
para(610,'Can we test a particular budget exactly?','For a cap h, choose one uncovered triple and try adding each of its vectors separately. Some branch is compatible with any feasible cover. Every step increases rank by one. The tree has depth at most h and at most (3<super>h+1</super> − 1)/2 states. A negative answer rules out that rank budget for these vectors.',697)
note(710,'A logarithmic h makes this search polynomial, though the number of visited states can still be large.',740)
end()

header(4,'Constructed family','Many switches, few free choices',
       'For k master bits, make one switch for every nonempty subset of the masters. It reads the parity of that subset. There are L = 2ᵏ − 1 switches.')
para(173,'How to build both outcomes','For each nonsingleton subset, XOR one master with the switch for the rest. Encode that equation using four clauses. Give each switch two private dials and require that the three bits include both values. These L triples share no variables.',259)
small(268,'To require a literal t, take three fresh dials and require each pair to differ whenever t is false. Three bits cannot be pairwise different. The two clauses below implement the condition for a pair u, v.',321)
formula(326,'(t ∨ u ∨ v) ∧ (t ∨ ¬u ∨ ¬v)',14)
small(386,'Require every master to be one. Require the all-master switch either to agree with their parity or to disagree. This gives solvable and impossible instances with known answers.',436)
sub(452,'Why the count is exact for this extraction')
small(464,'The disjoint triples force a cover to touch at least L variables. The k singleton triples use independent coordinates, forcing rank at least k. Taking every switch attains κ = k = log₂(L + 1). The private dials can all be left to 2-SAT.',520)
items=[]
for k in (2,4,6,8,10):
    a=next(x for x in grow if x['k']==str(k) and x['variant']=='0' and x['status']=='UNSAT')
    items.append([str(k),f"{int(a['n']):,}",f"{int(a['nullity']):,}",f"{int(a['pinned']):,}",f"{int(a['attempts']):,}"])
table(528,['Rank k','Dials','Free after algebra','Switches fixed','UNSAT trials'],items,[72,72,137,123,112],
      lh=21,sz=10.5,mono=(0,1,2,3,4),right=(0,1,2,3,4),hi=(4,))
note(668,'All 50 runs at k = 2 through 10 matched the expected answers. The table shows five original impossible cases. The rank is exact for these rules. A method recognizing the forced triangles could do less work.',729)
end()


header(5,'Archived tests','What fits within the bit budget?',
       'We set the cap h to the integer part of log₂ N, with N measured in bits of canonical DIMACS text. This tests the fixed constant c = 1. The prototype stops if it cannot fit the budget.')
def counts(rows):
    solved=sum(t['status']!='OUTSIDE' for t in rows)
    names={t['case'] for t in rows}
    more=sum(t['case'] in names and t['status']!='OUTSIDE' for t in extra)
    return [f'{x:,}' for x in (len(rows),solved,more,len(rows)-solved-more)]
rows=[[s]+counts([t for t in base if t['family']==s]) for s in ('Parity','Mixed','SATLIB')]
rows.append(['Total']+counts(base))
assert rows[-1]==['Total','2,160','102','28','2,030']
table(165,['Family','Inputs','First pass','Extra by exact test','Outside cap'],rows,
      [95,70,101,140,110],lh=26,sz=11,right=(1,2,3,4),hi=(3,))
small(310,'The 130 decisions comprise 73 verified keys and 57 correct impossibility results. Of these 57, algebra found 40 contradictions immediately and binary trials ruled out the other 17. Both solvable and impossible locks occur among the 2,030 outside the cap.',370)
para(387,'Why every random case was outside','Each of the 2,000 SATLIB formulas contains 15 clauses on disjoint sets of dials. The extractor found no equations in any of them. A cover therefore needs at least 15 independent dials, exceeding the 14 allowed. The package lists the 15 triples of dial numbers per formula so this can be checked directly.',471)
para(493,'How much did discovery cost?','We ran the exact threshold test on the 58 remaining structured cases. Finding 28 more covers and ruling out the other 30 took 142,654,431 search states in total. These states measure the work of looking for a cover, separately from the cost of trying its assignments.',570)
box(581,'Why this differs from the Unified scorecard','Unified previously solved all 2,160 inputs using its other rules and fallback search. Here we isolated one reduction and capped it. Even a solvable parity system can exceed this cover budget while remaining easy to solve by linear algebra alone.',85)
note(683,'Separate checks found agreement with brute force on 3,260 tiny inputs. The first pass decided all 100 bridge controls and 22 of 34 stress controls before equality substitution. None are included in the table.',736)
end()

header(6,'Counterexample','A lock that hides another lock',
       'Can stronger equations always bring the rank down? Start with any nonempty strict 3-SAT lock H. We can encode H so that every pair of dials can vary freely whenever a key exists.')
sub(173,'One cell contains four private copies of H')
small(185,'In a grid of b rows and b columns, each row has a selector s and each column a selector t. In each cell, their values select one of its four copies. The other three copies can ignore their own data.',238)
rect(48,246,516,145,bg,8)
for i in range(2):
    for j in range(2):
        active=(i,j)==(0,1)
        x,y=62+88*j,260+61*i
        rect(x,y,80,54,teal if active else white,5)
        text(x+40,y+22,str(i)+str(j),14,'M',white if active else ink,'center')
        text(x+40,y+40,'solve H' if active else 'inactive',10,'SB',white if active else slate,'center')
text(258,273,'Example with selectors 0 and 1',12.2,'SB',ink)
p(258,285,'The copy labeled 01 must solve H. A mismatch in either bit switches off any other copy. Each cell has its own data and helper dials. Selectors are shared along rows and columns.',282,10.9,15,slate,381)
para(423,'How to keep every clause at three literals','For the copy labeled (a, d), let g = s ⊕ a and h = t ⊕ d. For each copied clause P OR Q OR R, introduce two fresh helper bits u and v. Impose these three clauses together.',488)
formula(493,'(g ∨ P ∨ u) ∧ (¬u ∨ Q ∨ v) ∧ (¬v ∨ R ∨ h)',15.6)
small(550,'When all five literals g, P, Q, R and h are false, the first two clauses force u and v to one, violating the third. When g or P holds, set both helpers to zero. When h or R holds, set both to one. When Q holds, set u to one and v to zero.',618)
box(628,'The original question survives','Every working key gives a key to H in an active copy. Conversely, a key to H can fill every copy with suitable helpers. An impossible H therefore produces an impossible grid. The construction works without knowing which outcome holds.',88)
end()

header(7,'Theorem 2','Why even quadratic equations fail',
       'On a solvable grid, choose any two dials. All other dials can be fixed so that 00, 01, 10 and 11 all open the lock. Each pair can use a different background.')
sub(171,'The same background for all four settings')
small(184,'Fill unaffected copies with a key of H. Their helpers can ignore selectors. For two private dials in the same copy, make both guards true. For private dials in different copies, choose a corner label that avoids both. One varying selector leaves the other bank available to guard a private dial.',251)
small(260,'A free helper needs its end clauses protected. Use a fixed guard or make the corresponding data literal true. Set the other helper to satisfy the middle clause, or set Q true if both helpers vary. The full proof handles every combination of selectors, helpers and data.',322)
para(344,'An algebraic consequence','Over the two-element field, suppose a multilinear polynomial of degree at most two is zero on every working key. Sum its evaluations over a square on dials i and j. Every term cancels except the coefficient of their product.',418)
formula(429,'P_{00} ⊕ P_{01} ⊕ P_{10} ⊕ P_{11} = c_{ij} = 0',16)
small(486,'All quadratic coefficients vanish. Comparing adjacent corners eliminates the linear terms. One key then forces a zero constant. The original dials satisfy no nontrivial global equation of degree one or two after reducing x² to x.',548)
para(569,'A linear lower bound for this cover method','Choose one middle clause from each copy. They use disjoint dials. With no affine dependencies, one dimension is needed per copy. For a fixed solvable H, the dial count V grows as b² and the encoded length N grows as b² log b.',640)
formula(649,'κ ≥ 4b² = Θ(V)          κ / log₂ N → ∞',15)
note(706,'The script verified 307,286 pairs across 256 solvable grids with 1,229,144 key checks. The argument covers all grid sizes. The full proof also considers fixing dials and separating the grid.',738)
end()

header(8,'Interpretation and sources','What would close the gap?',
       'The grid rules out a universal logarithmic bound for an affine cover of the original triples. The same grid suggests how a more general approach could get around that limit.')
para(173,'Preserve the answer to one question','If the grid layout is known, keep just one copy of H. A solution of H reconstructs a grid solution, and impossibility transfers as well. For fixed H this removes an arbitrarily large amount of repetition. For arbitrary H, the original SAT problem remains.',254)
para(274,'Why counting all working keys is too strict','A lock of m disjoint positive triples has seven choices per triple. If each short string could decode to only one key and every key had to appear, we would need linearly many bits. Yet setting all dials to one gives an immediate key.',349)
formula(356,'2^{r} ≥ 7^{m}      ⇒      r ≥ m log₂ 7     (all keys required)',13.7)
box(418,'Next experiment for LockLab','Try recovering a repeated subproblem after shuffling variables, flipping signs and reordering clauses. Check each rewrite in both directions. Charge for recognizing the pattern, reconstructing keys and handling all inputs where no pattern is found.',86)
sub(536,'Related work and materials')
links=re.findall(r'^\d+\. .*?\]\((https?://[^)]+)\)',(root/'PROOFS.md').read_text(),flags=re.M)
assert len(links)==8
labels=['1   Cook · P versus NP','2   Aspvall et al. · Linear-time 2-SAT','3   Nishimura et al. · Strong backdoors','4   Meesum et al. · Rank Vertex Cover','5   Gottlob · Minimal constraint networks','6   Ham · Robust satisfiability','7   Mählmann et al. · Recursive backdoors','8   Bulatov & Rafiey · Polynomial ideals']
for i,(s,link) in enumerate(zip(labels,links)):
    url(48+265*(i//4),562+23*(i%4),s,link,10.3)
url(48,668,'LockLab Unified · archived code and inputs',pinned,10.6)
note(687,'The accompanying package includes PROOFS.md with formal arguments, full citations and qualifications. The results are exploratory. They establish no priority claim and leave P versus NP open.',738)
end()
c.save()
print(dest)
