"""Render Note 07 against the checked-in key table. See research-notes/source/README.md."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
import csv
import os

papers=Path(__file__).resolve().parents[1]
src=papers.parent / 'experiments/proof-gaps/results'
with (src / '41-Lock-Keys.csv').open(encoding='utf-8', newline='') as file:
    rows=list(csv.DictReader(file))
assert len(rows)==41 and sum(t['depth2_status']=='SAT' for t in rows)==22
assert sum(int(t['repair_then_pair_calls']) for t in rows)==74150
assert sum(int(t['direct_calls']) for t in rows)==433
trace=next(t for t in rows if t['sample']=='65' and t['n']=='64')
assert trace["final_pair"]=="17=0 21=1"
fonts = {}
for path in [Path(os.environ.get("PNP_FONTS", papers / "fonts")), Path("/usr/share/fonts/truetype")]:
    if path.is_dir():
        for file in sorted(path.rglob("*.ttf")):
            fonts.setdefault(file.name, file)
for name, variants in {
    "L": ("Lato_400Regular.ttf", "Lato-Regular.ttf"),
    "B": ("Lato_700Bold.ttf", "Lato-Bold.ttf"),
    "S": ("Lora_400Regular.ttf", "Lora-Regular.ttf"),
    "SB": ("Lora_700Bold.ttf", "Lora-Bold.ttf"),
    "M": ("DejaVuSansMono.ttf",),
    "D": ("DejaVuSans.ttf",),
}.items():
    path = next((fonts[f] for f in variants if f in fonts), None)
    if path is None:
        raise FileNotFoundError(f"Missing {' or '.join(variants)}. See research-notes/source/README.md")
    pdfmetrics.registerFont(TTFont(name,str(path)))
build = papers / "build"
build.mkdir(exist_ok=True)
pdfmetrics.registerFontFamily('L',normal='L',bold='B',italic='L',boldItalic='B')
W,H=612,792
c=canvas.Canvas(str(build/'Examining-41-Locks.pdf'), pagesize=(W,H),invariant=0)
c.setTitle("Where the 41 locks stalled")
c.setAuthor("Boolean Lock Lab")
c.setCreator('Boolean Lock Lab')
c.setSubject("A follow-up to Finding Safe Choices in 3-SAT")
ink='#132C3B'; teal='#006D64'; plum='#783A5F'; pale='#E6F4EF'; cloud='#EFF3F6'; gray='#405A6A'; line='#CEDBDD'; white='#FFFFFF'
X=46; R=566; A=520
def col(code):return colors.HexColor(code)
def box(x,y,w,h,color):
    c.setFillColor(col(color));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def txt(x,y,s,font='L',sz=11,cl=ink,align='left'):
    c.setFont(font,sz);c.setFillColor(col(cl))
    getattr(c,{'right':'drawRightString','left':'drawString','center':'drawCentredString'}[align])(x,H-y,s)
def para(y,s,x=X,w=A,sz=11.45,lead=15.7,cl=ink,limit=None):
    q=Paragraph(s,ParagraphStyle('p',fontName='L',fontSize=sz,leading=lead,textColor=col(cl),splitLongWords=0,spaceBefore=0,spaceAfter=0))
    _,height=q.wrap(w,H)
    if limit and height+y>limit: print("overlap",i,round(y+height-limit,2),s[:45])
    q.drawOn(c,x,H-y-height)
    return y+height
def h(y,s):
    txt(X,y,s,'B',15.4,ink)
def sub(y,s):
    txt(X,y,s,'B',9.5,teal)
def begin(p,key,title):
    global i
    i=p
    c.bookmarkPage(str(p));c.addOutlineEntry(title,str(p),level=0)
    for j,value in enumerate([9,5.5,9]):box(X+6*j,38-value,3.4,value,teal)
    txt(69,37,'BOOLEAN LOCK LAB','B',9.2,ink)
    txt(R,37,'FOLLOW-UP STUDY     /     13 DEC 2026','B',8.6,gray,'right')
    box(X,49,A,.8,line)
    sub(74,f'0{p}    /    {key}')
    txt(X,111,title,'SB',24.4,ink)
def end():
    box(X,744,A,.8,line)
    txt(X,763,'Where the 41 locks stalled     /     Follow-up to Note 06','L',9.3,gray)
    txt(R,763,f'{i}     /     5','B',9.5,teal,'right')
    c.showPage()
def table(y,labels,values,widths,highlight=-1,row=24,size=10.6):
    assert sum(widths)==A
    for idx,r in enumerate([labels]+values):
        highlight_this=idx==highlight
        box(X,y,A,row,ink if idx==0 else pale if highlight_this else cloud if idx%2==0 else white)
        x=X
        for j,(v,w) in enumerate(zip(r,widths)):
            font='B' if not idx or highlight_this else 'L'
            scale=size if idx else size-0.6
            if pdfmetrics.stringWidth(str(v),font,scale)>w-13:print('column width',i,v)
            txt(x+8 if not j else x+w-8,y+row*.5+3.6,str(v),font,scale,white if not idx else teal if highlight_this else ink,'left' if not j else 'right')
            x+=w
        y+=row
    box(X,y,A,.7,line)
    return y
def link(x,y,title,url,sz=10.4):
    txt(x,y,title,'B',sz,teal)
    ww=pdfmetrics.stringWidth(title,'B',sz)
    c.linkURL(url,(x,H-y-2,x+ww,H-y+sz),relative=0)
    return ww
GH='https://github.com/helenristov/pnp-lab/tree/bf498686eb1c2b995107d9c859a18e7ace9a37a7/experiments/branch-repair'
begin(1,'FINDINGS','Where the 41 locks stalled')
para(128,'<b>All 41 now have verified keys.</b> A stronger proof test found a safe first move on every lock. Repeating the rule finished 22. For the remaining 19, trying pairs of dials and following the consequences produced complete keys.',sz=12.6,lead=17.4,limit=189)
sub(208,'WHAT EACH METHOD FINISHED FROM THE SAME 41 STOPPING POINTS')
for j,(name,count) in enumerate([('Original method',0),('Stronger repairs',22),('Pair trials alone',30),('Repairs followed by pairs',41)]):
    y=234+j*26
    txt(X,y,name,'B',10.7)
    box(200,y-9,305,9,cloud)
    if count:box(200,y-9,305*count/41,9,teal if j==3 else '#559991')
    txt(R,y,f'{count} / 41','B',10.9,teal if j==3 else ink,'right')
para(328,'A lock counts as finished only when a complete key passes the original clauses. The two methods overlapped on 15 locks. Four yielded keys only when we combined the methods in that order.',sz=10.3,lead=13.8,cl=gray,limit=374)
h(393,'Why these cases were selected')
para(404,'Note 06 left 74 older locks undecided. An exact check found that in 41 of them the algorithm had proposed at least one change that would turn every working key into another working key, or leave it unchanged. The old test could not prove this. The other 33 had no such proposal. We resumed each lock at the point where the old method stopped.',limit=476)
h(497,'Direct search made fewer calls')
table(510,['Method on the 41 locks','Keys','Calls to P2'],[
    ['Prove repairs with two extra levels per test',22,'58,059'],
    ['Try pairs without strengthening repairs',30,'139,232'],
    ['Prove repairs, then try pairs if needed',41,'74,150'],
    ['Search directly with no depth limit',41,'433']],[317,69,134],highlight=4,row=23)
para(637,'Direct search tries a dial, follows the consequences and backtracks if needed. It can stop at the first key. We counted calls to the same routine, P2, from the earlier stall, excluding the exact audit. Calls vary in cost. Direct search can still take exponential time in the worst case.',sz=10.9,lead=14.7,limit=694)
box(X,706,A,.7,line)
txt(X,726,'Main limitation','B',10.7,plum)
txt(X+82,726,'A five-dial lock with 18 valid keys defeats the combined rule. See page 4.','L',10.7)
end()
begin(2,'WORKED EXAMPLE','Lock 65 and the missing deduction')
para(128,'This 64-dial lock has 256 clauses and 175,524 keys. The original method could not commit even one dial. A single extra question about dial 18 proves that <b>dial 11 must be on</b>.',sz=12.2,lead=16.5,limit=174)
h(194,'Assume dial 11 is off. What can dial 18 be?')
box(46,210,A,108,cloud)
txt(306,232,'Trial setting     x11 = 0','M',11.2,ink,'center')
box(306,239,.8,10,gray);box(179,249,254,.8,gray)
for x,value in [(179,'0'),(433,'1')]:
    box(x,249,.7,9,gray)
    box(x-106,258,212,46,white)
    txt(x,275,'x18 = '+value,'M',10.8,ink,'center')
    txt(x,293,'Contradiction under P2','B',11.3,plum,'center')
para(331,'Both possible positions lead to a contradiction. Dial 11 cannot be off. The solver can prove this directly from the rules. The exact count serves only as a check.',limit=370)
h(391,'Three moves, then two dials together')
table(405,['Action taken in order','Keys left','Reason'],[
    ['Set dial 11 on','175,524','Every valid key requires it'],
    ['Set dial 42 off','175,488','36 old keys can be repaired'],
    ['Set dial 59 on','171,769','3,719 more keys can be repaired']],[172,94,254],row=26)
para(522,'The solver then stalled on 226 remaining clauses. Before the three moves, none of the 8,064 two-dial trials finished the original puzzle. Afterward, the 3,194th trial set <b>dial 17 off and dial 21 on</b>. Applying P2 satisfied every remaining clause. We filled unused positions with zeros.',limit=588)
box(X,596,A,60,pale)
txt(306,615,'VERIFIED KEY     /     DIAL 1 AT LEFT     /     256 OF 256 CLAUSES PASS','B',9.3,teal,'center')
txt(306,639,' '.join(trace['key'][j:j+8] for j in range(0,64,8)),'M',10.55,ink,'center')
para(672,'The proof of the first move and the printed key answer different questions. A working key shows that dial 11 can be on. Ruling out both values of dial 18 under the opposite assumption proves it must be on.',sz=10.9,lead=14.8,limit=735)
end()
begin(3,'METHOD AND EVIDENCE','What the extra proof can do')
para(128,'<b>P2</b> propagates rules that have only one remaining way to pass. It also tries each unset dial in both positions. If one position leads to a contradiction by propagation, it fixes the opposite position and starts again. It stops when it cannot infer anything else [1].',limit=189)
h(207,'Test the possible failure of a repair')
para(219,'Try one setting and gather the block of values that P2 derives. For each rule shortened by writing that block, assume the opposite trial setting and make every untouched alternative false. A contradiction proves that the change cannot break that rule in an old key [2].',limit=273)
para(278,'If P2 stalls on this test, choose the most frequent unset dial in the remaining rules. Try both positions, using the lower dial number to break ties. A proof needs a contradiction on <b>both</b> branches. Repeat up to the depth limit. After each accepted move, resume the original method and try stronger proofs only if it stalls again.',limit=351)
table(360,['Extra levels per test','First move','Complete key','P2 calls'],[
    ['0   /   original rule',0,0,'11,208'],['1',40,22,'53,128'],['2',41,22,'58,059'],
    ['3',41,22,'61,961'],['6',41,22,'69,295']],[196,96,120,108],highlight=3,row=22.5)
para(504,'There were 665 valid proposals across the 41 initial stalls. Depth two proved 397 of them, enough for one in each case. Depth six proved all 665 but still finished the same 22 locks. Each run takes the first justified move, in dial order with zero first.',sz=10.8,lead=14.4,cl=gray,limit=557)
h(578,'What stopped the other 19?')
para(590,'<b>18 had no valid next proposal.</b> At the new stopping point, every proposed overwrite broke at least one old key. We saved concrete examples of those failures. More proof depth alone cannot rescue a false claim. A different earlier move could lead to a different remainder.',limit=655)
para(658,'<b>One still had two valid proposals.</b> On lock 25 at size 64, a third split level could justify them. It still did not finish the lock. Adding a second independently chosen dial changed the search. For each of the 19, at least one pair let P2 satisfy all clauses directly.',limit=736)
end()
begin(4,'LIMITS AND CONTROLS','A lock the combined rule misses')
para(126,'Let K(a,b,c) mean that the three dials cannot all match. This requires one on and one off somewhere in the triple. Use two triples that share dial c.',limit=166)
box(X,176,A,66,cloud)
txt(306,201,'K(a,b,c) = (a ∨ b ∨ c) ∧ (¬a ∨ ¬b ∨ ¬c)','D',12.4,ink,'center')
txt(306,226,'F = K(a,b,c) ∧ K(c,d,e)','D',13,teal,'center')
para(254,'The lock has 18 working keys. For each value of c, the pair (a,b) has three allowed settings, as does (d,e). A single trial forces no other dial. Each proposed setting can spoil a working key. For example, <b>01001</b> opens the lock. Switching b off gives <b>00001</b>, which fails the first triple.',limit=308)
para(315,'Testing two dials in one triple leaves at most the shared bit fixed in the other. Testing one outer dial from each triple leaves both triples undecided. All 40 pair trials stall. The procedure correctly returns <b>UNKNOWN</b>. It cannot decide every instance of 3-SAT.',limit=374)
h(395,'Check on the other cases')
table(407,['Previously unresolved subset','Cases','Keys','Impossible'],[
 ['Older sample, missing proof',41,41,0],
 ['Older sample, no qualifying proposal',33,33,0],
 ['Later sample, missing proof',27,27,0],
 ['Later sample, no qualifying proposal',15,15,0],
 ['Later sample, no working key',4,0,4]],[294,64,61,101],row=20.8)
para(543,'These are the 120 stalls from two earlier samples. The combined procedure found 116 verified keys and proved four cases impossible. Unrestricted search also resolved all 120. We developed the pair test after looking at the stalls. This is a retrospective comparison at one clause density, with no independent prediction of performance on new inputs.',sz=10.7,lead=13.9,limit=610)
h(637,'A partial move can still be useful')
para(649,'Among the 19 remaining locks, an exact audit found 164 two-dial trials across 14 locks that could safely change a key without finishing the puzzle. The pair test accepts only complete keys. Can we recognize useful partial moves without looking up the keys?',limit=723)
end()
begin(5,'GENERALIZATION','Why one final pair can fall short')
para(128,'Repeat the same pattern with <b>m</b> pairs. Every pair shares the same dial c. All other dials are distinct. The lock has 2m + 1 dials and exactly <b>2 × 3<super>m</super></b> keys. Each pair has three choices once c is fixed.',limit=175)
box(X,183,A,40,cloud)
txt(306,208,'K(c, a₁, b₁) ∧ K(c, a₂, b₂) ∧ … ∧ K(c, aₘ, bₘ)','D',13,teal,'center')
h(249,'How many dials must we supply before P2 finishes?')
para(260,'<b>At least m + 1.</b> If a pair is untouched, neither of its dials is forced, even with c fixed. At least one dial per pair is necessary. With exactly one per pair and c unset, either value of c still works. Each untouched partner can also take either value in some completion. P2 has no forced move, and some clauses remain uncovered.',limit=339)
para(347,'<b>That many suffice.</b> Set c and the first dial of every pair to zero. All second dials must be one. This count applies to a single batch of guesses followed by P2, with no other inference.',limit=397)
table(408,['Pairs','Dials','Valid keys','Trials of two dials','Minimum guesses'],[
 ['2',5,18,'40 stalled',3],['3',7,54,'84 stalled',4],['4',9,162,'144 stalled',5],['5',11,486,'220 stalled',6]],[60,66,100,143,151],row=19.5)
h(530,'Keep the two dials if they settle every rule they touch')
para(541,'Set an outer pair to 01. Both clauses pass for either value of c. This is an <b>autarky</b> [5]. Remove the two clauses and repeat. This solves the whole family, including a 63-dial test. None of the 19 stalls on page 3 has such a two-dial move. The general P versus NP question remains open.',limit=607)
sub(613,'READING AND REPLICATION     /     LINKS ARE CLICKABLE')
link(X,633,'[1]  Gwynne & Kullmann, generalized unit propagation, Definition 4.3.','https://arxiv.org/pdf/1204.6529v5#page=17')
link(X,650,'[2]  Buss & Thapen, propagation and substitution redundancy, Definitions 1.12 and 1.13.','https://lmcs.episciences.org/7400/pdf#page=8')
link(X,667,'[3]  Bordeaux, Cadoli & Mancini, fixability and its complexity, Theorem 4.','https://arxiv.org/pdf/1401.3430#page=12')
link(X,684,'[4]  Boolean Lock Lab, Note 06 code and original traces at commit bf49868.',GH)
link(X,701,'[5]  Kullmann & Marques-Silva, Computing maximal autarkies with few and simple oracle queries.','https://arxiv.org/abs/1505.02371')
txt(X,725,'Run demonstrate.py for lock 65 and family.py for the examples on this page.','L',10,gray)
end()
c.save()
