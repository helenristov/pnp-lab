"""Render Note 21 using ReportLab with vector math paths. Run after replay.
Set LOCKLAB_FONTS to a folder containing the three fonts named below if needed."""
from pathlib import Path
import csv
HOME=Path(__file__).resolve().parent
DATA=HOME/"results"
import sys,os
# Set the report date explicitly for reproducible metadata.
os.environ['SOURCE_DATE_EPOCH']='1797357600'
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from matplotlib.textpath import TextPath
from matplotlib.path import Path as MP
import matplotlib as mpl
mpl.rcParams['mathtext.fontset']='stix'
def font(alias,name):
    pool=[Path(os.environ.get('LOCKLAB_FONTS','.')),Path('/usr/share/fonts/truetype/artifacts')]
    src=next((v for p in pool for v in p.rglob(name) if v.is_file()),None)
    if src is None:
        src=Path('/usr/share/fonts/truetype/dejavu')/{'R':'DejaVuSans.ttf','B':'DejaVuSans-Bold.ttf','M':'DejaVuSansMono.ttf'}[alias]
    fm.registerFont(TTFont(alias,str(src)))
font('R','Inter_400Regular.ttf');font('B','Inter_700Bold.ttf');font('M','DMMono_400Regular.ttf')
path=Path(sys.argv[1]) if len(sys.argv)>1 else HOME/'LockLab-Reductions.pdf'
W=612;H=792;L=46;R=W-L;D=R-L
c=canvas.Canvas(str(path),pagesize=(W,H),invariant=1,pageCompression=1)
c.setCreator('Boolean Lock Lab / Note 21')
c.setAuthor('Boolean Lock Lab · Prepared with ChatGPT')
c.setTitle('What survives between groups? | Boolean Lock Lab, Note 21')
c.setSubject('Hidden Boolean constraints, transfer matrices and algebraic repairs')
ink='#132F40';steel='#405B69';muted='#4C6676';sea='#006B66';mint='#DFF3EF';aqua='#48BAAD';line='#CCDCE0';lite='#F1F6F8';white='#FFFFFF';wine='#813B61';blush='#F9EDF3';orange='#BD7031';sand='#FFF2DD'
def col(x):return HexColor(x)
def box(x,y,w,h,bg):
    c.setFillColor(col(bg));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def bar(y,x=L,w=D,color=line,h=.75):box(x,y,w,h,color)
def put(x,y,s,size=10,f='R',color=ink,align='l',maxw=None):
    s=str(s);w=fm.stringWidth(s,f,size)
    if maxw and w>maxw+.1:print('OVERFLOW',pg,y,round(w-maxw,1),s[:60])
    if align=='r':x-=w
    if align=='c':x-=w/2
    c.setFont(f,size);c.setFillColor(col(color));c.drawString(x,H-y,s)
    return w
def para(y,s,size=10.65,lead=15.5,x=L,w=D,color=ink,f='R'):
    for t in simpleSplit(s,f,size,w):
        put(x,y,t,size,f,color,maxw=w);y+=lead
    return y
def head(y,s):put(L,y,s,14.1,'B',ink,maxw=D)
def cap(y,s,x=L,color=sea):put(x,y,s,9.2,'M',color)
def start(n,topic,title,sub):
    global pg
    pg=n;box(0,0,W,6,sea)
    put(L,37,'BOOLEAN LOCK LAB     /     NOTE 21',9.25,'M',sea)
    put(R,37,topic.upper(),9.25,'M',muted,'r')
    bar(50);put(L,87,title,24.6,'B',ink,maxw=D)
    v=para(113,sub,11.6,16.8,color=steel)
    if v>165:print('SUB',pg,v)
    bar(746)
    put(L,766,'15 DEC 2026    /    RESEARCH DRAFT    /    PREPARED WITH CHATGPT',8.35,'M',muted)
    put(R,766,f'{n:02} / 09',9.0,'M',sea,'r')
    c.bookmarkPage('p'+str(n));c.addOutlineEntry(title,'p'+str(n),level=0)
def finish():c.showPage()
def math(s,y,sz=16,x=306,w=D-12,color=ink):
    # Mathematical paths are preserved at any magnification.
    path=TextPath((0,0),'$'+s+'$',size=sz)
    b=path.get_extents();scale=min(1,w/b.width)
    c.saveState();c.translate(x-scale*(b.x0+b.x1)/2,H-y-scale*(b.y0+b.y1)/2);c.scale(scale,scale)
    t=c.beginPath();c.setFillColor(col(color));last=(0,0)
    for v,code in path.iter_segments(curves=True,simplify=False):
        if code==MP.MOVETO:t.moveTo(*v);last=v
        elif code==MP.LINETO:t.lineTo(*v);last=v
        elif code==MP.CURVE3:
            u1,v1,u2,v2=v
            t.curveTo((last[0]+2*u1)/3,(last[1]+2*v1)/3,(u2+2*u1)/3,(v2+2*v1)/3,u2,v2);last=v[2:]
        elif code==MP.CURVE4:t.curveTo(*v);last=v[4:]
        elif code==MP.CLOSEPOLY:t.close()
    c.drawPath(t,stroke=0,fill=1,fillMode=1);c.restoreState()
def eq(y,s,h=46,sz=18):
    box(L,y,D,h,lite);math(s,y+h/2,sz)
def note(y,h,title,s,accent=sea,bg=mint):
    box(L,y,D,h,bg);box(L,y,3,h,accent)
    put(L+14,y+20,title,11.5,'B',accent,maxw=D-26)
    v=para(y+38,s,10.2,14.4,x=L+14,w=D-29)
    if v-11>y+h-2:print('NOTE',pg,y,h,round(v-11-y,1))
def grid(y,widths,labels,rows,row=25,sz=10,left=(0,),hi=()):
    assert sum(widths)==D
    for i,fields in enumerate([labels]+rows):
        ok=i in hi
        bg=ink if not i else mint if ok else lite if i%2==1 else white
        box(L,y,D,row,bg)
        x=L
        for j,(w,s) in enumerate(zip(widths,fields)):
            le=j in left
            put(x+(8 if le else w-8),y+row/2+(3.25 if i else 3),s,sz if i else 8.6,'B' if not i or ok else 'R',white if not i else sea if ok else ink,'l' if le else 'r',w-15)
            x+=w
        y+=row
    bar(y);return y
def dot(x,y,r,color):c.setFillColor(col(color));c.circle(x,H-y,r,fill=1,stroke=0)
def link(x,y,label,url):
    w=put(x,y,label,10.1,'B',sea,maxw=R-x);bar(y+2,x,w,sea,.45);c.linkURL(url,(x,H-y-3,x+w,H-y+10),relative=0,thickness=0)

def p(y,s,end=None,**kw):
    z=para(y,s,**kw)
    if end is not None and z-10>end:print('TEXT',pg,round(z-10,1),end,s[:38])
    return z
def small(y,s):return para(y,s,size=9.35,lead=13.4,color=muted)
def ruleline(x1,y1,x2,y2,cl=steel,w=1.5):
    c.setStrokeColor(col(cl));c.setLineWidth(w);c.line(x1,H-y1,x2,H-y2)
def badge(x,y,w,s,bg=lite,fg=ink):
    box(x,y,w,30,bg);put(x+w/2,y+19,s,10.3,'B',fg,'c',w-10)


def records(name):return list(csv.DictReader((DATA/(name+'.csv')).open()))
lifts=records('lifts')
big=records('guarantees')[-1]
assert (big['tries'],big['pair_tests'],int(big['minimum']))==('128','1017',6**32)
assert len(lifts)==12 and sum(r['outcome']=='SAT' for r in lifts)==9
assert (lifts[-1]['dials'],lifts[-1]['clauses'])==('248832','6635520')
rescue=records('rescue')
fresh=[r for r in rescue if r['phase']=='fresh']
def hits(rows,key):return sum(r[key]=='SAT' for r in rows)
assert (len(fresh),hits(fresh,'final'),hits(fresh,'structural'),hits(fresh,'random_start'))==(120,89,41,0)
assert len(records('transfer'))==90 and len(records('products'))==68
miss=records('misses')
assert [sum(r['reason']==s for r in miss) for s in ('nullity cap','no Boolean point','inconsistent')]==[20,8,3]
def center(x,y,s,sz=10,f='R',color=ink,w=None):put(x,y,s,sz,f,color,'c',w)
def rowstep(y,i,title,txt):
    dot(58,y-4,11,sea);center(58,y-1,str(i),9,'B',white)
    put(80,y,title,11.5,'B',ink);p(y+18,txt,y+63,x=80,w=484,size=10.3,lead=14.5)
def legend(x,y,t,c1):
    dot(x,y-3,4,c1);put(x+10,y,t,9.3,'B',c1)
start(1,'Results   /   research draft','What survives between groups?',
    'Once we know which dials move together, can we find a key without trying every setting of the remaining groups? Two constructed families show when this is possible.')
box(L,158,D,112,ink)
for x,k,t in [(64,'248,832','original dials'),(252,'3,072','recovered groups'),(435,'32','local systems')]:
    put(x,204,k,24,'B',white);put(x,225,t,10.5,'R',mint)
for x in (225,408):put(x,204,'›',24,'B',aqua)
put(64,252,'The expanded key passed every one of the 6,635,520 signed clauses.',10.6,'B',mint)
head(306,'The main finding')
p(329,'For this lock, each local system has two free coordinates. Testing four settings per system yields local options. A small compatibility table then proves which options can be combined freely. This avoids a joint search over 64 bits.',390)
eq(393,r'32\cdot 2^2=128\ \mathrm{local\ trials}\qquad 6^{32}>10^{24}\ \mathrm{certified\ keys}',50,16.7)
p(468,'The 128 trials are one part of the work. Discovering the groups took 113,232 local search nodes. The solver also checked 1,017 pairs of options, applied 32 repairs and verified the full key. The key count is a lower bound.',524)
head(550,'A second result closes a previous gap')
p(574,'The 27-group ring that defeated the previous coloring test has exactly 648 keys. The new method recovered its order and counted them using just 216 possible states per position. It also certified two smaller rings impossible.',624)
note(643,82,'What remains open','On a fresh set of 120 altered block systems, the procedure found 89 keys. It found none on 144 randomized controls. The general logarithmic bound and P versus NP remain open.',wine,blush)
finish()

start(2,'Exact counting   /   rings','The lock with 648 keys',
      'Each remaining rule requires three bits to include both 0 and 1. A column of three dials therefore has six possible settings. In this ring, the longest rule reaches three columns ahead.')
cap(161,'ONE LANE OF THE NINE-COLUMN RING')
box(L,175,D,152,lite)
for x in (104,198,386):
    ruleline(x,215,x,197,sea,1.5)
ruleline(104,197,386,197,sea,1.5)
for j,label in enumerate(['i','i + 1','i + 2','i + 3','next']):
    x=104+j*94
    for i in range(3):
        chosen=(i==0 and j in (0,1,3))
        dot(x,218+25*i,9,sea if chosen else '#C4D8DE')
        center(x,221+25*i,str([[1,0,0],[1,0,0],[0,1,1],[0,1,1],[1,0,0]][j][i]),8.6,'B',white if chosen else ink)
    center(x,297,label,10,'M',steel)
center(306,317,'The highlighted rule reads 1, 1, 0. Its sum is two, so it passes.',9.8,'B',sea)
head(361,'How the method discovers the order')
p(384,'The two dials of a vertical pair have exactly one common neighbor. Horizontal pairs have at least two. This identifies the columns. Matching adjacent columns then reveals how the lanes reconnect. The solver checks the proposed layout against every triple.',447)
eq(451,r'6^3=216\ \mathrm{states},\qquad Z(k,p)=\sum_s (T^k)_{s,P(s)}',49,16.7)
p(522,'A state remembers three columns. The matrix T permits a step only when all new rules pass. The closing permutation P tells us where a walk starting at s must end. Summing the path counts gives the exact number of labeled keys.',580)
grid(581,[158,109,122,131],['Columns / groups','Straight','Swap lanes','Rotate lanes'],[['7 / 21','0','0','294'],['9 / 27','1,926','486','648']],row=25.5,sz=10.7,hi=(2,))
small(681,'The rotated nine-column instance is the one from Note 20. All 90 ring counts agreed with a second implementation. The largest ring tested had 3,072 groups and a 328-digit key count.')
finish()

start(3,'Algebra   /   the first reduction','Which equations can we keep?',
      'For bits, a not-all-equal triple has a sum of one or two. This makes arithmetic modulo three a natural way to describe all remaining constraints.')
eq(151,r'x\in\{0,1\}^g,\qquad Bx=\mathbf{1}+e\ (\mathrm{mod}\ 3),\qquad e\in\{0,1\}^m',52,16.2)
p(226,'Each row of B names three groups. The bit e marks rows with two ones. Finding e is part of the problem. Requiring exactly one true bit in every row already fails on our new block family.',282)
head(305,'Recover 32 smaller systems from the clauses')
rowstep(341,1,'Group neighbors by how often they meet.',
        'Connect groups that share a triple. Keep an edge for block discovery when its endpoints have at least two common neighbors. In this construction that test recovers blocks of 12 groups.')
rowstep(425,2,'Solve the rules touching one or three blocks.',
        'Hold back the two-block rules. The remaining equations separate into 32 systems of 96 groups. Elimination modulo three leaves two free coordinates in each. Each coordinate has to be a bit.')
rowstep(510,3,'Repair the rules that were held back.',
        'Try the four settings of the two free coordinates. Three yield local options. A broken triple can be repaired by a flip that preserves every other rule it touches. The algorithm checks each move.')
note(608,105,'Why the all-one target fails','Each system has two changes to its wiring. One forces the second and third type values equal. The other forces the first and second equal. That would require 3a = 1 modulo three. The contradiction concerns the stricter target. Valid Boolean keys still exist.',wine,blush)
finish()

start(4,'Algebra   /   combining options','The table that avoids a global search',
      'Each component offers three local options. The labels A, B and C explain the construction. The solver works directly with assignments and discovers which pairs are compatible.')
cap(158,'COMPATIBILITY OF TWO NEIGHBORING COMPONENTS')
for i,t in enumerate('ABC'):
    center(142+62*i,194,t,11,'B',steel);center(86,230+43*i,t,11,'B',steel)
    for j in range(3):
        works=(i==1)==(j==1);both=works and i!=1
        box(113+62*j,206+43*i,58,39,sea if both else steel if works else lite)
        center(142+62*j,230+43*i,'yes' if works else '—',11,'B',white if works else muted)
put(329,212,'A and C can mix freely.',11.5,'B',sea)
p(236,'The four teal entries all pass. Option B works only with B. Keep options with at least two partners at every neighbor. Verify the whole surviving table before choosing.',343,x=329,w=229,size=10.2,lead=15)
head(385,'A choice made here cannot spoil the next one')
p(409,'After filtering, each connected component can choose A or C independently. A component without neighbors has at least these same two options. Either choice leaves a single broken triple with three independently checked ways to fix it.',467)
eq(471,r'2\ \mathrm{types}\ \times\ 3\ \mathrm{repairs}=6\ \mathrm{local\ keys}\qquad |K|\geq 6^h',46,16)
p(541,'The proof checker tests each rule on the local assignments it actually sees. For a rule spanning two components, that is at most 36 pairs. These checks certify a whole product of working keys without enumerating it.',599)
note(618,96,'A compact description of many keys','With h = 32, this gives at least 7,958,661,109,946,400,884,391,936 distinct keys. The certificate covers a subset. Additional solutions could exist outside the six choices per component.')
finish()


start(5,'Bounds   /   imperfect connections','When a few links break the pattern',
      'A connection can sometimes be described by a single bit on each side. In the previous table, the bit says whether the component chose B. This gives a way to detect exceptions.')
head(171,'An obstruction involves at most three components')
p(194,'An ordinary table either allows all pairs or matches two classes on the left to two on the right. Each class must be nonempty. Two neighboring tables must also split their shared component into the same classes, up to swapping their names.',253)
for x,labels in [(70,['1','2']),(312,['3','4','5'])]:
    for j in range(len(labels)-1):ruleline(x+68*j,294,x+68*(j+1),294,wine,2)
    for j,s in enumerate(labels):
        dot(x+68*j,294,14,wine if j==1 else steel);center(x+68*j,298,s,10.5,'B',white)
center(131,333,'One incompatible table',9.9,'B',steel)
center(397,333,'Two incompatible partitions',9.9,'B',steel)
p(370,'Collect disjoint obstructions and set their vertices aside. Any successful deletion set must touch each obstruction. If the smallest such set has size τ, this procedure sets aside at most 3τ components.',423)
eq(429,r'T(N)\leq \mathrm{poly}(N)\left(2^a+b^2+b^{3\tau}\right)',51,19)
p(504,'Here a is the largest number of local free bits, b is the maximum number of options per component and N is the input length. Try each setting of the exceptions, then propagate the remaining one-bit relations. Reuse the local lists throughout.',565)
eq(568,r'a=O(\log N),\qquad \tau\log_2\max(2,b)=O(\log N)',46,16.7)
note(634,85,'What the bound guarantees','These conditions give polynomial work for the listed options. To decide the original lock in every case, we would also need to prove that the lists retain a key whenever one exists.',wine,blush)
finish()

start(6,'Proposed proof   /   representation limits','One key versus every continuation',
      'On the same block family, some choices of the connections force a large table if we insist on preserving every possible response to every possible partial assignment.')
head(171,'Why a large table can be unavoidable')
p(196,'Hold some groups fixed. The remaining rules include a graph of conditions of the form “at least one endpoint is 1.” The connections can be arranged so that every balanced division of the components cuts many separate constraints.',256)
box(L,266,D,143,lite)
for i in range(3):
    y=298+37*i
    ruleline(128,y,231,y,steel,1.6)
    for x,txt,color in [(128,'a'+str(i+1),sea),(231,'b'+str(i+1),steel)]:
        dot(x,y,13,color);center(x,y+3,txt,9.5,'M',white)
for yy in range(275,401,8):ruleline(179,yy,179,yy+3,muted,.8)
put(290,297,'Every pair carries a question.',11.2,'B',ink)
p(323,'If a left endpoint is zero, the right one must be one. Changing which left endpoints are zero changes exactly which right assignments still work.',399,x=290,w=249,size=10.4,lead=15.5)
p(437,'Each independent pair doubles the number of distinct sets of acceptable completions. Even linear combinations over a field need at least this many dimensions across that cut.',494)
eq(492,r'\mathrm{rank}\!\left(M^{\otimes t}\right)=2^t,\qquad M_{ab}=[\,a\vee b\,]',47,17.5)
p(562,'The appendix gives a counting argument for the existence of connections with t greater than h divided by 1,024, for sufficiently large h. It applies to any group order and any binary tree whose leaves are the individual group variables.',626)
note(637,83,'Scope of the proposed separation','The lower bound applies to representations of every continuation across a cut. It leaves other algorithms free to find one key, change coordinates or count in a different way. Independent review is needed.',wine,blush)
finish()

start(7,'Experiments   /   changing the wiring','How quickly does the method break?',
      'After developing the solver, I kept the rules fixed for 120 fresh block tests. Each row below includes ten 768-group locks and ten 3,072-group locks with new permutations.')
cap(157,'VERIFIED KEYS FOUND OUT OF 20 AT EACH LEVEL')
legend(60,187,'Structural passes',steel);legend(248,187,'Added by local repair',sea);legend(431,187,'Left open',wine)
for j,k in enumerate([1,4,8,16,32,64]):
    subset=[r for r in fresh if int(r['edits'])==k]
    a=hits(subset,'structural');b=hits(subset,'final')
    y=209+j*37
    put(106,y+15,str(k)+' swap'+('s' if k>1 else ''),9.8,'B',steel,'r')
    for v in range(20):box(126+18.7*v,y,16.5,21,steel if v<a else sea if v<b else wine)
    put(555,y+15,str(b)+' / 20',10.1,'M',ink,'r')
small(447,'Each swap exchanges two occurrences between distinct triples while preserving the degree of every group and pair uniqueness. The input order and group names were shuffled.')
head(503,'Where the extra 48 keys came from')
p(528,'The structural passes found 41 keys. For unresolved cases with local options, the solver chose a starting assignment using neighboring compatibility counts. It then flipped a dial whenever the move reduced the number of broken rules.',586)
p(598,'That descent found another 48 keys. The subsequent bounded search added zero. Starting at a single random assignment with the same descent and radius budget found zero keys on this panel.',650)
small(683,'All 120 inputs had keys verified separately using knowledge of the synthetic construction. These examples measure robustness to changing the wiring. They supply no comparison of solver runtimes.')
finish()

start(8,'Experiments   /   negative results','The first failure comes before search',
      'Every one of the 31 misses on the final block panel lacked a complete starting assignment. Increasing the search radius alone would leave those cases unresolved.')
grid(161,[378,142],['First local failure','Cases'],[['More than 12 free coordinates','20'],['Field solution exists, but no binary point','8'],['Selected equations are inconsistent','3'],['Total without a starting assignment','31']],row=28,sz=10.8,hi=(4,))
head(343,'The controls reverse the comparison')
p(367,'The randomized controls keep four occurrences per variable and at most one occurrence per pair. The 144 systems have between 24 and 120 groups. A separate branching solver returned a checked witness on every one.',421)
grid(437,[238,141,141],['Starting method','Altered blocks','Random controls'],[['Algebra and local repair','89 / 120','0 / 144'],['One random start and local repair','0 / 120','121 / 144']],row=28,sz=10.1)
small(543,'Both local repair procedures use strict descent followed by the same logarithmic radius rule. The algebraic procedure can abstain before obtaining a seed. The panels have different size distributions.')
note(605,114,'The next question','Can we identify a small set of unreliable equations before solving the local systems? The present exception rule operates after options exist. In 20 cases the system already exceeded the local budget, and in 11 others the selected equations admitted no Boolean assignment.')
finish()

start(9,'Methods   /   references','Evidence and reproducibility',
      'The archive includes the original and altered test generators, local proof trees, full witnesses, the proof index, raw results and commands for regenerating the study.')
cap(156,'PANELS OVERLAP   /   DO NOT ADD THE ROWS')
grid(171,[167,353],['Test','Result'],[
    ['12 signed 3-SAT lifts','9 verified keys and 3 certified impossibilities'],
    ['90 ring inputs','All counts matched a second implementation'],
    ['68 block tests','All returned keys, including the 49,152-group test'],
    ['96 development swaps','22 initial hits and 96 after the two corrections'],
    ['132 follow-up swaps','103 structural hits, then 29 more during development'],
    ['120 fresh block tests','89 verified keys and 31 open cases'],
    ['144 random controls','0 algebraic hits and 144 reference witnesses']],row=24,sz=9.65,left=(0,1))
p(389,'All 63 result files regenerated identically after decompressing the logs. Independent code checked the local decision trees and the products of compatible options. This reproduction is separate from independent mathematical review.',445)
cap(470,'SELECTED SOURCES   /   LINKS OPEN THE PAPERS')
for i,(s,url) in enumerate([
    ('Darmann and Döcker · Restricted not-all-equal 3-SAT','https://arxiv.org/pdf/1908.04198'),
    ('Stanley · Enumerative Combinatorics, section 4.7','https://www.ms.uky.edu/~sohum/putnam/enu_comb_stanley.pdf'),
    ('Bulatov and Marx · Global cardinality constraints','https://lmcs.episciences.org/1025/pdf'),
    ('Gaspers and Szeider · Backdoors to Satisfaction','https://arxiv.org/abs/1110.6387'),
    ('Bova and Slivovsky · Compiling structured CNFs to OBDDs','https://arxiv.org/abs/1411.5494')]):
    put(L,494+24*i,'0'+str(i+1),9.1,'M',muted);link(L+28,494+24*i,s,url)
small(622,'See the mathematical appendix for the exact statements, construction, references and scope. The examples are synthetic. The public Unified solver and its benchmark tables are unchanged.')
box(L,670,D,49,mint)
put(L+15,690,'Run the quick check from the extracted folder',10.5,'B',sea)
put(L+15,708,'python -B replay.py --quick',10.0,'M',ink)
finish()
c.save()

