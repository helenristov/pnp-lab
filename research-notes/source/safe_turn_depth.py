"""Regenerate the illustrated note with ReportLab and the specified open fonts."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from typeset import prepare

dest = prepare("Safe-Turn-Depth.pdf")
c=Canvas(str(dest),pagesize=(612,792),pageCompression=1,invariant=1)
c.setTitle('How deep is a safe turn? | Boolean Lock Lab')
c.setSubject('One-dial safety, branch depth, and global parity in Boolean locks')
c.setCreator('Boolean Lock Lab / Research note 12')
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
    if pos<36 or pos+sw>576:print('bounds',pg,s,pos,sw)
    fn={'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[mode]
    fn(x,792-y,s)
def p(x,y,txt,w=516,sz=11.5,lead=16,col=ink,limit=None):
    style=ParagraphStyle('z',fontName='S',fontSize=sz,leading=lead,textColor=HexColor(col),splitLongWords=False)
    obj=Paragraph(txt,style)
    _,h=obj.wrap(w,900)
    obj.drawOn(c,x,792-y-h)
    if limit and y+h>limit:print('check overflow',pg,txt[:40],y+h,limit)
    return y+h
def header(n,sect,title,desc):
    global pg
    pg=n
    c.bookmarkPage('p'+str(n));c.addOutlineEntry(title,'p'+str(n))
    text(48,39,'BOOLEAN LOCK LAB   /   RESEARCH NOTE 12',9.0,'M',teal)
    text(564,39,sect.upper(),9,'M',slate,'right');line(48,51,564,51)
    text(47,92,title,25 if len(title)<34 else 23,'LB')
    p(48,107,desc,516,12.3,17.3,slate,149)
    line(48,747,564,747)
    text(48,767,'14 DEC 2026    /     EXPLORATORY STUDY     /     PREPARED WITH CHATGPT',8,'M',slate)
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
            if pdfmetrics.stringWidth(s,font,sz)>w-17:print('check width',pg,s)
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
def bits(x,y,s,changes=()):
    for j,ch in enumerate(s):
        active=j in changes
        rect(x+32*j,y,27,27,amber if active else '#29505A',4)
        text(x+32*j+13.5,y+18.5,ch,13,'M',ink if active else white,'center')


def formula(y,content,sz=13.3,bar=True):
    if bar:rect(48,y,516,45,bg,7)
    style=ParagraphStyle('formula',fontName='D',fontSize=sz,leading=sz+6,alignment=1,textColor=HexColor(teal))
    obj=Paragraph(content,style)
    _,height=obj.wrap(516,50)
    assert height<28
    obj.drawOn(c,48,792-y-22.5-height/2)
def dot(x,y,r,color):
    fill(color)
    c.circle(x,792-y,r,stroke=0,fill=1)
def curve(x1,y1,x2,y2,y3,col,width=2):
    c.setLineWidth(width);c.setStrokeColor(HexColor(col))
    c.bezier(x1,792-y1,x1+18,792-y3,x2-18,792-y3,x2,792-y2)
def form(s):return '<font name="D">'+s+'</font>'

header(1,'Result','How deep is a safe turn?',
       'How many times must a solver try a dial both ways to prove that a turn is safe? For the proof rules in Note 11, the worst case grows linearly with the number of dials.')
rect(48,155,516,118,ink,9)
text(65,177,'WORST CASE   /   EVEN WITH THE BEST CHOICE OF DIALS',9.1,'M',mint)
text(65,220,'D*(n) = Θ(n)',25,'D',white)
p(280,194,'Some families need a constant fraction of n splits along a path. No proof ever needs more than n − 3 for a single threatened clause.',265,11.0,14.4,white,257)
text(65,253,'Strict 3-SAT  •  one-dial repairs  •  binary splits and forced moves only',10.1,'S',mint)
h(305,'What counts as depth?')
small(316,'A <b>genuine one-dial repair</b> sets one dial to a chosen value. Every working key must still work after the change, and both dial settings must occur among the original keys. The search must establish safety from the clauses.',372)
small(375,'If a clause could break, assume both other ways to satisfy it fail. Whenever only one option remains in a clause, take it for free. Otherwise try an unset dial both ways. The <b>depth</b> counts the most splits on any path to a contradiction.',429)
h(455,'One 50-dial lock, three ways to prove the same turn')
table(470,['Method','Longest path','Proof nodes','What it uses'],[
    ['Note 11 score','16 splits','131,071','Clause counts for every dial'],
    ['Balanced split','5 splits','63','Where the chain separates'],
    ['Parity elimination','0 splits','—','A sum of 32 equations']],
    [135,97,94,190],lh=27,sz=10.6,right=(1,2),hi=(1,))
note(586,'Counts cover one proof for one target. The third method uses a different inference rule. Zero splits still require reading clauses, combining equations and checking the result.',627)
box(638,'What the bound rules out', 'No fixed or logarithmic split limit can certify a genuine turn on every eligible lock using these rules. Stronger reasoning can bypass this family. The result leaves P versus NP open.',87)
end()

header(2,'Experiment','Revisiting the five missed locks',
       'Note 11 missed five eligible locks at depth nine. On every one, a different choice of dial made a proof fit under the same cap. Finding the proof took extra work.')
sub(170,'Change one decision in the search')
small(180,'Rank unset dials as in Note 11. Try the highest-ranked dial. If the attempt runs out of depth, retry the second-ranked dial at that node. Keep a proof only when both children close. A working counterexample ends that test immediately.',233)
table(244,['Earlier lock','Note 11 depth','Retry depth','Example of a verified turn'],[
    ['holdout-090','11','9','Set dial 54 to 1'],
    ['larger-025','10','9','Set dial 15 to 1'],
    ['larger-041','10','9','Set dial 30 to 0'],
    ['larger-042','10','9','Set dial 51 to 0'],
    ['larger-065','11','9','Set dial 28 to 0']],
    [120,105,95,196],lh=22,sz=10.4,mono=(0,),right=(1,2))
note(387,'Each depth is the smallest returned by that policy among genuine turns on the lock. A shorter proof could exist. These five cases informed the retry rule.',422)
h(449,'A separate test on 100 new locks')
small(459,'Each had 80 dials and 320 random clauses. A separate audit found 89 solvable locks, all 89 with a genuine turn. The other 11 were impossible. Both policies scanned all 160 signed targets per lock, including the impossible locks.',511)
table(519,['Policy','Eligible locks reached','Node visits','Dials scored'],[
    ['Original, cap 9','86 of 89','1,316,105','43,503,797'],
    ['Retry, cap 9','89 of 89','8,935,331','214,260,891'],
    ['Original, cap 10*','88 of 89','1,829,705','58,732,713'],
    ['Original, cap 11*','89 of 89','2,176,036','68,782,804']],
    [130,154,112,120],lh=23,sz=10.3,right=(1,2,3),hi=(1,))
note(645,'* Added after the planned depth-nine comparison. Retrying recovered three more cases with 6.79 times as many node visits. Raising the original cap to 11 achieved the same coverage with fewer visits in this sample. These totals include failed attempts and exclude the audit. We did not time the solvers.',733)
end()

header(3,'Construction','A lock with a hidden rule',
       'Imagine two end dials, s and t, linked through a chain. The lock allows many working keys. Every one has opposite end settings, however the middle dials are set in that key.')
rect(48,157,516,152,ink,9)
text(64,179,'THREE BLOCKS   /   11 DIALS   /   26 CLAUSES',9.4,'M',mint)
for x in (120,272,424):
    line(x-42,229,x,229,mint,1.6)
    line(x+68,229,x+110,229,mint,1.6)
    curve(x,229,x+68,229,194,mint,1.9)
    curve(x,229,x+68,229,264,amber,1.9)
for i,x in enumerate([120,188,272,340,424,492]):
    dot(x,229,11,white)
    text(x,233,'1' if i==0 else '0',11,'M',ink,'center')
for i,x in enumerate((154,306,458),1):
    text(x,198,'x'+str(i),10.2,'M',mint,'center')
    text(x,270,'y'+str(i),10.2,'M',amber,'center')
for s,x in [('s',73),('z1',230),('z2',382),('t',539)]:
    text(x,221,s,11.3,'M',white,'center')
text(64,294,'Each line is a dial. Each circle gives the required parity of its three incident dials.',10.3,'S',white)
h(339,'Read one block, then add the blocks')
small(349,'XOR adds bits modulo two. Two equal bits cancel. In block i the same two inside dials, x and y, occur in two equations. Let the incoming and outgoing dials be L and R.',392)
mathbar(398,'L ⊕ x ⊕ y = cᵢ             x ⊕ y ⊕ R = 0             L ⊕ R = cᵢ',13.6)
small(457,'Only the first block has c = 1. Each later block has c = 0. The first therefore reverses its input. Every other block passes it through. Summing over the chain leaves '+form('s ⊕ t = 1')+'. Each three-dial equation uses four clauses, one for each forbidden pattern.',511)
sub(536,'The extra dial u can turn either way')
small(546,'Add two ordinary clauses. Turning u on could break the first one. Turning u off could break the second. The end dials protect both clauses because one is on and one is off.',587)
eq(604,'(s ∨ t ∨ ¬u)                  (¬s ∨ ¬t ∨ u)',15,teal)
box(630,'Why there is no easier target', 'A chain with k blocks has n = 3k + 2 dials. Choose s, one internal bit per block and u freely. This gives 2<super>k + 2</super> working keys. Every dial varies. Changing any single dial other than u breaks a parity equation. Both choices for u work.',98)
end()

header(4,'Exact bounds','Why the first split matters',
       'To prove that u can be set to 1, suppose u, s and t are all 0. To prove the reverse turn, suppose they are all 1. In either test the chain must reconcile equal ends.')
sub(167,'The Note 11 scorer peels off one block at a time')
small(178,'For an unset dial, count positive and negative occurrences in the remaining binary clauses (B) and ternary clauses (T). The rule ranks all unset dials by the product below.',222)
eq(237,'score = (1 + 4B⁺ + T⁺)(1 + 4B⁻ + T⁻)',13.8,teal)
small(253,'A parity row contributes two occurrences per sign before restriction and one per sign in binary clauses after fixing an endpoint. An end pair scores 49 and an interior dial scores 25. The final pair scores 81. Splitting an end bit forces its partner and carries the boundary forward. Both branches repeat this until the last pair conflicts.',330)
formula(333,'D<sub>lab</sub> = k = (n − 2)/3 &#160;&#160;&#160; • &#160;&#160;&#160; proof nodes = 2<super>k + 1</super> − 1')
sub(405,'A middle split leaves one inconsistent half')
small(415,'Choose the connector between the middle blocks. For one value the left half has the wrong parity. For the other value the right half does. Recurse only on the inconsistent half. A single block needs one last split. The two subtrees together have exactly 2k leaves, by induction.',473)
formula(478,'D<sub>min</sub> = 1 + ⌈log₂ k⌉ &#160;&#160;&#160; • &#160;&#160;&#160; proof nodes = 4k − 1')
sub(550,'Why a shorter tree cannot work')
small(560,'View equations as vertices and unfixed shared dials as edges. An inconsistent connected part with cycle rank r = edges − vertices + 1 needs at least max(1, 2r) conflict leaves. Induct on the remaining edges. Forced leaf removals preserve r. Deleting a non-bridge leaves two inconsistent children of rank r − 1. Their leaf bounds sum to at least 2r.',640)
small(638,'A bridge splits the graph into ranks that sum to r. The two answers put the inconsistency on opposite sides. Their bounds again sum to at least 2r. Consistent components can follow fixed solutions. The chain starts at rank k, so depth must reach '+form('⌈log₂(2k)⌉')+'.',716)
end()

header(5,'Positive result','How to find a shallow proof',
       'A useful question about the wiring is whether setting a few dials can separate the remaining clauses into independent groups, each at most half the original size.')
sub(166,'A sufficient condition for logarithmic depth')
small(177,'Join two dials if they share an open clause. Suppose every induced subgraph on r remaining dials has a set of at most b dials whose removal leaves no component larger than half of r. Such a set is called a balanced separator.',231)
small(236,'Try every setting of the separator, using at most b splits on a path. Components then share no variables. If the whole test is impossible, at least one component must be impossible. Find one by checking the components independently and keep its proof.',292)
mathbar(300,'D(r) ≤ b + D(⌊r/2⌋)      ⇒      D(r) ≤ b ⌈log₂(r + 1)⌉',13.1)
small(358,'Here D(0) = 0. For fixed b we can enumerate candidate separators in polynomial time. At each level the sum of component sizes across all branches grows by a factor of at most 2<super>b</super>. There are logarithmically many levels. This gives polynomial discovery work under the stated condition.',431)
h(457,'Finding a useful split directly from the clauses')
small(467,'For a supplied target, the prototype tests each possible split dial and minimizes the largest connected part left after its removal. It solves separated parts independently. It uses no block labels or parity hints. All 72 checks, including relabeled chains, attained the exact optimum.',520)
table(529,['Dials','Blocks','Note 11 depth','Best depth','Best nodes'],[
    ['14','4','4','3','15'],['26','8','8','4','31'],['50','16','16','5','63'],['98','32','32*','6','127']],
    [76,78,140,112,110],lh=21,sz=10.2,right=(0,1,2,3,4),hi=(2,))
note(648,'* The 98-dial baseline is calculated from the formula. The balanced proof was executed. On the original 50-dial chain the solver made 191 recursive calls to find the 63-node proof for u = 1. Some calls explored consistent parts. The general b-dial argument above is separate from this one-dial heuristic.',729)
end()

header(6,'Lower bound','When every split policy struggles',
       'Keep the same two end dials and the same target. Rewire the interior until any large piece has many connections to the rest. A single middle dial can no longer separate the lock.')
sub(164,'Build a solvable lock with one genuine target dial')
small(175,'Start with a cycle on v = 2k vertices and add a perfect matching. Parallel edges use distinct dials. Open one cycle edge e into terminals s and t. Put one parity equation at each vertex, with right side 1 at the first vertex and 0 elsewhere. Add the same two clauses for u as on page 3. There are 3k + 2 dials and 8k + 2 clauses.',249)
small(250,'Every internal edge occurs twice, so the sum still gives '+form('s ⊕ t = 1')+'. Choose s, the k matching bits and u. The path determines the other bits. All dials vary, since toggling any cycle in the original graph preserves the equations, toggling both terminals when e belongs to it. Only u can change by itself.',323)
sub(341,'Keep an odd component alive')
small(351,'Under either test, the ends are equal. The remaining equations have odd total parity. Assigning an edge deletes it and updates the two right sides. A connected component is solvable exactly when its total is even. Set off-tree edges freely and solve a spanning tree from its leaves to prove sufficiency.',422)
small(428,'A <b>bridge</b> is an edge whose removal separates a component. At a bridge, keep the answer that makes the larger side odd. The smaller side can be solved consistently. Forced moves peel leaves in the same way. At any other edge of the odd part, keep both branches. Both leave it connected and odd. Let q count these free splits. Outside the odd part, follow a solution.',514)
sub(531,'Count the connections to the outside')
small(541,'Stop when the odd part A first has at most v/2 vertices. It still has at least v/4. If b pieces have been discarded, each has at least two boundary edges in the original cycle graph with its matching. At most b + q + 1 edges cross between parts, counting e. Count both ends of each crossing edge.',618)
mathbar(624,'2b + |δ(A)| ≤ 2(b + q + 1)       ⇒       q ≥ |δ(A)|/2 − 1',13)
note(683,'Here δ(A) comprises the edges with just one endpoint in A. When every such cut has at least v/50 edges, every retained path has at least v/100 − 1 free splits. Each free split retains both branches, forcing exponentially many leaves.',739)
end()

header(7,'Proof detail','Why such graphs exist',
       'A counting argument gives the required wiring for every even v of at least 256. The constants are conservative. The proof is independent of the random SAT samples.')
sub(169,'Count the cuts that could be too small')
small(180,'Fix the cycle. Choose its additional matching uniformly at random. For a set A with v/4 to v/2 vertices to have fewer than v/50 crossing edges, both the cycle and the matching must individually cross at most v/50 times. Write h for binary entropy.',238)
eq(251,'h(p) = −p log₂ p − (1 − p) log₂(1 − p)',13.0,teal)
small(270,'<b>Cycle.</b> The crossing edges and membership of the first vertex determine A. There are at most twice the sum of the binomial coefficients up to v/50, hence at most '+form('2 · 2<super>v h(1/50)</super>')+' candidate sets.',326)
small(328,'<b>Matching.</b> Fix a set of size a. By symmetry use a fixed matching and a uniformly random a-subset. With j split pairs, choose the j pairs, choose one endpoint of each, then put each other pair wholly in or out. Ignoring the size constraint here only increases the count.',398)
small(400,'For each j the last two steps have '+form('2<super>v/2</super>')+' possibilities together. Sum the choices of pairs up to j = v/50, then divide by the number of a-subsets, at least '+form('2<super>v h(1/4)</super> / (v + 1)')+'. A union bound over the cycle candidates gives the failure bound below.',467)
rect(48,473,516,73,bg,7)
eq(498,'c = h(1/4) − h(1/50) − (1 + h(1/25))/2 ≈ 0.04869',12.6,teal)
formula(499,'Pr[any bad cut] ≤ 2(v + 1) · 2<super>−cv</super> &lt; 1 &#160;&#160; for v ≥ 256',12.5,False)
sub(571,'Translate the result back to dials')
small(582,'For n = 3k + 2 the lower bound is (n − 2)/150 − 1. To reach other sizes, add up to two dials tied to s by equality. They vary with s and are forced during either test. The upper bound follows from the three initial settings in each threatened clause.',639)
mathbar(646,'(n − 4)/150 − 1 ≤ D*(n) ≤ n − 3        for n ≥ 386',13.3)
note(703,'D* maximizes over eligible locks, after minimizing over genuine turns and all allowed split policies. The supplement spells out the quantifiers, entropy estimates and padding clauses.',742)
end()

header(8,'Methods and references','A stronger rule and its limits',
       'The same family that forces deep branching has a short algebraic explanation. The trick is to recognize groups of clauses that encode a parity equation.')
sub(166,'Find the relationship without reading a working key')
small(177,'<b>1. Extract equations.</b> Group clauses by their three variable names. Each clause rules out exactly one three-bit word. Four different forbidden words of the same parity leave precisely the four words of the other parity.',232)
small(233,'<b>2. Add equations.</b> Use Gaussian elimination modulo two and record the original rows used. In the constructed locks, every interior variable cancels when all rows are added. The result forbids equal ends. The program tests every target without knowing which dial is u.',291)
small(292,'<b>3. Check the certificate.</b> Recheck the four clauses behind each row, then add the selected rows by cancelling repeated variables. A contradiction under the two failed alternatives protects the threatened clause. Genuine eligibility still needs evidence for both settings.',350)
box(359,'The limit of this shortcut', 'The parity checker certified both turns on 120 shuffled constructions, including locks with 3,074 dials. It found zero complete parity groups in the previous 500 random formulas or the 100 new ones. Other encodings may hide relationships it cannot see.',92)
sub(476,'What remains open')
small(486,'Can we recognize more kinds of global relationships cheaply enough to improve the total work? Even a perfect rule for one-dial repairs leaves solvable locks with no such repair, along with the problem of certifying impossible locks.',546)
label(48,567,'Reproduction and related research')
note(578,'Run python check.py from the accompanying archive. Add --rerun to repeat the search and audit. This exploratory note adapts established ideas about Tseitin contradictions and structural SAT algorithms. It has not been peer reviewed.',629)
url(48,646,'Note 11  /  Baseline solver, audit and proof checker at f68c5d5','https://github.com/helenristov/pnp-lab/tree/f68c5d5b38adae2c586f5a1a007209d237255375/experiments/one-dial',10.2)
url(48,665,'Ben-Sasson & Wigderson (2001)  /  Short Proofs Are Narrow, §4.1','https://people.inf.ethz.ch/emo/SatSem05/Papers/BensassonWidgerson01.pdf#page=8',10.2)
url(48,684,'Itsykson, Riazanov & Smirnov (2022)  /  Tight Bounds for Tseitin Formulas','https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2022.6',10.2)
url(48,703,'Allender et al. (2014)  /  Width-Parameterized SAT and time-space tradeoffs','https://cims.nyu.edu/~regev/toc/articles/v010a012/v010a012.pdf',10.2)
url(48,722,'Soos & Bryant (2023)  /  Proof generation using Gauss-Jordan elimination','https://arxiv.org/abs/2304.04292',10.2)
end()
c.save()
