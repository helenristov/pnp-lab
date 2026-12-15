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
import json
run=records('growth.csv')
arch=records('archive.csv')
mixed=records('mixed.csv')
old=records('prior.csv')
graphs=records('graphs.csv')
times=records('timing.csv')
assert len(run)==40 and len(mixed)==112 and len(old)==257 and len(arch)==2160
assert sum(int(t['pairs']) for t in graphs)==8047912
assert sum(t['status']!='OUTSIDE' for t in arch)==2
assert sum(int(t['optimum'])>=47 for t in arch if t['family']=='SATLIB')==2000
assert sum(r['status']=='UNSAT' for r in mixed)==78
assert all(int(r['fresh'])==1 and int(r['hits'])==4*int(r['b'])**2-1 for r in run if r['cache']=='1')
assert json.loads((root/'data/traces.json').read_text())=={'SAT':514,'UNSAT':357,'tamper_rejected':6}
dest=prepare('LockLab-Repeated-Subproblems.pdf')
c=Canvas(str(dest),pagesize=(612,792),pageCompression=1,invariant=1)
c.setTitle('When the same lock appears 1,024 times | Boolean Lock Lab')
c.setSubject('Discovering and reusing subproblems with at most two shared Boolean variables')
c.setCreator('Boolean Lock Lab / Research note 15')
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
    text(48,39,'BOOLEAN LOCK LAB   /   RESEARCH NOTE 15',9.0,'M',teal)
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



header(1,'Research summary','When the same lock appears 1,024 times',
       'Can a solver find repeated work when the dials have been renamed, their meanings flipped and every clause shuffled? We tested the question on the counterexample from Note 14.')
rect(48,159,516,104,dark,9)
text(65,183,'SCRAMBLED GRID    /    16 ROWS BY 16 COLUMNS',9.2,'M',mint)
num(65,221,'68,640','Boolean dials')
num(229,221,'1,024','seven-dial copies')
num(401,221,'1','fresh local search')
h(299,'What changed')
small(310,'The earlier approach looked for equations that held across all working keys. This time we asked what information one group of dials must send to the rest of the lock. When that connection involves at most two dials, four yes-or-no answers completely describe the interaction.',372)
para(396,'The result for this family','The prototype found the copies from the clauses alone. On the impossible grid it checked all 128 assignments of one seven-dial problem. It proved that the other 1,023 problems were equivalent and reused that answer. Without reuse, the same decomposition checked 131,072 assignments.',478)
para(500,'The mathematical gain','For a specified rule, we can find the smallest sufficient limit on the size of each group in polynomial time. For these grids that limit is exactly seven, even as more copies are added. The proof works on both solvable and impossible inputs.',580)
box(597,'Two limits matter','Comparing tiny copies sometimes costs more time than solving them again. On the 2,160 earlier benchmark inputs, this rule alone handled just two within the chosen logarithmic limit. It leaves P versus NP open.',84)
note(699,'Research draft for review. The companion package includes the proofs, a solver, an independent trace checker and the measured results. No claim of priority is made.',739)
end()

header(2,'Worked example','Four little locks around a loop',
       'Each edge below summarizes a group of private dials. Those dials can interact with the rest of the lock only through the two shared dials at the ends of that edge.')
rect(48,160,516,209,bg,9)
def loop(x,odd):
    y=214
    text(x+96,186,'One mismatch' if odd else 'Two mismatches',12,'SB',teal,'center')
    def edge(x1,y1,x2,y2,neq,vertical=False):
        col='#985119' if neq else teal
        line(x1,y1,x2,y2,col,1.65)
        u=(x1+x2)/2
        v=(y1+y2)/2
        rect(u-15,v-11,30,22,warm if neq else pale,4)
        text(u,v+4,'≠' if neq else '=',14,'D',col,'center')
    edge(x+38,y,x+154,y,True)
    edge(x+154,y,x+154,y+97,False)
    edge(x+38,y+97,x+154,y+97,not odd)
    edge(x+38,y,x+38,y+97,False)
    for a,b,t in [(38,0,'A'),(154,0,'B'),(154,97,'C'),(38,97,'D')]:
        rect(x+a-17,y+b-14,34,28,dark,8)
        text(x+a,y+b+4,t,12,'SB',white,'center')
    text(x+96,350,'No possible setting' if odd else '0110 and 1001 work',10.3,'SB','#874319' if odd else teal,'center')
loop(80,True)
loop(337,False)
line(306,177,306,352,grey,1)
sub(401,'Why the left lock is impossible')
small(414,'The top edge requires A and B to differ. The other three require B = C = D = A. Each edge has two valid settings on its own, yet no setting of all four dials satisfies the loop. On the right, a second mismatch restores consistency. Read the keys in A, B, C, D order.',477)
table(491,['Boundary setting','00','01','10','11'],[
    ['Must agree','yes','no','no','yes'],
    ['Must differ','no','yes','yes','no']],[188,82,82,82,82],lh=25,sz=10.6,hi=(1,))
small(588,'One table row answers a precise question. With these two outside dials fixed, can any setting of the private dials make the group work? A “no” for 00 becomes the binary rule A OR B. A “no” for 11 becomes NOT A OR NOT B.',650)
box(657,'What the solver actually received','Each loop began as a scrambled formula with 1,076 dials and 1,440 three-literal clauses. The left example reduced to eight binary clauses. The proof log is included.',73)
end()

header(3,'Recognition','Recovering the hidden copies',
       'The only input is the formula. We keep the generator, the expected answers and the original names of the dials out of the solver.')
para(171,'1   Collapse private helper dials','If a dial occurs exactly twice with opposite signs, draw an edge between its two clauses. Each value satisfies one end. In a tree of q clauses there are q − 1 edges, so at least one clause needs a true outside literal. That one clause can serve as the root.',257)
rect(48,264,516,90,bg,8)
for i,t in enumerate(['g OR P','Q','R OR h']):
    chip(69+179*i,281,116,t,teal if i==1 else dark)
for x,t in [(216,'u'),(395,'v')]:
    line(x-31,295,x+31,295,teal,1.5)
    text(x,286,t,10.4,'D',teal,'center')
text(306,336,'After elimination      g ∨ P ∨ Q ∨ R ∨ h',13,'D',teal,'center')
small(368,'Point every edge away from the root. Each other clause now receives a satisfying literal. If the component contains a cycle, one spare edge can satisfy the root too. The solver records how to put every eliminated dial back.',430)
para(450,'2   Locate a group and keep its boundary','A surviving group in the grid has two selector dials, one from its row and one from its column. Their raw frequencies identify them. We check the actual neighborhood before using that shortcut. A general graph search handles other layouts.',531)
para(552,'3   Check a proposed match before sharing its answer','The solver compares clause lengths and how often each sign occurs. It then proposes a one-to-one renaming that may flip signs. Reuse requires exact agreement on the full set of clauses. A match transfers an impossibility result or a key, which is checked again.',635)
box(645,'A deliberate trap','The two source formulas have the same 30 unsigned triples and the same signed occurrence counts. One has three keys and the other has none. Swapping two signs was enough to change the answer.',82)
end()

header(4,'Theorem 1','Finding the smallest block limit',
       'After helper elimination, connect dials that appear together. Mark every clause wider than two. We want to remove groups until the unmarked remainder can be solved by 2-SAT.')
para(171,'The precise rule','Remove a connected group U with at most two outside neighbors. Connect those neighbors in the planning graph, even if their actual summary is always true. Erase every mark touched by U. Let λ be the smallest possible largest group size over all successful plans.',253)
formula(261,'λ(F) = min over plans   max_{j} |U_{j}|',15)
para(334,'Why a greedy choice is safe','Suppose A and B are legal groups. After A is removed, the remaining part of B stays connected. The new edge bridges any path that ran through A. It can introduce at most one new neighbor of B.',397)
small(407,'If a new neighbor appears, B must also have lost an old neighbor inside A. If A was wholly inside B, the outside endpoint was already a neighbor. The boundary of the remaining part of B never grows. Removing both groups in either order leaves the same graph.',472)
small(483,'We can therefore move any legal first choice to the front of a successful plan. Repeat this argument at every step. A greedy search that gets stuck proves that the chosen size limit cannot work under these rules.',547)
sub(570,'How to find a group without guessing the layout')
small(582,'Try deleting each possible set of zero, one or two outside dials. Every eligible group appears as a connected component in one of these graphs. There are polynomially many tests. Binary search on the size limit finds λ.',643)
box(650,'Independent check','On all 33,867 labeled graphs with one through six vertices, 8,047,912 pairs of legal moves passed the order test. The accompanying argument covers arbitrary sizes.',78)
end()


header(5,'Theorem 2','A bound independent of the copies',
       'Let H be a source lock with p dials and m clauses. Each cell of a b by b grid has four private copies. Its two selector dials choose which one must work.')
formula(158,'V = 2b + 4b²(p + 2m)          M = 12mb²',14.6)
small(215,'V counts dials and M counts clauses. Each copied clause introduces two helper dials. After the first elimination pass, let d be the size of the largest connected group of surviving source dials. Set d to zero if none survive.',279)
formula(290,'λ(G_{b}(H)) = d ≤ p',18)
para(367,'Upper bound','Every surviving private group touches just its row and column selectors. Removing these groups one by one leaves only binary or shorter constraints on the selectors. Each group has at most d dials.',433)
para(457,'Lower bound','Take a largest private group and its two selectors. The first move touching any of them must remove at least d dials. If it takes a selector, all untouched dials of the group and the other selector are neighbors. If it takes just part of the group, both selectors and an adjacent group member lie outside.',535)
sub(557,'What this changes in the earlier counterexample')
small(571,'On the solvable seven-dial family, every pair of dials can vary on a common background. This blocks global linear and quadratic equations on the original dials. The old rank κ grows with the number of copies. The new bound stays fixed.',632)
formula(640,'κ ≥ 4b²           λ = 7           b = 16    ⇒    κ ≥ 1,024',14.4)
note(699,'The two quantities measure different procedures. In the new procedure each group can have its own choices. A single seven-bit string need not describe the entire lock.',737)
end()

header(6,'Measurements','Fewer checks can take longer',
       'We measured the same solver with verified reuse off and on. Both versions discover and summarize the groups. Only the second looks for matching local problems.')
sub(170,'Impossible grids with a seven-dial source')
r=[]
for b in (1,2,4,8,16):
    pair=[t for t in run if int(t['b'])==b and t['status']=='UNSAT' and int(t['seed'])==150000+100*b]
    a,z=pair
    r.append([str(b),f"{int(a['n']):,}",f"{int(a['blocks']):,}",f"{int(a['local_trials']):,}",f"{int(z['local_trials']):,}"])
table(190,['Side b','Dials','Copies','Trials without reuse','Trials with reuse'],r,
      [64,79,79,158,136],lh=23,sz=10.2,mono=(0,1,2,3,4),right=(0,1,2,3,4),hi=(4,))
small(347,'At b = 16, the 92,160 original clauses led to 4,096 boundary rows. Of these, 3,072 passed immediately. The other 1,024 needed one search and 1,023 verified matches. The solver still processed the entire input.',402)
sub(429,'Median elapsed time per input')
r=[]
for b,k,outcome in [(4,7,'UNSAT'),(4,12,'UNSAT'),(16,7,'UNSAT'),(16,7,'SAT')]:
    chunk=[x for x in times if int(x['b'])==b and int(x['k'])==k and x['status']==outcome]
    assert len(chunk)==12
    off,on=[median(int(x['ns'])/1e6 for x in chunk if int(x['cache'])==m) for m in (0,1)]
    r.append([str(k),f'{4*b*b:,}',outcome,f'{off:,.1f} ms',f'{on:,.1f} ms'])
table(447,['Local bits','Copies','Answer','Without reuse','With reuse'],r,[89,79,88,130,130],
      lh=23,sz=10.2,right=(0,1,3,4),hi=(1,))
small(581,'The twelve-dial example was about 2.9 times faster with reuse. For seven dials the matching work cost more than it saved. The comparison uses different source formulas at different sizes. It cannot establish a universal crossover point.',648)
note(664,'Six paired rounds per input, alternating order after warming each mode. Python 3.12.16 on an AMD EPYC 9V74 host. Timings include the solver call, recognition, matching and any key reconstruction. They exclude generation, file I/O and independent audit. See timing.csv for individual runs.',738)
end()

header(7,'Validation','How far does this generalize?',
       'The fixed cap was the integer part of log₂ N, where N is the bit length of the canonical DIMACS input. An outside result leaves the answer open for this method.')
table(161,['Test group','Inputs','SAT','UNSAT','Outside'],[
    ['Scrambled grids from Note 14','257','256','1','0'],
    ['Mixed grids with deceptive copies','112','34','78','0'],
    ['Seven-dial growth series','20','10','10','0'],
    ['Archived parity','80','1','1','78'],
    ['Archived mixed','80','0','0','80'],
    ['Archived random SATLIB','2,000','0','0','2,000'],
    ['Archived total','2,160','1','1','2,158']
    ],[228,73,65,75,75],lh=24,sz=10.3,right=(1,2,3,4),hi=(6,))
note(365,'The 20 growth runs include two scrambled versions of each size and outcome, each tested with and without reuse. They count once here. The archived total covers only the final three families.',411)
para(435,'Why it rarely worked on the earlier benchmark','The random formulas have 50 dials and a budget of 14. The exact block limit was 48 for 1,992 formulas and 47 for the other eight. The prior Unified solver handled all 2,160 inputs with additional techniques. This experiment isolates one rule.',517)
para(538,'How we checked the result','On 2,660 tiny formulas the prototype agreed with exhaustive truth tables. Two separate implementations agreed on the optimum in 5,320 tests, with and without the initial elimination. The case sets overlap and serve different checks.',619)
box(632,'Evidence that can be replayed','A separate checker reconstructed the projection by resolution and verified 871 decision traces, including 357 impossibility results. It rejected six deliberately corrupted logs. The ZIP includes a complete example and the checker.',88)
end()

header(8,'Limits and sources','Why three shared dials matter',
       'With q groups and a largest group of k private dials, each table has at most four rows. This gives a bound on the whole search, even if no repeated group is recognized.')
formula(156,'trials ≤ 4q · 2^{k}         k ≤ c log₂ N   ⇒   trials ≤ 4q · N^{c}',14.4)
small(213,'Discovery and all remaining work are polynomial under this condition. The number of groups is at most the number of dials. An arbitrary source can still require large groups. Even the easy formula containing all positive triples on n dials has λ = n − 2.',279)
para(301,'The same tiny group can encode arbitrary 3-SAT','Take any three-literal clause with literals a, b, c. Introduce one private bit z for this clause. Project it away after writing the two rules below.',367)
formula(370,'∃z  [(a ∨ b ∨ z) ∧ (¬z ∨ b ∨ c)]    ⇔    a ∨ b ∨ c',14)
small(427,'Every group now has the same form. Even a perfect matcher can reuse its table everywhere and still recover the entire starting problem. Recognizing repeated work alone cannot guarantee an efficient way to combine all the tables.',489)
box(498,'Next test','For groups with more shared dials, test whether their exact table can be expressed entirely by binary clauses. Keep the first setting where a proposed summary fails. Those failures show what richer reasoning would have to handle.',86)
links=re.findall(r'^\d+\. .*?\]\((https?://[^)]+)\)',(root/'PROOFS.md').read_text(),flags=re.M)
assert len(links)==7
sub(610,'Selected references')
labels=['1   Kullmann & Zhao · Singular elimination','2   Dechter · Bucket elimination','3   Aspvall et al. · 2-SAT','4   van Bremen et al. · Symmetric caching','5   Rose et al. · Graph elimination','6   Cook · P versus NP','7   Ganian et al. · Structural methods']
for i,(t,link) in enumerate(zip(labels,links)):
    url(48+266*(i//4),633+21*(i%4),t,link,10.1)
url(314,696,'Earlier LockLab experiments','https://github.com/helenristov/pnp-lab/tree/a0ae5e7474a4bf48d20ac6577c2b7d2af68aa306',10.1)
note(714,'Full citations and proofs are in PROOFS.md. This study leaves the general P versus NP question open.',740)
end()
c.save()
print(dest)
