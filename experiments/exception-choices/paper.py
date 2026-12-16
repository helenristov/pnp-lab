"""Render Note 18 using ReportLab with vector math paths. Run after replay.
Set LOCKLAB_FONTS to a folder containing the three fonts named below if needed."""
from instances import *
import sys,os
from statistics import median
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
    if src is None:raise FileNotFoundError(name)
    fm.registerFont(TTFont(alias,str(src)))
font('R','Inter_400Regular.ttf');font('B','Inter_700Bold.ttf');font('M','DMMono_400Regular.ttf')
path=Path(sys.argv[1]) if len(sys.argv)>1 else HOME/'build'/'LockLab-Exception-Choices.pdf'
path.parent.mkdir(exist_ok=True,parents=True)
W=612;H=792;L=46;R=W-L;D=R-L
c=canvas.Canvas(str(path),pagesize=(W,H),invariant=0,pageCompression=1)
c.setCreator('Boolean Lock Lab / Note 18')
c.setAuthor('Boolean Lock Lab · Prepared with ChatGPT')
c.setTitle('Many exceptions, few choices? | Boolean Lock Lab, Note 18')
c.setSubject('Algebraic shortcuts, proof limits and a reproducible study of 328 Boolean locks')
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
    put(L,37,'BOOLEAN LOCK LAB     /     NOTE 18',9.25,'M',sea)
    put(R,37,topic.upper(),9.25,'M',muted,'r')
    bar(50);put(L,87,title,24.6,'B',ink,maxw=D)
    v=para(113,sub,11.6,16.8,color=steel)
    if v>165:print('SUB',pg,v)
    bar(746)
    put(L,766,'15 DEC 2026    /    RESEARCH DRAFT    /    PREPARED WITH CHATGPT',8.35,'M',muted)
    put(R,766,f'{n:02} / 10',9.0,'M',sea,'r')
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
obs=list(reading(DATA/'census.csv'));cover=list(reading(DATA/'refined.csv'));counts=list(reading(DATA/'counts.csv'))
ref=next(x for x in obs if x['seed']=='17012809')
info=json.loads((DATA/'map.json').read_text());cube=info['propagated']
trial=list(reading(DATA/'lock128.csv'));assert len(trial)==128
assert (ref['keys'],ref['affine_dim'],ref['fixed_exceptions'])==('50','7','176')
assert len(obs)==328 and sum(x['stage']=='COVER' for x in cover)==300
start(1,'Research question','Many exceptions, few choices?',
'Can a solver find a small set of decisions that determines hundreds of departures from a simple parity rule? The answer is yes for a 128-dial lock. A universal method would also need to find those choices and recover a key efficiently.')
box(L,174,D,110,ink)
put(L+16,198,'THE 128-DIAL LOCK     /     SEED 17012809',9,'M','#8AE1D6')
for i,(a,b) in enumerate([('210–222','exceptions per key'),('7','free dials'),('50','working keys')]):
    x=L+16+175*i
    put(x,238,a,26,'B',white);put(x,264,b,10.5,'R',white)
head(318,'One shortcut, two separate costs')
a=para(340,'Starting with the clauses alone, a bounded search reduced the lock to one piece with seven free dials. Those bits determine all 545 exception indicators. We then checked the 128 settings. Exactly 50 worked.')
a=para(a+8,'Discovering the piece took 1,939 search nodes. The earlier direct search found one key in 221 nodes. The small description captures all keys. Finding just one was cheaper on this example.')
head(465,'What the investigation established')
for yy,k,s in [(489,'01','For a constructed family, a recognizable set of clause positions lets linear algebra recover a key despite a linear number of unavoidable exceptions. The proof extension is a draft for independent review.'),(550,'02','Some easy locks have exponentially many different valid patterns. In another family, every key has the same known pattern and finding a matching key still encodes an NP-complete problem.'),(611,'03','A bounded cover method decided 300 of 328 inputs. A larger diagnostic search classified all 328, including nine previously unresolved locks. Each of those nine is impossible.')]:
    put(L,yy,k,11.5,'M',sea);para(yy,s,10.45,14.6,L+34,D-34)
note(673,61,'What remains open','No polynomial discovery and decoding guarantee covers arbitrary 3-SAT. P vs NP remains open.',wine,blush)
finish()

start(2,'Worked example','What one exception means',
'A rule is a clause with three literals. A literal is a dial or its negation. The lock opens if every clause has at least one true literal. A parity shortcut asks for an odd number of true literals per clause.')
grid(173,[120,113,126,161],['True literals','Clause passes?','Odd test passes?','Exception indicator'],[['0','No','No','1   ·   invalid'],['1','Yes','Yes','0'],['2','Yes','No','1   ·   valid'],['3','Yes','Yes','0']],27,10.5,left=(0,1,2,3),hi=(3,))
head(341,'Why parity alone can mislead')
y=para(363,'A candidate with two true literals breaks the odd rule but satisfies its clause. A candidate with zero true literals also breaks the odd rule. A proposed exception must always be checked against the original clause.')
cap(428,'ALL 545 CLAUSES   /   ACROSS THE 50 WORKING KEYS')
left=L
for k,bg in [(288,sea),(176,wine),(81,orange)]:
    w=k*D/545
    box(left,443,w-1,33,bg);put(left+w/2,464,k,11.4,'B',white,'c');left+=w
for x,bg,s in [(L,sea,'Always odd'),(L+184,wine,'Always exceptions'),(L+385,orange,'Vary by key')]:
    dot(x+4,495,3.8,bg);put(x+14,498,s,9.8,'R',steel)
para(530,'The 176 fixed exceptions cost no additional choices once discovered. Another 81 indicators change across the keys, but they move together. Just seven coordinates determine all 81. Each key has between 34 and 46 additional exceptions.')
head(611,'The linear equation behind the count')
eq(626,r'e(x)=Ax\oplus b,\qquad b_j=1\oplus(\#\,\mathrm{negative\ literals\ in\ row\ }j\ \mathrm{mod}\ 2)',43,16)
para(693,'A records which variables occur in each clause. All arithmetic is modulo two. Each bit of e records disagreement with that row’s odd equation. At a working key, each disagreement means exactly two literals are true.',10.25,14.6)
finish()

start(3,'Discovery before enumeration','Seven coordinates recover the key',
'The bounded search stopped at four partial assignments with 15 unset dials each. Forced settings alone ruled out three of them and reduced the fourth to seven free dials. No completed key was supplied.')
cap(170,'128 DIALS   /   IN ORIGINAL ORDER, LEFT TO RIGHT')
for i,v in enumerate(cube):
    x=L+16.25*(i%32);y=184+16.6*(i//32)
    box(x,y,14.4,14.8,wine if v=='*' else mint if v=='1' else lite)
    put(x+7.2,y+10.5,'?' if v=='*' else v,8.7,'M',white if v=='*' else ink,'c')
put(L,270,'121 forced settings',9.7,'B',sea);put(L+174,270,'7 unknowns',9.7,'B',wine)
put(R,270,'31   39   49   63   66   76   98',9.3,'M',steel,'r')
head(306,'Read seven row indicators instead')
para(328,'Use one-based clause numbers in the supplied formula. Write e₂ for the exception bit of clause 2. These equations come from substituting the 121 fixed values. They require no list of keys.')
eq(376,r'x_{31}=e_2,\quad x_{39}=e_{45},\quad x_{63}=e_{47},\quad x_{98}=e_{62}',39,17)
eq(418,r'x_{66}=1\oplus e_{76},\qquad x_{76}=e_{102},\qquad x_{49}=1\oplus e_{118}',39,17)
head(488,'Why exactly 50 combinations work')
para(511,'Only four constraints remain. In the first triple, turning on dial 66 requires both neighbors off. In the second, turning on dial 31 requires both neighbors on. Each triple has five settings. Dial 63 can take either value.')
math(r'x_{66}\Rightarrow(\neg x_{39}\wedge\neg x_{49}),\qquad x_{31}\Rightarrow(x_{76}\wedge x_{98})',579,16)
math(r'5\cdot5\cdot2=50',614,20,color=sea)
note(647,83,'Why seven bits when six can index 50 keys?','A six-bit index works with a known list of keys. A single affine space containing all their exception patterns needs seven directions. Its 128 candidate settings include 78 that fail the clauses.')
finish()

start(4,'Mathematical formulation','Count the choices that survive',
'Suppose we can efficiently construct an affine set of possible exceptions. Its initial dimension can be large. Elimination may remove many of these choices before any key is tested.')
head(171,'1   Propose a family of exceptions')
para(193,'Write e as an offset u plus a linear combination of independent columns of B. Let the rows of H form a basis of the left null space of A. Both rank and H can be computed by Gaussian elimination.')
eq(244,r'e=u+Bz,\qquad HA=0,\qquad HBz=H(b+u)',48,18)
head(325,'2   Count consistent choices and their possible keys')
para(347,'If the reduced system is consistent, the first difference below counts the remaining exception bits. The second counts free dial bits when recovering a key from a single pattern. Both costs matter.')
eq(400,r'r=[\mathrm{rank}(B)-\mathrm{rank}(HB)]+[n-\mathrm{rank}(A)]',70,18.2)
head(506,'3   Check every surviving candidate')
para(528,'Suppose the construction guarantees at least one working key survives whenever a solution exists. A uniform bound on r then gives a decision procedure, including for impossible locks. N denotes the input length in bits.')
eq(584,r'T(N)\leq\mathrm{poly}(N)\,(1+2^r),\qquad r\leq c\log_2 N\ \Longrightarrow\ T(N)=\mathrm{poly}(N)',50,16.5)
note(654,76,'Where the proof obligation lies','A guessed family can miss every key. Its failure means OPEN. To conclude UNSAT, we need a proof of coverage or another valid refutation.',wine,blush)
finish()
start(5,'Two obstructions','Why counting exceptions falls short',
'The mathematical answer depends on what the compressed representation must preserve. Two small constructions expose different failure modes.')
head(171,'A   A simple lock can have too many patterns to list')
para(193,'Put n dials in a circle, with n at least four and not divisible by three. At each position include the following pair of clauses. Subscripts wrap around the circle.')
eq(238,r'(x_i\vee x_{i+1}\vee x_{i+2})\ \wedge\ (\neg x_i\vee x_{i+1}\vee x_{i+2})',41,16.2)
para(303,'Exactly one row per pair is exceptional at every assignment. Set the odd-numbered dials to one. Every even-numbered dial is free. The incidence matrix has full column rank, so different keys have different patterns. At least half the dials, rounded down, are needed as index bits. The all-ones key is immediate.')
cap(388,'WHY FULL RANK?')
para(407,'Adding adjacent homogeneous equations gives period three. Around this circle all bits must therefore agree. A triple of equal bits has zero parity only when all three are zero.',10.1,14.5,color=steel)
head(462,'B   One known pattern can still be hard to decode')
para(484,'For each positive triple add the four clauses that forbid the assignments with an odd number of ones. The resulting block has the following truth table.')
grid(526,[90,140,147,143],['Ones','Positive clause','Four added clauses','Working pattern'],[['0','Fails','Pass','—'],['1 or 3','Passes','Fail as a group','—'],['2','Passes','Pass','10000']],23,10.2,left=(0,1,2,3),hi=(3,))
para(640,'Every key now has the same known exception vector. Finding a key is equivalent to making every original triple contain exactly two ones. Complement the variables and this becomes monotone one-in-three SAT, an NP-complete problem [4]. The linear system alone admits all zeros, which fails every positive clause.',10.55,15.6)
put(L,722,'The appendix gives the full reductions, including the single-witness case.',9.8,'B',wine)
finish()

start(6,'Proof review','When a whole key is easier to find',
'Note 17 compares two tasks. One produces a working key. The other must derive every new short clause caused by a substitution, using ordinary resolution with weakening.')
head(171,'What the width argument supports')
para(193,'On carefully chosen graphs, a small set of clauses touches many variables that occur only once in that set. Any consequence supported minimally by these clauses must mention those variables. A new short consequence must therefore involve a large support.')
para(266,'During a resolution proof, the smallest support can at most double relative to the larger parent. Crossing an intermediate size forces a wide clause. To use the width–length theorem, falsify the target clause. A narrow refutation would lift to a proof of the target with at most three extra literals per line.')
eq(343,r'L\ \geq\ \exp\!\left(\Omega\!\left((W-w_0)^2/n\right)\right)=2^{\Omega(n)}',51,18)
para(415,'Here W is the minimum refutation width after restriction, linear in n. The input width w₀ is at most three. Ben-Sasson and Wigderson supply the width–length conversion [1]. The graph conditions still need a separate argument.',10.25,14.4,color=steel)
head(486,'Proposed extension to many unavoidable exceptions')
para(508,'The appendix constructs a family with a unique key, a linear minimum number of exceptions and a polynomial algorithm that recovers the key. The algorithm recognizes a set of possible exception locations from the unsigned clause structure. Outside that set the odd equations have full column rank.')
para(589,'The proof retains the lower bound for any certified first replacement of up to one eighth of the dials by constants or signed copies of surviving dials. The derivation uses no extension variables. A different proof system can have different costs.')
note(661,70,'Review status','The restricted width transfer passed this review. The existence construction and its extension still need independent mathematical review. Finite trials cannot certify the asymptotic claim.',wine,blush)
finish()

start(7,'Test of the algebraic shortcut','Can we locate the exceptions?',
'The decoder sees only the clauses. It uses dial occurrence counts to mark disjoint triples where exceptions might occur. It temporarily ignores their odd equations and checks every clause after solving.')
head(170,'The recognition rule')
para(193,'Score each row by the sum of its three dial degrees, breaking ties by the sorted degree triple. Accept a row only when it is the unique minimum at all three dials. Remove intersecting rows and tied minima from further selection. Repeat with the original scores.')
eq(257,r'M=\mathrm{marked\ rows},\qquad r=n-\mathrm{rank}(A_{\bar{M}})',42,17)
para(322,'If the retained equations have full rank and are consistent, one key candidate remains. The planted comparisons tried that candidate. Inconsistency or a failed key gives OPEN.')
head(382,'Matched tests on 30 underlying clause sets')
grid(400,[240,115,81,84],['Where the exceptions were placed','Per planted key','Keys found','Open'],[['None, all odd','0','30','0'],['Inside the marked set','4–83','30','0'],['Random disjoint rows','4–83','0','30'],['Random satisfying signs','745–12,403','0','30']],26,10.0,hi=(2,))
para(554,'The middle two trials used the same number of exceptions on each underlying formula. Only their locations changed. The 30 marked cases contained 945 exceptions in total and left zero free bits. All recovered keys matched the planted keys.',10.45,14.8)
para(611,'Six trials per size used 32, 64, 128, 256 and 512 dials. Each had 56 clauses per dial. We permuted rows, literals and variable names and complemented dials. These raw instances test recovery and omit the asymptotic cycle trimming.',10.3,14.7)
note(670,62,'Transfer to existing tests','This mask alone solved 0 of the 186 solvable random locks. On the older 2,160-case suite it solved only the 40 solvable parity cases.',wine,blush)
finish()

start(8,'Experiment on existing locks','How many choices actually remain?',
'We rechecked 328 random formulas from Note 17 at 4.26 clauses per variable. All 328 matrices have full column rank, so the exception patterns and the keys have the same affine dimension.')
cap(169,'AFFINE DIMENSION OF SOLVABLE LOCKS    /    EACH DOT IS ONE FORMULA')
def xx(i):return L+39+i*46.0
def yy(v):return 401-v*.83
for mark in [0,50,100,150,200,250]:
    bar(yy(mark),L+28,D-28,line,.55);put(L+22,yy(mark)+3,mark,8.2,'M',muted,'r')
for i,g in enumerate(counts[:-1]):
    x=xx(i);n=g['n'];sat=[r for r in obs if r['n']==n and r['status']=='SAT']
    seen={}
    for r in sat:
        v=int(r['affine_dim']);j=seen.get(v,0);seen[v]=j+1
        offset=0 if not j else (-1 if j%2 else 1)*((j+1)//2)*4.2
        dot(x+offset,yy(v),2.45,'#6EAFAE')
    m=float(g['census_median_dimension']);box(x-6,yy(m)-1.25,12,2.5,ink)
    z=int(sat[0]['log_budget']);box(x-6,yy(z)-.85,12,1.7,wine)
    put(x,418,n,8.9,'M',ink,'c')
put(R,437,'Dials',9,'M',muted,'r')
box(L,447,16,2.4,ink);put(L+21,451,'Median',9.2,'R',steel)
box(L+90,447,16,2.4,wine);put(L+111,451,'One logarithm of file length in bits, rounded down',9.2,'R',steel)
head(488,'A small index and a small affine space differ')
para(511,'Of 186 solvable formulas, 141 had few enough patterns for a lookup index of at most one logarithm of the input length. Only 69 fit in one affine space of that dimension. These counts describe solutions after diagnostic search. A list can be expensive to discover and store.')
grid(575,[148,139,114,119],['Seed','Working keys','List index bits','Affine dimension'],[['17012809','50','6','7'],['17022410','2,900,094,390,460','42','223'],['17025606','136,814,378,984','37','244']],24,9.9,hi=(1,))
para(697,'The largest sizes have only 12 trials each, including three solvable locks at 256 dials. This finite comparison cannot determine the asymptotic growth rate.',10.1,14.2,color=steel)
finish()

start(9,'A bounded search experiment','A small cover can still be useful',
'Instead of one large affine space, keep several partial assignments. The search has a fixed node budget and can return OPEN. It produced 300 complete covers, including covers that established impossibility.')
head(171,'The procedure')
para(193,'Visit at most n² nodes. Split a dial and propagate forced values until a branch closes or only q = floor(log₂ N) dials remain. Finish forced implications in each surviving piece. Test every remaining assignment in the original formula. N is the canonical DIMACS length in bits.')
eq(261,r'R=\left\lceil\log_2\sum_i 2^{u_i}\right\rceil\leq\left\lceil\log_2(n^2N)\right\rceil\leq\left\lceil3\log_2N\right\rceil',48,16)
para(332,'In a complete nonempty cover, uᵢ counts free dials in piece i. An R-bit index covers every candidate. A complete empty cover proves impossibility. Hitting the node cap leaves the case open.',10.15,14.3,color=steel)
grid(389,[118,72,79,84,78,89],['Dials','Trials','SAT','UNSAT','Open','Decided'],[['32–128','280','161','119','0','280'],['160','12','8','4','0','12'],['192','12','3','4','5','7'],['224','12','0','1','11','1'],['256','12','0','0','12','0'],['All','328','172','128','28','300']],23.5,10.0,hi=(6,))
para(576,'A separate, larger traversal proved 14 of the 28 open formulas solvable and 14 impossible. It classified all nine previously unresolved 256-dial locks as impossible. Their verified trees contain 2,640,221 nodes in total.',10.45,15)
note(641,89,'How to interpret 300 of 328','The earlier direct method decided 319 under a different budget. The new cover method describes multiple keys and can still require many checks. Its largest refined candidate set contained 234,811,392 settings. No general speed advantage follows.',wine,blush)
finish()

start(10,'Robustness and sources','What if the mask misses a row?',
'We planted 16 exceptions in each of 16 new 128-dial locks. We moved more of them outside the marked set in seven steps. The 112 tests are related variants of 16 underlying problems.')
grid(166,[206,120,194],['Outside the mask','Mask alone','Mask + two-error correction'],[['0 of 16','16 / 16','16 / 16'],['1 or 2 of 16','0 / 32','32 / 32'],['3, 4, 8 or 16 of 16','0 / 64','0 / 64']],22,9.9,hi=(2,))
para(275,'The extra step uses linear consistency checks to locate up to two missed rows. It has a guarantee if any two distinct retained codewords differ in at least five places. That condition holds in the proposed family for sufficiently large sizes. The method still found no key on the 328 random inputs.',10.15,14.3)
note(337,68,'Why the 128-dial example defeats every disjoint mask','Disjoint triples can hide at most 42 exceptions on 128 dials. Two extra corrections bring that to 44. The example requires at least 210. The next test needs patterns that can overlap.',wine,blush)
head(433,'Reproduce and challenge the results')
para(452,'The archive includes THEORY.md, source and proof trees. Use Python 3.11+ and a C++17 compiler on Linux. See README.md for the optional benchmark path.',10.05,14.3)
box(L,481,D,46,lite)
put(L+12,499,'python3 -B example.py',10.35,'M',ink)
put(L+12,517,'python3 -B replay.py --full --jobs 4',10.35,'M',ink)
para(544,'All 19 generated files matched on full replay, comparing gzip contents after decompression.',9.6,13.7,color=steel)
head(574,'Sources and related work')
sources=[('1   Ben-Sasson & Wigderson · Short Proofs Are Narrow, Corollary 3.6 (2001)','https://people.inf.ethz.ch/emo/SatSem05/Papers/BensassonWidgerson01.pdf'),('2   Henshall et al. · Affine approximation of binary decision diagrams (2010)','https://cjtcs.cs.uchicago.edu/articles/CATS2009/8/contents.html'),('3   Sayir · Binary linear codes over the erasure channel, pp. 7–8','https://kc-sigproc-dev.eng.cam.ac.uk/wp-content/uploads/sites/14/2025/03/cod1.pdf'),('4   Moore & Robson · Hard Tiling Problems with Simple Tiles (2001)','https://arxiv.org/abs/math/0003039'),('5   Tighter Hard Instances for PPSZ · ICALP (2017)','https://doi.org/10.4230/LIPIcs.ICALP.2017.85'),('6   Boolean Lock Lab · Note 17, proof model, construction and experiments','https://github.com/helenristov/pnp-lab/blob/8c4a30269f8fe97ae03b07d02e62ebfed6d62f82/experiments/safe-moves/PROOFS.md')]
for i,(a,b) in enumerate(sources):link(L,598+23*i,a,b)
finish()
c.save()
