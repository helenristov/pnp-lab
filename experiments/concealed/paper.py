"""Render Note 20 using ReportLab with vector math paths. Run after replay.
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
path=Path(sys.argv[1]) if len(sys.argv)>1 else HOME/'LockLab-Concealed.pdf'
W=612;H=792;L=46;R=W-L;D=R-L
c=canvas.Canvas(str(path),pagesize=(W,H),invariant=1,pageCompression=1)
c.setCreator('Boolean Lock Lab / Note 20')
c.setAuthor('Boolean Lock Lab · Prepared with ChatGPT')
c.setTitle('Finding hidden groups of dials | Boolean Lock Lab, Note 20')
c.setSubject('Signed equivalence, hidden choices and the cost of solving the remaining groups')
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
    put(L,37,'BOOLEAN LOCK LAB     /     NOTE 20',9.25,'M',sea)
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

def check_numbers():
    rows=list(csv.DictReader((DATA/'runs.csv').open()))
    r=list(csv.DictReader((DATA/'residual.csv').open()))
    assert len(rows)==64 and sum(t['result']=='SAT' for t in rows)==51
    assert {t['keys'] for t in rows if t['n']=='209952'}=={'64','0',str(1<<64)}
    assert sum(int(t['open_patches']) for t in rows)==1282
    assert [int(t['independent_count']) for t in r]==[0,90,13470,648]
    return rows
rows=check_numbers()
palette=[sea,'#296891',wine,orange,'#80659C','#418B8D']
def spread(y,nums):
    total=sum(nums);cur=L
    for j,v in enumerate(nums):
        w=D*v/total
        box(cur,y,w-1,24,palette[j]);cur+=w
    for j,v in enumerate(nums):
        x=L+87*j
        dot(x+4,y+43,3.1,palette[j]);put(x+13,y+46.6,f'{v:,}',10.3,'B',ink)
def step(y,j,title,s):
    dot(L+12,y+2,11,sea)
    put(L+12,y+5.6,str(j),10,'B',white,'c')
    put(L+34,y+5,title,12.1,'B',ink)
    return p(y+23,s,x=L+34,w=D-36,size=10.36,lead=14.9)
def ref(y,n,label,url,s):
    put(L,y,f'{n:02}',9.6,'M',muted)
    link(L+29,y,label,url)
    p(y+16,s,x=L+29,w=D-29,size=9.5,lead=13.15,color=steel)

start(1,'Findings   /   research draft','Finding hidden groups of dials',
      'Can we recover which dials move together after every dial has the same frequency and the same number of positive and negative appearances?')
box(L,155,D,139,ink)
put(L+17,179,'LARGEST CONSTRUCTED LOCK      /      5,598,720 CLAUSES',9.2,'M','#A9E4DB')
for i,(num,lab) in enumerate([('209,952','Boolean dials'),('6','independent bits'),('64','valid keys')]):
    x=L+17+[0,201,370][i]
    put(x,220,num,28,'B',white);put(x,240,lab,10.8,'R','#C5E0E4')
    if i:box(x-18,199,.7,44,'#416171')
put(L+17,271,'Every clause was satisfied for all 64 combinations of the six recovered bits.',10.5,'B','#B5F0E5')
head(324,'The six groups the solver recovered')
spread(341,[72171,65610,32805,26244,6561,6561])
p(415,'Each color represents one group. Turning its bit flips every dial in that group. Some dials read the reverse of their group bit because their signs were scrambled. The solver learned those reversals from the clauses.',470)
head(486,'What changed since Note 19')
p(507,'The previous construction exposed a core of frequent dials with a unique setting. Here every dial can take both values in a solvable main example. A solver checks small sets of clauses for forced relationships and links the results across the lock.',559)
p(571,'In a second construction, all 6,561 dials have identical counts and every pair appears together exactly once. The recovered group sizes are 6,480, 80 and 1. The three bits generate all eight keys.',622)
note(642,82,'Where the result stops',
     'The logarithmic bound depends on deliberately constructed families. A separate reduction shows how NP-complete constraints can survive after the copy groups have been found. P versus NP remains open.',wine,blush)
finish()

start(2,'Worked example   /   81 dials','Six sign flips change the lock',
      'Start with 81 dials. Each appears 20 times positively and 20 times negatively. Every pair shares one clause. A change to three clauses can link the last dial to the other 80.')
head(170,'First, establish the common behavior')
p(192,'Use labels 0 to 80 here. Let p be dial 0 and let q denote the value of dial 1. In the 1,074 clauses common to the four versions, a complete split tree proves that dials 1 through 80 all equal q. Both p and q remain free. The tree visits 47 nodes.',246)
cap(263,'TWO OF THE THREE CHANGED CLAUSES    /    AFTER IDENTIFICATION')
box(L,276,D,106,lite)
put(L+14,298,'Original literals in the linked version',9.5,'B',steel)
put(L+363,298,'Reduced clause',9.5,'B',steel)
for y,f,g in [(324,r'x_0\vee\neg x_{39}\vee\neg x_{78}',r'p\vee\neg q'),(357,r'\neg x_0\vee x_{12}\vee x_{24}',r'\neg p\vee q')]:
    math(f,y,17,L+130,220);math(r'\Longrightarrow',y,16,L+287,50,sea);math(g,y,17,L+409,148,sea)
p(404,'The first reduced clause rules out (p, q) = (0, 1). The second rules out (1, 0). This forces equality. The third changed clause keeps the frequencies balanced and is true for either value of q.',456)
grid(466,[155,176,115,74],['Signed version','Rule on the two bits','Allowed pairs','Keys'],[
    ['Free','Either setting','00, 01, 10, 11','4'],['Equal','p equals q','00, 11','2'],['Opposite','p differs from q','01, 10','2'],['Conflict','Both rules','None','0']],row=25,sz=10.2,left=(0,1,2),hi=(2,))
p(619,'Every changed clause flips exactly two signs. Each affected dial trades a positive occurrence for a negative one and vice versa. All four formulas keep the same variable triples and the same parity of negative signs per row.',674)
p(690,'The opposite version uses a different set of three clauses. The conflict version applies both changes. The file mini.py checks all four and the shared clauses directly.',727,size=9.85,lead=14.3,color=muted)
finish()

start(3,'Algorithm   /   exact deductions','How the groups are discovered',
      'The detector receives the signed triples and number of dials. It knows the size of the local sets to look for. Their membership and orientation are hidden.')
step(171,1,'Propose a set of 81 dials.',
     'When each pair occurs once, start with five dials and repeatedly add the third dial associated with each pair. In the sparse network, intersect the closed neighborhoods of adjacent dials. Page 4 explains why 81 is useful.')
step(258,2,'Solve only the clauses inside the set.',
     'A complete local search assigns both values to a selected dial and follows all forced settings. A contradiction closes a branch. Exhausting the node budget discards the incomplete result. No sampled correlation is accepted as a proof.')
step(346,3,'Compare the columns across all local solutions.',
     'Two identical columns give equality. Complementary columns give opposite values. Every full key must satisfy this subset of clauses, so the relationship carries over to the whole lock.')
grid(423,[118,90,90,90,132],['Local key','Dial a','Dial b','Dial c','Dial d'],[
    ['1','0','1','0','0'],['2','0','1','0','1'],['3','1','0','1','0'],['4','1','0','1','1']],row=20.5,sz=9.8,left=(0,))
p(544,'In this illustration a and c agree, b is always their opposite, and d is independent.',562,size=10.2,lead=14,color=sea,f='B')
step(591,4,'Merge the signed groups and check the remaining rules.',
     'A chain of equalities and reversals has a well-defined total offset. Two paths giving incompatible offsets prove impossibility. Otherwise substitute the representatives into every original clause. A remaining constraint must still be solved.')
p(661,'Here r counts the group bits z, g(i) names a group, and the offset s records a reversal.',674,size=9.3,lead=12,color=muted)
eq(678,r'x_i=z_{g(i)}\oplus s_i,\qquad T(N)\leq \mathrm{poly}(N)\,(1+2^r)',46,17)
finish()

start(4,'Mathematics   /   dense family','Why five starting dials suffice',
      'The dense example hides the groups even from the full table of pair frequencies. A regular arrangement of triples supplies a different clue.')
head(172,'The geometry that remains')
p(194,'Arrange the dials as points over a field with 81 elements. Every line contains 81 points. Inside each line use all triples of distinct points that sum to zero in the underlying four coordinates modulo three. Every pair has a unique third point.',246)
eq(254,r'w=-u-v\quad(\mathrm{mod}\ 3),\qquad m=\frac{n(n-1)}{6}',52,18)
p(329,'Each 81-point line is a four-dimensional space over the three-element field. Choose an origin on that line and four more points giving independent directions. Completing pairs then recovers the line. Trying every five-point start finds all required lines, along with other sets that must be checked.',395)
head(415,'A hidden sequence of nested spaces')
p(437,'Choose a point inside a line, inside a plane, and so on. For every line meeting the next smaller space at a single point, leave that point free and link the other 80. On lines lying entirely in one layer, link all 81. A pair from the same layer always lies on a line that links it.',502)
grid(513,[173,117,147,83],['Layer on the plane','Dials','Free bit','Settings'],[
    ['Chosen point','1','First','2'],['Rest of its line','80','Second','2'],['Outside the line','6,480','Third','2']],row=23.2,sz=10.15,left=(0,2))
eq(620,r'n=81^h,\qquad r=h+1=1+\log_{81}n,\qquad |K|=2^{h+1}',45,16.8)
p(688,'The full algorithm tries at most n⁵ starts with fixed-size local checks. The tests used a faster capped sampler at h = 1 and 2. The proof for larger h uses complete local search.',727,size=10.05,lead=14.6,color=steel)
finish()

start(5,'Mathematics   /   sparse family','Six choices or sixty-four?',
      'Two locks each have 209,952 dials and 5,598,720 clauses. Both use the same triples of variable names and the same parity bit on every row.')
head(170,'A small calculation on a large network')
p(191,'Each tile holds an 81 by 81 array. Row and column constraints establish two bits per tile. Signed clauses decide whether to link those bits within a tile and across the next boundary. With T tiles, cutting k links in a ring leaves k connected groups.',244)
eq(253,r'n=6{,}561T,\qquad k=1+\lfloor\log_2 T\rfloor,\qquad 2^k\leq 2T',50,17)
cap(328,'SAME INPUT SUMMARY    /    32 TILES')
for i,(title,group,txt,co,bg) in enumerate([('Linked network',6,'64 keys',sea,mint),('All links released',64,'More than 18 quintillion keys',wine,blush)]):
    yy=342+i*91
    box(L,yy,D,78,bg)
    put(L+12,yy+22,title,11.5,'B',co)
    put(L+12,yy+43,f'{group} group bits',10.8,'B',ink)
    put(L+12,yy+62,txt,9.5,'R',steel)
    for j in range(64):
        x=L+247+(j%16)*16.2;v=yy+15+(j//16)*15.4
        dot(x,v,4.9,co if j<group else '#C3D6D9')
p(536,'One colored dot represents one independent bit. The solver can set all group bits once and expand a valid key in either version. The enormous difference is in how many keys the choices describe.',583)
head(605,'How much information is actually missing?')
p(626,'With the six groups fixed, changing relative signs gives 2⁵⁸ disjoint key sets. A procedure seeing only the parity summary would need at least 58 additional bits to guarantee a single explicit key on every signing. The full signed input supplies that information.',691)
p(707,'The number of cuts sets the logarithmic bound by design. The solver receives no cut locations.',737,size=9.65,lead=13.5,color=muted)
finish()


start(6,'Tests   /   constructed cases','What the checker verified',
      'The experiment used 64 synthetic formulas in 13 matched sets. They share building blocks and include repeated relabelings. Counts describe this test suite.')
grid(160,[104,112,84,70,70,80],['Dials','Clauses','Cases','SAT','UNSAT','Open'],[
 ['81','1,080','25','20','5','0'],['6,561','7,173,360','15','12','3','0'],
 ['13,122','349,920','4','3','1','0'],['26,244','699,840','5','4','1','0'],
 ['52,488','1,399,680','5','4','1','0'],['104,976','2,799,360','5','4','1','0'],
 ['209,952','5,598,720','5','4','1','0'],['All cases','—','64','51','13','0']],row=23.7,sz=10.2,hi=(8,))
p(396,'A separate checker replayed the local split trees and verified each signed merge. For the 51 satisfiable inputs, every original clause became true for all settings of the recovered groups. The remaining 13 led to a checked contradiction.',451)
head(471,'How much local work was discarded?')
p(492,'On the 15 dense 6,561-dial inputs, 1,282 of 1,525 attempted local searches hit the 512-node limit. Only complete searches contributed evidence. Even with that limit, the solver finished every constructed case using enough other deductions.',546)
p(559,'One eight-key example needed 17 completed local searches, 97 abandoned searches and 5,568 further merges from pairs of reduced clauses. The total was 50,481 local search nodes. The three final bits describe the keys. Discovery still took substantial work.',625)
note(643,83,'A deliberate test outside this design',
     'The filter skipped all 144 random formulas from Note 19. Each remained OPEN. Removing one redundant row from a small example also defeated the current filter. The lock still had four keys.',wine,blush)
finish()

start(7,'Boundary   /   proposed reduction','When grouping leaves a hard problem',
      'We can give the solver every intended copy group for free and still leave an NP-complete decision problem. The following reduction explains why.')
head(170,'Start with a known hard restriction')
p(192,'A not-all-equal triple requires both 0 and 1 among its three dials. Darmann and Döcker [1] proved that the problem remains NP-complete with all-positive triples, four occurrences per dial and at most one shared variable between different triples.',244)
head(265,'Replace every dial with 81 equal copies')
p(287,'Use the equal template for each source variable. For a source triple (u, v, w), take indices modulo 81. Include the following clause for every i from 0 through 80 and j from 0 through 9. Use three positive literals for j below 5 and three negative literals otherwise.',349)
eq(353,r'(\sigma_j u_i\ \vee\ \sigma_j v_{i+j}\ \vee\ \sigma_j w_{i+2j})',48,18)
p(424,'Once the copies are identified, the positive clauses require at least one 1. The negative clauses require at least one 0. Every source key expands uniquely and every expanded key projects to a source key.',475)
grid(484,[197,323],['Property','Why it survives'],[
 ['40 occurrences per sign','20 internal plus 5 per source occurrence.'],
 ['Each pair at most once','The offsets j and 2j are distinct across shifts.'],
 ['Full binary column rank','The internal 81-point systems already have full rank.'],
 ['Polynomial construction','The expansion per variable and clause is constant.']],row=25,sz=9.85,left=(0,1))
p(635,'The linked ring on page 5 and this reduction share these statistics. Their rules between groups differ. The reduction does not imply NP-completeness for the ring itself.',680)
p(699,'Proof status    The argument uses the finite check on page 2 and the theorem in [1]. The construction and proof still need independent mathematical review.',731,size=9.5,lead=13.5,color=muted)
finish()

start(8,'Second experiment   /   arithmetic modulo 3','Nine trials for 27 group bits',
      'Two 2,187-dial examples reduced to 27 groups each. No two remaining groups were forced to agree or disagree. Could a relationship among triples help?')
head(168,'Use three colors to find one Boolean key')
p(190,'Orient each group so that each remaining clause has uniform signs. Try colors 0, 1 and 2. The equation below permits three identical colors or three different colors. Reject monochromatic rows and assign true to color 0 and false to the other colors.',242)
eq(254,r'c_i+c_j+c_k=0\ \ (\mathrm{mod}\ 3),\qquad \#\mathrm{\ candidates}=3^d',48,17)
p(325,'After removing a common color shift per component, elimination leaves d free coordinates. Any surviving coloring gives both Boolean values on every triple. The code checks the expanded key against every original clause.',380)
grid(389,[144,77,50,88,84,77],['Residual test','Groups','d','Tried','Color test','All keys'],[
 ['Affine plane','9','2','9','OPEN','0'],
 ['Three parts of four','12','1','3','SAT','90'],
 ['Three parts of nine','27','2','9','SAT','13,470'],
 ['Cyclic system','27','0','1','OPEN','648']],row=26,sz=9.6,hi=(3,))
small(537,'Exact counts came from a separate search on the source variables. The color test only needs one key.')
head(581,'Why the cyclic example defeats the test')
# A geometric K4 shows the four simultaneous color requirements.
P=[(105,613),(62,692),(148,692),(105,665)]
for a in range(4):
    for b in range(a):ruleline(*P[a],*P[b],cl=muted,w=1.25)
for j,(x,y) in enumerate(P):
    dot(x,y,11,palette[j] if j<3 else muted);put(x,y+3.7,str(j) if j<3 else '?',10.6,'B',white,'c')
p(611,'Four consecutive groups all meet pairwise in triples. If every triple needs three different colors, each of the four groups must have a distinct color. Three colors cannot do that.',671,x=181,w=382,size=10.5,lead=15.1)
p(681,'Yet the Boolean lock has 648 keys. Failure of this sufficient test must return OPEN. Only the separate exact search established the count.',734,x=181,w=382,size=10.4,lead=14.8,color=wine)
finish()

start(9,'Interpretation   /   sources','What remains to be proved',
      'The experiment separates two questions. Can the solver discover a compact description? Once it does, can it solve the constraints left in that description?')
eq(157,r'r\leq c\log_2 N\quad\Longrightarrow\quad 2^r\leq N^c',52,19)
p(232,'For a universal proof, a single polynomial-time procedure must discover a small enough search space on every input, keep at least one key whenever one exists, and correctly reject every impossible input. The present method can return OPEN.',283)
p(297,'The new construction replaces the high-degree core with local relationships that have small proofs. It does not carry forward Note 19’s proposed exponential bound for certifying small substitutions in resolution. No speed comparison with Unified or other SAT solvers was made.',361)
head(379,'A sharper next question')
p(399,'Represent Boolean values by +1 and −1 modulo three. A not-all-equal triple has a nonzero sum exactly when both values occur. For the incidence matrix B, can we find a vector satisfying both requirements below?',450)
eq(454,r'z_i\ne 0\quad\mathrm{for\ all}\ i,\qquad (Bz)_j\ne 0\quad\mathrm{for\ all}\ j',42,16)
cap(521,'SOURCES AND REPRODUCTION')
ref(543,1,'Darmann and Döcker · On a simple hard variant of Not-All-Equal 3-Sat',
    'https://doi.org/10.1016/j.tcs.2020.02.010','Theoretical Computer Science 815 (2020), 147–152. The source of the hardness theorem.')
ref(582,2,'Lagniez, Lonca and Marquis · Improving Model Counting by Leveraging Definability',
    'https://ijcai.org/proceedings/2016/112','IJCAI 2016, 751–756. Background on identifying variables determined by other variables.')
ref(621,3,'Biere, Järvisalo and Kiesl · Preprocessing in SAT Solving',
    'https://fmv.jku.at/papers/BiereJarvisaloKiesl-SAT-Handbook-2021-Preprocessing-Chapter-Manuscript.pdf','Handbook of Satisfiability, 2nd edition, chapter 9, 2021. Equivalent literal substitution.')
ref(660,4,'LockLab · Note 19 and its mathematical appendix',
    'https://github.com/helenristov/pnp-lab/blob/01c488b3d387ba25fc9de4dd76fb64e542f741ae/experiments/overlapping/THEORY.md','See sections 4 and 5 for the original promise. Additional references are in THEORY.md.')
box(L,693,D,34,mint)
put(L+10,714,'Run python -B mini.py for the example or python -B replay.py 2 for the full study.',9.5,'B',sea,maxw=D-20)
finish()
c.save()

