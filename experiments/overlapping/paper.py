"""Render Note 19 using ReportLab with vector math paths. Run after replay.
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
path=Path(sys.argv[1]) if len(sys.argv)>1 else HOME/'build'/'LockLab-Overlapping.pdf'
path.parent.mkdir(exist_ok=True,parents=True)
W=612;H=792;L=46;R=W-L;D=R-L
c=canvas.Canvas(str(path),pagesize=(W,H),invariant=0,pageCompression=1)
c.setCreator('Boolean Lock Lab / Note 19')
c.setAuthor('Boolean Lock Lab · Prepared with ChatGPT')
c.setTitle('What parity leaves out | Boolean Lock Lab, Note 19')
c.setSubject('Overlapping exception patterns and signed branching in Boolean locks')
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
    put(L,37,'BOOLEAN LOCK LAB     /     NOTE 19',9.25,'M',sea)
    put(R,37,topic.upper(),9.25,'M',muted,'r')
    bar(50);put(L,87,title,24.6,'B',ink,maxw=D)
    v=para(113,sub,11.6,16.8,color=steel)
    if v>165:print('SUB',pg,v)
    bar(746)
    put(L,766,'15 DEC 2026    /    RESEARCH DRAFT    /    PREPARED WITH CHATGPT',8.35,'M',muted)
    put(R,766,f'{n:02} / 11',9.0,'M',sea,'r')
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
rows=list(reading(DATA/'summary.csv'));bySize=list(reading(DATA/'by-size.csv'))
def get(src,task,mode,n='all'):
    return next(v for v in (rows if n=='all' else bySize) if (src,task,mode,str(n))==(v['source'],v['task'],v['mode'],v['n']))
big=next(v for v in reading(DATA/'fresh-checked.csv') if v['seed']=='19022406' and v['mode']=='signed3')
assert int(big['keys'])==445639776
assert json.loads((DATA/'example.json').read_text())['models']==50
start(1,'Summary   /   research draft','What parity leaves out','Can a solver discover a few choices that control hundreds of exceptions? On a constructed family it can. The original signs of the clauses are crucial.')
box(L,156,D,129,ink)
put(L+17,178,'SIGNED SEARCH     /     NEW LOCKS     /     SAME NODE BUDGET',9.3,'M','#9DDED6')
for j,(a,b,txt) in enumerate([('141','110','Find one key or prove none exists'),('128','84','Account for every valid key')]):
    y=220+43*j
    put(L+17,y,a+' / 144',20,'B',white)
    put(L+150,y-8,txt,11,'B',white)
    put(L+150,y+6,'Original count rule finished '+b+' of 144.',9.5,'R','#C2DDE1')
small(304,'Both rules had a limit of n² nodes per formula. Each reported answer was checked. Unfinished cases remained open at the limit.')
head(354,'What changed in the search')
p(378,'The solver scores each possible dial by looking at the other literals in its clauses. It follows where those literals appear with the opposite sign. It added 44 covers on new locks and retained the original 84. On the 328 earlier locks, it completed 321 covers, up from 300.',434)
head(457,'What changed in the mathematics')
p(482,'A parity equation records whether a clause contains an odd or even number of negations. It forgets which dials were negated. Two locks can therefore share every parity equation and require different keys. Page 5 shows why this can require an exponential list of guesses.',532)
p(551,'There is also a positive result. In a specially constructed family, linear algebra solves a core of dials. The remaining dials form cycles. One bit sets a whole cycle. At 256 dials, three versions with identical parity equations had 16, 12 and zero keys.',602)
note(621,93,'The open question','Can a procedure discover a short list containing at least one key on every solvable input and finish in polynomial time even when no key exists? The arguments here do not settle P versus NP. The proposed proofs still need independent review.',wine,blush)
finish()

start(2,'Worked example   /   seed 17012809','Why seven dials are enough','On this 128-dial lock the complete search leaves just one possible group of assignments. It fixes 121 dials. Four remaining rules constrain six of the seven free dials.')
cap(168,'HOW THE SIGNED SEARCH REDUCES THE LOCK')
for x,w,st in [(46,107,'128 dials'),(170,119,'7 left open'),(306,132,'128 settings'),(455,111,'50 keys')]:
    badge(x,185,w,st,mint if x==455 else lite,sea if x==455 else ink)
    if x!=455:put(x+w+8.5,205,'›',16,'B',muted,'c')
p(240,'The original rule took 1,939 tree nodes to reach this cover. The signed rule took 869. Both produced the same seven dials and the same 50 verified keys.',279)
head(301,'Count the keys without trying all 128 settings')
for x,main,other,msg in [(L,66,[39,49],'If dial 66 is 1, both neighbors must be 0.'),(312,31,[76,98],'If dial 31 is 1, both neighbors must be 1.')]:
    box(x,318,254,133,lite)
    for side,target in zip((-1,1),other):
        ruleline(x+127,346,x+127+side*67,372,'#7DA4AA',1.6)
        dot(x+127+side*67,372,15,white);put(x+127+side*67,376,str(target),11,'B',ink,'c')
    dot(x+127,346,16,sea);put(x+127,350,str(main),11,'B',white,'c')
    put(x+127,407,msg,9.7,'R',ink,'c',240)
    put(x+127,428,'4 settings when 0, plus 1 when 1',10.3,'B',sea,'c')
p(476,'Dial 63 can take either value. No remaining clause links the two groups, so their counts multiply.',515)
eq(518,r'5\times 5\times 2=50\quad\mathrm{valid\ keys}',43,18)
head(592,'Where the exceptions overlap')
p(616,'Of 545 rows, 464 have a fixed parity result. Another 77 depend on one free dial. The last four depend on two. Row 196, for example, depends on dials 39 and 66. Dial 66 also changes row 199. A list of disjoint groups misses that overlap.',675)
small(691,'The 50 keys have 210–222 exceptions each. Six bits can index 50 listed keys. The smallest affine space containing their exception patterns has dimension seven. Those are different measures.')
finish()

start(3,'Experiment   /   coverage','Two tasks, two success rates','A decision search may stop at the first key. A complete cover must account for every branch that could still contain a key. An impossible lock requires closing every branch in either task.')
cap(168,'NEW FORMULAS   /   24 PER SIZE   /   FINISHED WITHIN n² NODES')
block=[]
for n in [96,128,160,192,224,256]:
    block.append([str(n)]+[get('fresh',t,m,n)['finished'] for t in ('decision','cover') for m in ('count','signed3')])
block.append(['Total']+[get('fresh',t,m)['finished'] for t in ('decision','cover') for m in ('count','signed3')])
grid(183,[66,112,116,111,115],['Dials','Decide · count','Decide · signed','Cover · count','Cover · signed'],block,25,10.4,hi=(7,))
p(409,'The 144 locks comprised 82 satisfiable and 62 impossible instances. Signed decision search returned 81 verified keys and 60 checked refutations. The three remaining locks all had 256 dials.',462)
head(481,'Where the budget ran out')
p(505,'The complete signed search left 16 cases open. Switching to a single key closed 13 under the same cap. For the final three, a separate run allowed up to 16 times the original budget. It found one key and proved the other two impossible.',566)
grid(575,[123,105,147,145],['Seed','Node cap','Follow-up nodes','Checked result'],[[a['seed'],'65,536',f"{int(a['nodes']):,}",'Valid key' if a['answer']=='SAT' else 'Impossible'] for a in reading(DATA/'followup.csv') if int(a['seed'])>19000000 and int(a['nodes'])>int(a['n'])**2],24,10.2,left=(0,3))
small(693,'The larger run supplies labels only. None of these three answers counts as a success at the original cap. “Open” records an unfinished search. It is never a prediction that no key exists.')
finish()

start(4,'Experiment   /   controlled comparison','Which part made the difference?','The three-pass rules use the same normalization and final product. One averages a neighbor’s two signs. The other follows the opposite sign. All methods keep standard unit propagation.')
cap(167,'COMPLETE COVERS ON 144 NEW LOCKS')
for i,(u,label) in enumerate([('count','Occurrence count'),('mean3','Three passes, averaged'),('signed2','Two passes, signed'),('signed3','Three passes, signed')]):
    y=188+i*34;v=int(get('fresh','cover',u)['finished'])
    put(L,y+11,label,10.3,'B' if i==3 else 'R',ink)
    box(197,y,310,14,lite);box(197,y,310*v/144,14,sea if i==3 else '#7FA3B1' if i<2 else '#41A99C')
    put(R,y+11,v,11.4,'B',sea if i==3 else ink,'r')
p(345,'Keeping the signs recovered 34 additional covers over the matched three-pass control. It used fewer nodes on all 94 cases both finished. Across all 144, including capped attempts, node visits fell from 3,760,396 for the original count rule to 2,244,800 for the signed rule.',404)
head(422,'Fewer nodes can still mean more work per node')
p(445,'For the 128-dial example, total row scans across the scoring passes rose from 528,105 to 549,398. Propagation checks fell from 156,660 to 72,402. Median discovery time over 31 paired runs fell from 7.15 ms to 5.12 ms.',508)
grid(513,[118,89,101,102,110],['Paired run','Both done','Signed faster','Median ratio','All times¹'],[['Round 1','84','77','1.61×','23.25 / 21.27'],['Round 2','84','76','1.66×','23.51 / 21.52']],25,10.2)
small(609,'¹ Total seconds across 144 cases, count / signed. The ratio is the median of paired count time divided by signed time on the 84 jointly finished covers. Results are specific to this machine.')
note(652,71,'What the clock includes','Timing covers tree construction only. It excludes parsing, writing results, proof replay and testing the remaining settings. Unified and external SAT solvers were outside this comparison.')
finish()

start(5,'Mathematics   /   information loss','Same equations, different keys','An exception bit tells us whether a clause has an even number of true literals. On a valid key, that means two. A false clause has zero and produces exactly the same bit.')
cap(165,'ROW 196   /   DIAL 11 IS ALREADY ZERO')
eq(179,r'(\neg x_{39}\vee\neg x_{66}\vee x_{11})\quad\longrightarrow\quad e_{196}=1\oplus x_{39}\oplus x_{66}',48,16.5)
grid(242,[104,102,104,99,111],['Dial 39','Dial 66','True literals','Exception','Clause'],[['0','0','2','1','Pass'],['0','1','1','0','Pass'],['1','0','1','0','Pass'],['1','1','0','1','Fail']],22,10.2,hi=(1,4))
p(378,'The highlighted rows have identical exception bits. Their truth values disagree. The matrix A records membership in each triple, while b records one XOR the parity of its negations. Together they give the mask e(x) = Ax + b over binary arithmetic.',429)
head(454,'A family that hides every bit of the key')
p(479,'Choose any target string h. At cyclic position i, make the first literal true exactly when the dial equals its target. Include all four sign choices on the two neighbors. If the first literal is false, one of those four clauses always fails. This forces the target bit.',528)
p(552,'Each block has two rows of each parity. Sorting it by b leaves precisely the same equations for every target. When n is coprime to three, the matrix has full column rank. Distinct targets therefore have distinct successful masks.',606)
eq(619,r'L\,2^t\ \geq\ 2^n\qquad\mathrm{to\ cover\ every\ hidden\ target}',44,17)
small(685,'L counts explicit masks a decoder may offer, and t counts extra bits it receives beyond the parity summary. A decoder that reads the original clauses can identify each target directly. The appendix gives the rank argument and a version without repeated supports.')
finish()

start(6,'Mathematics   /   planted model','Can the shortcut find a different key?','Yes, a solver can ignore the planted key and find another one. The proposed bound therefore counts success if any candidate mask can be lifted to any satisfying assignment.')
note(154,90,'Proposed bound for a restricted observation model','Choose a uniform hidden key and about 4.26n independent random triples. Give each triple one of its seven satisfying sign patterns uniformly. A generator seeing only A and b has exponentially small success probability even with the list allowance below.')
eq(259,r'L\leq 2^{0.03n}\quad\Longrightarrow\quad\Pr[\mathrm{any\ valid\ lift}]\leq 2^{-\Omega(n)}',53,18)
head(344,'Why the argument splits into two cases')
p(369,'A candidate close to the planted key would have to recover a great deal of hidden information. Each observed parity bit is noisy. Its exception probability is 3/7. Counting the possible hidden keys in a ball of radius 0.23n limits the chance of any close candidate.',425)
p(446,'For a distant candidate, many clauses intersect a dial where it disagrees with the planted key. In a fraction of those clauses, the remaining sign choices still allow the candidate to fail. Conditional on the revealed equations, those choices are independent by row.',500)
p(523,'The last step controls how many assignments share one mask. With exponentially high probability, the matrix has fewer than 0.001n independent kernel directions. Even trying every lift then leaves both bounds exponentially small.',580)
note(598,85,'Why this leaves general SAT open','The generator may spend unlimited time on the parity summary. A SAT solver may also read every original sign. That extra information lies outside this bound. The planted distribution here differs from the unbiased signs used in the experiments.',wine,blush)
small(706,'The appendix supplies the counting proof and numerical rates. The constants are asymptotic and give no useful prediction for a particular 128-dial lock.')
finish()

start(7,'Mathematics   /   constructive result','When a few choices really suffice','A core of dials can determine the rules that remain. Some remaining dials are forced. Others form cycles of implications, where choosing a single dial fixes the cycle.')
cap(168,'AFTER SOLVING THE CORE   /   SCHEMATIC WITH TWO FREE CYCLES')
box(L,183,D,144,lite)
for cx,cl,name in [(158,sea,'Cycle A'),(454,wine,'Cycle B')]:
    coords=[(cx-46,220),(cx,205),(cx+46,220),(cx+46,261),(cx,276),(cx-46,261)]
    for i,(x,y) in enumerate(coords):
        xx,yy=coords[(i+1)%len(coords)]
        ruleline(x,y,xx,yy,cl,1.4)
        dx=xx-x;dy=yy-y;d=(dx**2+dy**2)**.5;dx/=d;dy/=d
        mx=(x+xx)/2;my=(y+yy)/2
        for sign in (-1,1):ruleline(mx+3*dx,my+3*dy,mx-2*dx+sign*3*dy,my-2*dy-sign*3*dx,cl,1.3)
    for x,y in coords:dot(x,y,5.4,cl)
    put(cx,245,name,11.4,'B',cl,'c')
    put(cx,309,'one shared bit',9.8,'R',ink,'c')
for y in [220,261]:
    ruleline(210,y,402,y,'#8199A6',.9)
    box(262,y-9,88,18,white);put(306,y+3,'A XOR B',9.4,'M',ink,'c')
p(354,'Each arrow is an implication. A 1 forces the next dial to 1. A 0 forces its predecessor to 0. A clause joining the two cycles can be satisfied by a core dial while its exception bit still changes whenever either cycle flips.',409)
head(432,'A decoder for the constructed family')
p(457,'1. Count appearances. Each core dial occurs at least 15 times. Other dials occur at most 13 times. Solve the core’s odd equations by Gaussian elimination.',498)
p(513,'2. Put the core solution back into the signed clauses. Propagate the resulting forced dials. On each remaining cycle, branch once and propagate around the loop.',553)
p(569,'3. Verify every completed assignment. The construction has a logarithmic number of cycles and hence only polynomially many keys.',611)
eq(623,r'k=\Theta(\log n),\qquad |K|=2^k,\qquad T(N)\leq\mathrm{poly}(N)\,2^k',45,17)
small(692,'The appendix proves the required structure exists. The rule can miss keys on arbitrary formulas. A failed core guess gives no reason to call an unknown lock impossible.')
finish()

start(8,'Stress test   /   identical parity','Sixteen keys, twelve keys, no key','We changed the signs in groups of two. Every parity equation stayed the same. At 256 dials, the number of valid keys changed in three distinct stages.')
cap(168,'THE SAME 256 DIALS AND THE SAME MATRIX IN ALL THREE VERSIONS')
for j,(total,title,desc) in enumerate([('16','The core satisfies the joining rows','All four combinations of the two long cycles work. Two shorter cycles give four settings for each pair.'),('12','One cycle now implies the other','Flipping two signs in each joining row forbids A = 1 with B = 0. Three pairs survive, each with four settings of the short cycles.'),('0','Force the forbidden pair','Flip paired signs in the anchors so that A must equal 1 and B must equal 0. The implication is now impossible to satisfy.')]):
    y=186+91*j
    box(L,y,D,80,blush if j==2 else mint if j==1 else lite)
    put(L+44,y+43,total,24,'B',wine if j==2 else sea,'c')
    put(L+44,y+61,'KEYS',8.4,'M',wine if j==2 else sea,'c')
    put(L+97,y+23,title,11.3,'B',ink)
    p(y+43,desc,y+77,x=L+97,w=D-112,size=10.05,lead=14.3)
head(487,'Why the equations stay identical')
eq(502,r'(z_i\vee z_j\vee y)\ \mapsto\ (\neg z_i\vee z_j\vee\neg y)\qquad (y=1)',50,16.5)
p(577,'The first clause is already true. The second says that if the first cycle is 1, the second must also be 1. Both have the same three dials and an even number of negations. The same exception bit can therefore mean success in one lock and failure in another.',632)
note(642,82,'Checked on eight signings at 256 dials','All eight showed the same change in key count. The decoder by itself reports OPEN on the impossible version. Separate exhaustive proof trees certify impossibility. Under the mathematical promise, core uniqueness explains why the conflict suffices.')
finish()

start(9,'Proof complexity   /   scope','Why the first move can cost more','Solving for a key and proving that a specific replacement is safe require different evidence. The proposed construction lets us examine both tasks on the same family.')
head(174,'The exact first-move rule')
p(200,'Replace between one and n/16 dials simultaneously by constants or signed copies of surviving dials. Simplify the clauses and use ordinary resolution with weakening to derive every new surviving clause from the original input. No new variables are allowed.',255)
head(277,'Why a short certificate would be surprising')
p(302,'The construction keeps the rows around each small affected set sufficiently separate. A constant removes one literal. A copy can create a new triple. In either case a certified step needs at least one new consequence of width at most three.',355)
p(377,'Small collections of rows have many dials that occur just once. Each such dial has to appear in a consequence if that collection is a smallest explanation. A resolution proof must therefore pass through a clause whose width grows linearly with n.',432)
p(455,'Fix the few bits that falsify the desired clause. A proof of that clause becomes a refutation of the restricted input. A narrow refutation would lift back to a narrow proof. This justifies applying the Ben-Sasson–Wigderson size–width inequality for refutations.',514)
eq(529,r'S\ \geq\ \exp\!\left(\Omega\!\left(\frac{(W-w_0)^2}{n}\right)\right)=2^{\Omega(n)}',60,17)
small(610,'Here S is refutation length, W is minimum refutation width and the input width w₀ is at most three. Full details of the restriction, expansion and deletion arguments appear in the appendix.')
note(653,73,'What this would rule out','On this family, even a better pivot rule cannot make split-and-propagate trees give polynomial-size complete covers. The algebraic decoder uses a different operation.',wine,blush)
finish()

start(10,'Validation   /   what was checked','Testing the proposed decoder','The finite controls use a known core and cycle structure. The decoder sees only the shuffled clauses, with consistent renaming and random reversal of individual dials.')
cap(165,'48 BASE FORMULAS   /   FOUR PAIRS AT EACH SIZE')
lab=list(reading(DATA/'paired.csv'))
blocks=[]
for n in [48,64,96,128,192,256]:
    labg=[v for v in lab if int(v['n'])==n];a=labg[0];assert len(labg)==8
    blocks.append([str(n),a['exception_dimension'],a['models'],str(sum(map(int,a['dependent'].split()))),a['weight_min']+'–'+a['weight_max']])
grid(180,[72,94,92,108,154],['Dials','Choices','Keys','Varying rows','Exceptions per key'],blocks,23.5,10.3,hi=(6,))
p(371,'Each pair has the same parity equations and disjoint sets of keys. The signed decoder recovered every key. A separate exhaustive tree check confirmed each set. These finite controls test decoding only. They lack the girth conditions used for the proof on page 9.',427)
head(449,'What four choices explain at 256 dials')
p(475,'The two long cycles each affect 320 anchor rows. Two short cycles each affect 60. Another 32 rows depend on both long cycles. Their XOR changes when either cycle flips, and stays fixed when both flip together.',530)
eq(541,r'320+320+60+60+32=792\quad\mathrm{varying\ rows}',47,17)
head(621,'Where preserving every key becomes costly')
p(646,'A different, random 224-dial lock had 445,639,776 distinct keys and as many exception masks. The signed rule took 33,229 nodes to cover them and 2,662 to find one. A single successful assignment answers the SAT question.',704)
small(719,'Seed 19022406  ·  Full column rank 224  ·  9,530 retained pieces  ·  535,203,840 candidate settings')
finish()
start(11,'Methods   /   sources','How to check and extend this work','Run python demo.py for the three 256-dial locks. The reproduction guide in README.md covers the proof trees, source code, checker and timing logs.')
head(165,'What the three passes compute')
p(190,'For each literal, count appearances in open binary and ternary clauses. Give binary appearances weight eight. Let μ be the floor of the average degree over live literal signs. For each clause containing l, the next score uses the opposite signs of its neighbors.',248)
eq(258,r'd_\ell=1+8c_2(\ell)+c_3(\ell),\qquad H_\ell=\mu^2+8\mu\!\sum_{(\ell\vee a)} d_{\neg a}+\!\sum_{(\ell\vee a\vee b)} d_{\neg a}d_{\neg b}',59,15)
p(344,'Normalize H to a mean near 256, round and clamp to 1–2,048, then repeat the update with μ set to 256. Choose the dial maximizing the product of its two final scores. The score orders the search. Only the clauses justify a forced move.',404)
head(426,'What to investigate next')
p(452,'Try recovering groups of mutually implied dials when the degree gap disappears. A useful test would hide the core among dials of similar degree, require a checkable reason for each reduction and charge all discovery work. Include impossible inputs.',510)
cap(536,'SOURCES   /   SELECT A TITLE TO OPEN')
def cite(y,t,url,ex):
    link(L,y,t,url);put(L,y+15,ex,9.2,'R',muted,maxw=D)
cite(560,'Short Proofs Are Narrow — Resolution Made Simple','https://people.inf.ethz.ch/emo/SatSem05/Papers/BensassonWidgerson01.pdf','Ben-Sasson and Wigderson, JACM, 2001. Theorem 3.5 and Corollary 3.6.')
cite(601,'Look-Ahead Based SAT Solvers','https://www.cs.cmu.edu/~mheule/publications/p01c05-lah.pdf','Heule and van Maaren, Handbook of Satisfiability, 2021. Complementary literal weights.')
cite(642,'On the Complexity of Random Satisfiability Problems with Planted Solutions','https://arxiv.org/abs/1311.4821','Feldman, Perkins and Vempala, 2018 revision. Planted models and the recovery question.')
cite(683,'Lock Lab Note 17 · The proof rule for safe moves','https://github.com/helenristov/pnp-lab/blob/8c4a30269f8fe97ae03b07d02e62ebfed6d62f82/experiments/safe-moves/PROOFS.md','Also used here, Note 18, Many exceptions, few choices? Its reference data are included.')
finish()
c.save()
