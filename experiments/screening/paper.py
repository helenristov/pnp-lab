"""Render Note 22 using ReportLab with vector math paths. Run after replay.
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
path=Path(sys.argv[1]) if len(sys.argv)>1 else HOME/'LockLab-Screening.pdf'
W=612;H=792;L=46;R=W-L;D=R-L
c=canvas.Canvas(str(path),pagesize=(W,H),invariant=1,pageCompression=1)
c.setCreator('Boolean Lock Lab / Note 22')
c.setAuthor('Boolean Lock Lab · Prepared with ChatGPT')
c.setTitle('Which equations should wait? | Boolean Lock Lab, Note 22')
c.setSubject('Local support, matching and maximum subcubes in structured Boolean locks')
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
    put(L,37,'BOOLEAN LOCK LAB     /     NOTE 22',9.25,'M',sea)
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
def center(x,y,s,sz=10,f='R',color=ink,w=None):put(x,y,s,sz,f,color,'c',w)
def rowstep(y,i,title,txt):
    dot(58,y-4,11,sea);center(58,y-1,str(i),9,'B',white)
    put(80,y,title,11.5,'B',ink);p(y+18,txt,y+63,x=80,w=484,size=10.3,lead=14.5)
def legend(x,y,t,c1):
    dot(x,y-3,4,c1);put(x+10,y,t,9.3,'B',c1)

from collections import Counter
from statistics import median
new=records('new');old=records('prior');stress=records('density')
assert sum(r['answer']=='SAT' for r in new)==120 and sum(r['old']=='SAT' for r in new)==92
assert Counter(r['route'] for r in new)==dict(leaf=41,matching=67,cover=12)
assert sum(int(r['flagged_modified']) for r in new)==4925
assert sum(int(r['flagged_unchanged']) for r in new)==65950
assert (median(int(r['old_max']) for r in new),median(int(r['max_size']) for r in new))==(288,12)
assert Counter(r['route'] for r in old if r['old']=='OPEN')==dict(matching=25,cover=6)
assert len(records('walk'))==sum(int(r['success']) for r in records('walk'))==534
assert sum(r['reason']=='proved over cap' for r in records('packing'))==180
assert (DATA/'free-960.txt').read_text().count('*')==960

start(1,'Findings   /   research draft','Which equations should wait?',
      'A structural test can keep local equations small before elimination. On one family it also reveals exactly how many groups can be left free.')
box(L,159,D,114,ink)
for x,k,t in [(64,'288 to 12','median largest system'),(262,'120 / 120','fresh keys found'),(434,'960','groups left free')]:
    put(x,204,k,23.6,'B',white);put(x,225,t,10.2,'R',mint)
put(64,254,'The first two results concern altered locks. The third is for the clean 3,072-group lock.',10.0,'R',white)
head(309,'The key distinction')
p(333,'Every rule still matters. The algorithm decides which rules should connect variables during elimination and which can be handled later. Waiting avoids a large system of unnecessarily strict equations.',391)
head(420,'A stronger result than finding one key')
p(445,'In the clean example, 2,112 fixed groups suffice. All other 960 groups can take either value independently. Each assignment expands into a complete key. A proposed proof shows why a larger set of independently free groups is impossible in these coordinates.',515)
eq(526,r'D(F_h)=30h,\qquad n=96h,\qquad D(F_{32})=960',53,18)
small(600,'Here h counts eight-block rings, n counts Boolean groups and D is the maximum number of stars in a partial key. The result relies on the specified construction.')
note(642,81,'What the experiments establish','A separate random walk found keys on all 534 test inputs, including every miss by this method. The structural result is about certifying many keys. A polynomial guarantee for general SAT remains open.',wine,blush)
finish()

start(2,'Worked example   /   live data','What does a free group mean?',
      'Each rule needs both a 0 and a 1. The four rows below are all the rules involving group 1 in the archived example. Group IDs start at zero.')
cap(169,'THE SAME GROUP IN FOUR DIFFERENT RULES')
tpl=(DATA/'free-960.txt').read_text().strip()
triples=[tuple(map(int,r.split())) for r in (HOME/'old/weave-32.nae').read_text().splitlines()[1:]]
rows=[t for t in triples if 1 in t];assert len(rows)==4
for i,t in enumerate(rows):
    y=185+i*41
    for j,v in enumerate(t):
        badge(46+j*138,y,129,'G'+str(v)+' = '+('0 or 1' if tpl[v]=='*' else tpl[v]),mint if v==1 else lite,sea if v==1 else ink)
    put(560,y+20,'Pass',10.9,'B',sea,'r')
head(389,'Why every combination works')
p(414,'For the first rule, group 349 supplies a fixed one and group 2,446 a fixed zero. Flipping group 1 cannot break it. The other three rows have the same protection. The checker found a fixed opposite pair in every one of the 4,096 group rules.',483)
eq(494,r'( *,1,0)\ \longrightarrow\ (0,1,0)\quad\mathrm{or}\quad(1,1,0)',46,17)
head(574,'From groups to physical dials')
p(597,'Each recovered group drives 81 signed dials. Moving the group changes its copies and complements together. After that substitution, 3,317,760 original clauses were tautologies and the other 3,317,760 each had a fixed true literal.',657)
note(661,62,'Try it in the companion proof index','Select any of the 960 groups. Flip it or shuffle the whole set and check all 4,096 rules offline.')
finish()

start(3,'Before elimination   /   structure','Which triples belong together?',
      'Connect two variables if they occur together in a triple. Each pair already has the third member as a common neighbor. An additional common neighbor gives one point of support.')
def triangle(x,y,sup):
    box(x-124,y-53,249,150,lite)
    pts=[(x-55,y+46),(x+55,y+46),(x,y-17)]
    extra=[(x,y+70),(x+69,y-22),(x-69,y-22)]
    for i in range(3):
        a=pts[i];b=pts[(i+1)%3]
        if i<sup:
            ruleline(*a,*extra[i],aqua,1.35);ruleline(*b,*extra[i],aqua,1.35)
            dot(*extra[i],5,sea)
        ruleline(*a,*b,sea if i<sup else muted,2.6 if i<sup else 1.05)
    for pt,t in zip(pts,'uvw'):
        dot(*pt,11,ink);center(pt[0],pt[1]+3.7,t,10,'B',white)
triangle(170,224,2);triangle(441,224,1)
center(170,342,'2 supported pairs. Select.',11.2,'B',sea)
center(441,342,'1 supported pair. Defer.',11.2,'B',wine)
head(385,'Apply this rule before building the matrix')
p(410,'Connect a triple only when at least two of its three pairs have extra support. Each resulting component gets a separate local matrix. In the clean family, every internal rule scores three, while a crossing rule scores at most one.',473)
head(501,'How well does it flag edits?')
grid(517,[275,117,128],['Fresh panel','Deferred','Selected'],[['Changed rows','4,925','75'],['Unchanged rows','65,950','236,250']],25,10.4)
p(613,'The screen deferred 98.5% of edited rules. Only 6.95% of the deferred rules were edited. Many unchanged rules connect otherwise separate systems and are useful to hold back.',657)
note(664,60,'Interpretation','The score measures local support. It cannot tell which original equations are wrong.',wine,blush)
finish()

start(4,'Method   /   restricted search','Leave room for later rules',
      'The procedure looks for a sufficient partial assignment. It reports a checked key or leaves the input open.')
rowstep(173,1,'Find a local three-coloring','Solve the homogeneous equations modulo three on selected components. Require three distinct colors in every selected row. Reject monochromatic rows even though they sum to zero.')
rowstep(252,2,'Keep one color flexible','In each colored row, require the other two vertices to have opposite Boolean values. This leaves the third vertex free to participate in later rules. Keep separate bits for disconnected pairs.')
rowstep(331,3,'Extend the key by matching','Contract forced equalities and opposites. Peel rows with a private variable. In a matching, alternating paths can reserve a different variable to satisfy each reachable row.')
rowstep(410,4,'Search only when rules still overlap','In each remaining component, choose variables that meet every triple. Fixing those bits leaves clauses of at most two literals, solvable by 2-SAT. Check the expanded key against the input.')
eq(487,r'T(N)\ \leq\ \mathrm{poly}(N)\left(3^d+2^q\right)',51,19)
p(563,'Here d counts local ternary choices after removing the common shift, q is the largest cover used in one residual component and N is input length. Separate components contribute additive work. Logarithmic d and q give polynomial work for a fixed restriction.',635)
note(644,79,'The proof obligation','A chosen pair can exclude all genuine keys. A general decision procedure must preserve a solution when one exists and certify impossible instances as well.',wine,blush)
finish()

start(5,'Sharp bound   /   clean construction','Exactly 30 free groups per ring',
      'A ring has eight blocks of 12 groups. Each block contains four groups of each type A, B and C. The solver recovers the types from shuffled triples.')
cap(167,'ONE RING   /   EACH COLUMN IS A BLOCK')
for j in range(8):
    x=105+57.8*j
    center(x+21,193,'Block '+str(j),8.2,'M',muted)
    for i in range(3):
        for t in range(4):
            fixed=(i!=1 or j in (5,7) and t==1)
            val=('0' if i==0 else '1' if i==2 or j==5 else '0') if fixed else '*'
            bg=wine if i==1 and fixed else mint if not fixed else lite
            box(x+11*t,202+i*29,10.4,24,bg)
            center(x+11*t+5.2,218+i*29,val,9,'M',white if bg==wine else ink if fixed else sea)
for i,t in enumerate(['A','B','C']):put(57,218+i*29,t,11,'B',ink)
small(309,'A star accepts either value. The two highlighted B entries protect the exceptional pairs at blocks 4–5 and 6–7. Other valid choices give overlapping sets of keys.')
head(367,'Why 30 is achievable')
p(390,'Fix A to zero and C to one. Of the 32 remaining B entries, just two disjoint pairs need attention. One pair needs a one and the other needs a zero. Fix one entry in each, leaving 30 independent choices.',454)
head(480,'Why 31 fails')
p(503,'A block can have at most four stars. Reaching 31 requires seven full blocks and at most one missing star. The linking rules then force a common starred type. Each possible type needs at least two repairs. The appendix gives the proof and a finite cross-check.',569)
eq(583,r'\left|\mathcal{K}_{\rm product}\right|=(2\cdot2^{28}\cdot3^2)^h=2^{29h}3^{2h}',47,17)
note(642,80,'The larger family of keys','Each of the two pairs has three allowed settings. Each ring can be complemented. For 32 rings this certifies about 7.79 × 10³⁰⁹ keys. Other keys may exist.')
finish()


start(6,'Proof argument   /   altered blocks','How far can a change spread?',
      'Suppose k exchanges swap one occurrence in each of two triples, preserving pair uniqueness and using each row at most once. The following bounds apply to this specific family.')
head(174,'A bound before elimination')
p(198,'The 2k edited rows collectively touch at most 6k variables. Each has four occurrences. After counting the edited rows themselves, at most 18k other rows can touch these variables. Everything farther away retains its support score.',268)
eq(274,r'\#\,\mathrm{row\ selections\ that\ can\ change}\ \leq\ 20k',46,16)
p(347,'At most 6k blocks contain edited vertices. An affected unchanged row can add at most two other blocks. Thus every newly merged system lies in at most 42k blocks of 12 variables each. All untouched systems stay at size 12.',409)
eq(425,r'\mathrm{largest\ selected\ system}\ \leq\ \max(12,504k)',48,17)
head(510,'What this means for the logarithmic goal')
p(535,'The first flexible-color choice protects rows away from these blocks and their neighbors. The appendix bounds the remaining cover by a constant times k. With a logarithmic number of edits, solving this particular restriction is polynomial even without the cover cutoff.',601)
eq(610,r'k=O(\log N)\quad\Longrightarrow\quad\mathrm{poly}(N)\,2^{O(k)}=\mathrm{poly}(N)',46,15.9)
note(665,60,'Conditional conclusion','The argument bounds work inside the first restriction. It does not prove that a key survives it.',wine,blush)
finish()

start(7,'Experiments   /   fresh data','What improved on fresh inputs?',
      'The 31 prior misses informed the design. The rules were then frozen for 120 new formulas with 768 or 3,072 variables. Each level contains ten inputs of each size.')
cap(167,'VERIFIED KEYS OUT OF 20 AT EACH LEVEL')
legend(56,191,'Note 21',steel);legend(186,191,'Note 22',sea)
for j,k in enumerate((1,4,8,16,32,64)):
    rows=[r for r in new if int(r['edits'])==k]
    a,b=[sum(r[key]=='SAT' for r in rows) for key in ('old','answer')]
    y=208+34*j
    put(113,y+15,str(k)+' swap'+('s' if k!=1 else ''),9.7,'B',steel,'r')
    for z,count,color in [(0,a,steel),(1,b,sea)]:
        box(133,y+z*11,338,8,lite);box(133,y+z*11,338*count/20,8,color)
    put(557,y+14,f'{a} vs {b}',10.3,'M',ink,'r')
head(445,'Which choices mattered?')
y=grid(460,[381,139],['On the same 120 formulas','Keys found'],[
    ['Shuffle the scores, keeping the selection count','0'],
    ['Use the old row selection with the new solver','60'],
    ['Full previous solver','92'],
    ['Require all three pairs to have support','111'],
    ['New algorithm with just the first pass','119'],
    ['Full new algorithm','120']],23,10.15,hi=(6,))
p(650,'Of the 120 fresh keys, leaf removal finished 41 and matching finished 67. Twelve needed a final cover, with at most 11 bits in one component. A separate randomized walk found all 120 keys too. These comparisons measure coverage without timing the solvers.',720)
finish()

start(8,'Limits   /   disjoint triples','Why the harder cases stayed open',
      'A separate test changed a fixed fraction of rows while preserving a known key. The solver never received that key. Each level used 30 locks across three sizes.')
grid(156,[158,95,95,85,87],['Rows changed','Note 21','Note 22','Walk','Cover q'],[
    ['3.125%','13 / 30','30 / 30','30 / 30','0–9'],
    ['6.25%','5 / 30','30 / 30','30 / 30','0–10'],
    ['12.5%','1 / 30','30 / 30','30 / 30','0–10'],
    ['25%','0 / 30','0 / 30','30 / 30','46–454']],25,10.1)
head(320,'A lower bound on the cover itself')
p(344,'Disjoint triples have no variables in common. A selection that touches every one must include a different variable for each triple. We found such sets inside a single component for every attempted map on the 30 hardest locks.',412)
for q in range(4):
    x=104+133*q
    for dx,dy,dx2,dy2 in [(-26,24,0,-15),(0,-15,26,24),(26,24,-26,24)]:
        ruleline(x+dx,439+dy,x+dx2,439+dy2,muted,1.3)
    for dx,dy in [(-26,24),(26,24),(0,-15)]:dot(x+dx,439+dy,7,sea if dx==0 else steel)
center(306,490,'Four disjoint triples require at least four selected variables.',10.3,'B',sea)
grid(508,[160,127,233],['Groups','Bit budget','Smallest proved requirement'],[
    ['768','16','32'],['3,072','18','127'],['6,144','19','283']],24,10.2)
small(624,'Each minimum covers 60 attempts, with six maps for each of ten inputs. All 180 lower bounds exceed the corresponding budget. The sample does not locate a universal threshold.')
note(667,58,'Scope','A better cover alone cannot close these cases under the cap. A different representation may.',wine,blush)
finish()

start(9,'Evidence   /   further reading','What remains to prove?',
      'All test panels below contain satisfiable synthetic locks. The two earlier panels were reused. A separate randomized walk found one verified key in every case.')
grid(159,[246,91,92,91],['Verified keys','Note 21','Note 22','Walk'],[
    ['Prior altered blocks','89 / 120','120 / 120','120 / 120'],
    ['Fresh altered blocks','92 / 120','120 / 120','120 / 120'],
    ['Fixed fraction of rows changed','19 / 120','90 / 120','120 / 120'],
    ['Earlier randomized controls','0 / 144','17 / 144','144 / 144'],
    ['Larger randomized controls','0 / 30','0 / 30','30 / 30']],23.5,10.15)
head(331,'A clear limit on this particular method')
p(355,'The appendix constructs arbitrarily large solvable locks in which every score is zero. The solver then needs a cover at least one third as large as the group count. A simple assignment works immediately once the three hidden classes are known.',416)
p(434,'The next question is whether we can change the local pair choices when the remaining rules become dense, while retaining a key whenever one exists. A universal proof would also have to settle impossible inputs efficiently.',494)
cap(522,'SELECTED REFERENCES   /   FULL LIST IN THE PROOF INDEX')
for j,(name,url) in enumerate([
 ('Darmann and Döcker · Hardness of restricted NAE-3-SAT','https://arxiv.org/pdf/1908.04198'),
 ('Radicchi et al. · Triangle support in networks','https://arxiv.org/pdf/cond-mat/0309488'),
 ('Frank, Király and Kriesell · Hyperforests and matching','https://egres.elte.hu/tr/egres-01-02.pdf'),
 ('Kane and Watanabe · Short implicants','https://eccc.weizmann.ac.il/report/2013/176/'),
 ('Selman, Kautz and Cohen · Randomized local search','https://cdn.aaai.org/AAAI/1994/AAAI94-051.pdf')]):
    link(46,545+20*j,name,url)
note(646,78,'Reproduction and review','All 26 research outputs matched on regeneration after decompression. Run python -B replay.py --quick from the extracted folder for a short check. The new proofs await independent review.')
finish()
c.save()

