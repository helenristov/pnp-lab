"""Regenerate the illustrated note with ReportLab and the specified open fonts."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from typeset import prepare

from pathlib import Path
import csv

root=Path(__file__).resolve().parents[2] / 'benchmarks' / 'unified'
def records(rel):
    with (root/rel).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))
rows={(t['suite'],t['mode']):t for t in records('results/summary.csv')}
stress={int(t['groups']):t for t in records('results/stress.csv') if t['layout']=='linked'}
assert len(stress)==17 and stress[16]['splits']=='65535' and stress[16]['new_splits']=='0'
base=rows['Published set','restart']
full=rows['Published set','unified']
assert int(full['locks'])==2160 and base['splits']=='11105' and full['splits']=='10137'
assert full['proof_splits']=='8848' and rows['Bridge','unified']['algebra_only']=='100'
urlbase='https://github.com/helenristov/pnp-lab/'
lab=urlbase+'tree/main/benchmarks/unified'
blob=urlbase+'blob/main/'

dest = prepare("LockLab-Unified.pdf")
c=Canvas(str(dest),pagesize=(612,792),pageCompression=1,invariant=1)
c.setTitle('How many choices remain? | Boolean Lock Lab')
c.setSubject('Unified solver, signed substitution and a conditional bound for Boolean locks')
c.setCreator('Boolean Lock Lab / Research note 13')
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
    text(48,39,'BOOLEAN LOCK LAB   /   RESEARCH NOTE 13',9.0,'M',teal)
    text(564,39,sect.upper(),9,'M',slate,'right');line(48,51,564,51)
    text(47,92,title,25 if len(title)<34 else 23,'LB')
    p(48,107,desc,516,12.3,17.3,slate,149)
    line(48,747,564,747)
    text(48,767,'15 DEC 2026    /     EXPLORATORY STUDY     /     PREPARED WITH CHATGPT',8,'M',slate)
    text(564,767,'%02d  /  06'%n,9,'M',teal,'right')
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


def row_of_keys(y,label,keys,colour):
    text(48,y+12,label,11,'SB')
    for i in range(32):
        rect(136+12.4*i,y,10.1,16,colour if i in keys else grey,2)
    text(558,y+12,str(len(keys)),11,'M',teal if keys else '#A54A2E','right')


header(1,'Results in brief','How many choices remain?',
       'A Boolean lock is a list of clauses. Each dial is a bit. Every clause must hold for the lock to open. When can a solver prove that a choice has no effect on the answer?')
rect(48,161,516,103,dark,8)
text(63,182,'LOCKLAB UNIFIED    /    THREE SEPARATE TESTS',9,'M',mint)
num(63,220,'2,160','standard locks decided')
num(245,220,'100','linked locks by algebra')
num(404,220,'65,535','splits avoided on one lock')
h(300,'Two clues, eight keys each')
small(313,'Each row below marks which of 32 possible keys pass a set of rules on five dials. The third row shows their intersection. The first two rows never overlap.',354)
parity=set()
links=set()
changed=set()
for i in range(32):
    a,b,u,v,w=map(int,f'{i:05b}')
    if a^b^u==0 and a^b^v==1:parity.add(i)
    if u==v==w:links.add(i)
    if u==w and v!=w:changed.add(i)
assert len(parity)==len(links)==8 and not parity&links and len(parity&changed)==4
row_of_keys(366,'Parity',parity,teal)
row_of_keys(392,'Links',links,'#694E98')
row_of_keys(418,'Both',parity&links,teal)
note(444,'Keys run from 00000 on the left to 11111 on the right. The solver can derive the conflict directly.',471)
mathbar(477,'x₁ ⊕ x₂ ⊕ x₃ = 0      and      x₁ ⊕ x₂ ⊕ x₄ = 1',13.6)
small(534,'Adding the equations modulo two cancels dials 1 and 2. Dials 3 and 4 must differ. The links say both equal dial 5. Together the rules imply that 0 equals 1. The lock is impossible.',595)
small(600,'Change the second link so that dial 4 differs from dial 5. Both clues now agree. Choose the first two dials freely and the remaining three follow.',648)
row_of_keys(656,'New overlap',parity&changed,teal)
url(48,699,'Open the solver and interactive example',lab)
note(711,'Exploratory research prepared with ChatGPT. The results leave the general P versus NP question open.',735)
end()

header(2,'Method','How the solver shares clues',
       'LockLab Unified implements selected methods from Notes 1 to 12 in one search. Every deduction comes from the input clauses. No external SAT engine participates.')
def step(num,y,title,content):
    rect(48,y,30,30,teal,6)
    text(63,y+20,str(num),13,'M',white,'center')
    text(94,y+12,title,13.2,'SB',teal)
    p(94,y+21,content,470,11.15,15,ink,y+81)
step(1,165,'Find linear equations and links','Four clauses can exclude every triple of one parity. Paired clauses can also hide an equality or an opposition. Combine these facts by elimination modulo two.')
step(2,250,'Keep the equations active','Test the first candidate against every clause. If it fails, keep the equations. Recompute forced bits after trial assignments and propagate them through the ordinary clauses.')
step(3,335,'Look at both settings','A contradiction rules out that setting. If both trials force the same bit, keep it. If they force opposite bits, the solver can learn a signed link at the root. Check any complete key found along the way.')
step(4,420,'Certify a safe move','Test whether changing one dial, overwriting a group or flipping selected bits preserves a key. A conditional repair may read up to two other dials. Limit speculative refutations to 32 calls per lock.')
step(5,505,'Finish the decision','An inconclusive repair leaves both possibilities open. Branch until a verified key appears or both sides fail. A cap on repair work does not cap the rest of the search.')
box(600,'A nine-dial trace','The first candidate fails. Three parity equations stay active. The solver learns that dials 3 and 4 match, certifies dial 6 can be set to one, then verifies 101101001. It uses 26 trial calls and one repair check. The main search makes zero splits, compared with two in Restart.',100)
url(48,724,'Inspect the 30 clauses',blob+'benchmarks/unified/examples/mixed.cnf')
url(228,724,'Read the solver code',blob+'benchmarks/unified/locklab.cpp')
end()

header(3,'Controlled comparison','Did extra rules save work?',
       'This study compared the published baseline with five settings of one new engine. The 2,160 standard inputs and 100 specially linked inputs are reported separately.')
items=[]
def count(x):return f'{int(x):,}' if x else '–'
def ms(row,col):return f'{float(row[col]):.3f}'
for key,name in [('published','Parity + Direct'),('restart','Restart'),('retain','Retain parity'),
                 ('local','Local links'),('links','Shared links'),('unified','Unified with repairs')]:
    a,z=rows['Published set',key],rows['Bridge',key]
    items.append([name,ms(a,'median_ms'),count(a['splits']),ms(z,'median_ms'),count(z['splits']),z['algebra_only']])
table(165,['Method','Std. ms','Std. splits','Link ms','Link splits','Algebra*'],items,
      [126,70,83,73,85,79],lh=24,sz=10.1,mono=(1,2,3,4,5),right=(1,2,3,4,5),hi=(5,))
note(342,'* Linked inputs decided by initial algebra, out of 100. Times are medians of five-run case medians. Main splits count each input once. The original adapter did not log main splits.',386)
sub(408,'The control that changes the interpretation')
small(421,'Unified took 0.347 ms against 0.888 ms for the older implementation. That 2.56-fold ratio includes a C++ rewrite. Compared with Restart in the same engine, Unified made 8.7% fewer main splits but took 9.8% longer at the median. It also made 8,848 splits inside repair attempts.',486)
sub(502,'Where integration paid off')
small(515,'Across the 100 linked controls, local implications already removed every main split, using 124 trial settings. Sharing the links with algebra removed those trials too. The 50 compatible locks yielded keys and the 50 incompatible locks yielded contradictions.',576)
sub(594,'How did the earlier misses fare?')
small(606,'All 720 historical decisions matched. Of the 130 missed-repair examples, every one yielded a key. The solver committed a repair on 15 of them. Finding a key does not show that changing one particular dial preserves every working key.',666)
note(673,'Six configurations, five shuffled rounds on one core, 67,800 calls. No deadline penalty. Timing includes conversion, solving and producing an answer. Compiling and independent grading are excluded.',711)
url(48,730,'Component study',lab)
url(222,730,'Historical replay',blob+'benchmarks/unified/results/history.csv')
url(397,730,'Summary tables',blob+'benchmarks/unified/results/summary.csv')
end()

header(4,'Independent competitors','Ten configurations, one protocol',
       'This separate run puts five LockLab configurations and five external solvers on the same clock. All received identical clauses and the same one-second limit.')
names={'unified':'LockLab Unified','direct':'LockLab Direct','xor-direct':'Parity + Direct',
       'repairs':'LockLab Repairs','xor-repairs':'Parity + Repairs','minisat22':'MiniSat 2.2',
       'glucose42':'Glucose 4.2.1','cadical300':'CaDiCaL 3.0.0','cms':'CryptoMiniSat 5.18.1','kissat404':'Kissat 4.0.4'}
scores=records('competition/results/summary.csv')
ranked=sorted((x for x in scores if x['group']=='All'),key=lambda x:float(x['par2_mean_ms']))
assert len(ranked)==10 and all(x['cases']=='2160' for x in ranked)
ranks=[r['solver'] for r in ranked]
pos=ranks.index('unified')
assert ranked[pos]['solved_all']=='2160' and pos==0
vals=[[str(i),names[x['solver']],count(x['solved_all']),count(x['unknown_cases']),count(x['timeout_cases']),ms(x,'par2_mean_ms')] for i,x in enumerate(ranked,1)]
table(158,['Rank','Configuration','Solved','Unknown','Timeout','PAR-2 ms'],vals,
    [45,177,65,73,74,82],lh=22,sz=10.3,mono=(0,2,3,4,5),right=(0,2,3,4,5),hi=(pos,))
note(413,'Solved means correct in every round. Unknown and Timeout count affected locks. Mean PAR-2 averages every call and assigns 2,000 ms to each timeout or unknown. Lower is better.',457)
h(481,'Where the ranking comes from')
small(495,f'Unified ranked <b>{pos+1} of 10</b> at <b>{ms(ranked[pos],"par2_mean_ms")} ms</b> mean PAR-2. It returned 1,095 verified keys and 1,065 correct impossibility decisions per round. The suite includes 2,000 random SATLIB inputs, 80 parity locks and 80 mixed locks.',563)
small(571,'Five shuffled rounds produced 108,000 timed calls on one core. Workers had a 1 GiB address-space limit. Timing includes input adaptation, solving and key extraction. Unified also checks its key inside its wrapper. Independent grading and builds are outside timing.',638)
small(647,'Glucose had the lower median on 2,090 of 2,160 locks. On 40 impossible parity locks, Unified averaged 0.201 ms versus 10.900 ms for Glucose. Excluding those 40 places Unified third at 0.476 ms, behind MiniSat at 0.266 ms and Glucose at 0.297 ms.',705)
url(48,727,'Rankings and scorecard',lab+'/competition')
url(266,727,'Sensitivity check',blob+'benchmarks/unified/competition/sensitivity.py')
url(438,727,'Verification code',blob+'benchmarks/compare_unified.py')
end()

header(5,'Controlled counterexample','An easy contradiction, repeated',
       'Use five dials. Require every triple to contain both a zero and a one. At least three of five bits must agree, so these 20 clauses already rule out every key.')
sub(174,'Add groups that have no bearing on the contradiction')
small(188,'Each extra group contains four dials that must agree. Its two settings are 0000 and 1111. In a second layout, redundant clauses join the groups to the core. Both layouts produce the same counts.',246)
test=[]
for k in [0,3,4,8,12,16]:
    z=stress[k]
    test.append([str(k),z['n'],z['m'],count(z['splits']),z['new_splits']])
table(254,['Groups','Dials','Clauses*','Original splits','After substitution'],test,[73,70,95,135,143],lh=21,sz=10.3,mono=(0,1,2,3,4),right=(0,1,2,3,4),hi=(5,))
note(413,'* Clause counts refer to the connected layout. We tested both layouts from zero through 16 groups.',443)
mathbar(447,'S(0) = 0       S(j) = 1 + 2S(j − 1)       S(k) = 2ᵏ − 1',13.7)
small(505,'For k at least 3, the scoring rule tries every group before uncovering the contradiction. Each split leaves two copies of the same remaining task. With n = 5 + 4k dials, adding four dials doubles the number of leaves. This exact split count depends on the search policy used here.',567)
sub(592,'The potential breakthrough to test')
small(605,'Knowing four dials agree still leaves a choice. Substituting one representative makes every added clause automatically true. At 69 dials, 228 clauses shrink to 20. No main splits remain. Preprocessing, 14 trials and six repair checks still cost work.',662)
note(670,'This separate pass changed none of the 2,160 benchmark inputs. Both versions made 10,137 main splits there. The timed solver on pages 3 and 4 did not use this pass.',709)
url(48,728,'Exact counting argument',blob+'benchmarks/unified/bound.md')
url(297,728,'All 34 stress records',blob+'benchmarks/unified/results/stress.csv')
end()

header(6,'Conditional result','What a polynomial bound needs',
       'Pursue the bound mathematically. Use Unified to test each proposed rule and find counterexamples. Count the work spent discovering the rule, including failed attempts.')
sub(170,'Earlier bounds')
small(184,'Note 9 found that exactly 2(n − 1)/5 readings suffice in the worst case for its family of conditional flips. It counts information used to apply a rule. Note 12 found logarithmic proof depth on a chain and a linear worst-case bound in its restricted proof system.',256)
sub(267,'A sufficient condition for a complete decision')
small(281,'Let N be the encoded input length. Suppose a polynomial-time procedure leaves r free bits whose assignments cover the decision. Each assignment must be checkable in polynomial time, including reconstructing a key or rejecting that candidate.',345)
mathbar(355,'T(N) ≤ poly(N) · 2ʳ        r ≤ c log₂ N    ⇒    2ʳ ≤ Nᶜ',14)
small(412,'For fixed c this would give polynomial time. The guarantee must cover impossible inputs too. No proof shows that every 3-SAT instance admits such a reduction.',462)
sub(480,'Independent pieces can be solved separately')
small(494,'In a piece with v active dials and consistent equations of rank q, the affine space has v − q free bits. Ten independent pieces with ten free bits each need at most 10 × 1,024 = 10,240 local checks. Joint enumeration would allow 2<super>100</super> settings.',554)
small(564,'When a piece still has many choices, look for a constant number of shared dials whose removal halves its largest part. Try their settings and solve the resulting pieces separately. If every remainder admits this step or has only logarithmically many free bits, the total work is polynomial under the conditions in the linked argument.',649)
note(663,'The next test is to measure how often discovery exposes this structure and to seek counterexamples. A failure of one strategy leaves other approaches to P versus NP open.',707)
url(48,729,'Note 9',blob+'research-notes/Safe-Turn-Bounds.pdf')
url(133,729,'Note 12',blob+'experiments/depth/proofs.md')
url(231,729,'Full conditional argument',blob+'benchmarks/unified/bound.md#the-bound-worth-extending')
url(448,729,'References',blob+'README.md#research-references')
end()
c.save()
