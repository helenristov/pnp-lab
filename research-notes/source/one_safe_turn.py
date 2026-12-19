"""Regenerate the illustrated note with ReportLab and the specified open fonts."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from typeset import prepare

dest = prepare("One-Safe-Turn.pdf")
c=Canvas(str(dest),pagesize=(612,792),pageCompression=1)
c.setTitle('One safe turn | Conditional repairs in 3-SAT')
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
    text(48,39,'BOOLEAN LOCK LAB   /   RESEARCH NOTE 08',9.0,'M',teal)
    text(564,39,sect.upper(),9,'M',slate,'right');line(48,51,564,51)
    text(47,92,title,25 if len(title)<34 else 23,'LB')
    p(48,107,desc,516,12.3,17.3,slate,149)
    line(48,747,564,747)
    text(48,767,'DEC 2026     /     EXPLORATORY STUDY     /     PREPARED WITH CHATGPT',8,'M',slate)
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
            if pdfmetrics.stringWidth(s,font,sz)>w-17:print('check width',pg,s)
            text(x+(w-10 if i in right else 10),y+lh*.5+sz*.34,s,sz,font,teal if j in hi else ink,'right' if i in right else 'left')
            x+=w
        y+=lh
    line(48,y,48+total,y)
    return y
def grid(x,y,start,sz,colors,base=white,basecol=dark):
    for j in range(9):
        a,b=x+(sz+3)*(j%3),y+(sz+3)*(j//3)
        col=colors.get(j+start,base)
        rect(a,b,sz,sz,col,4)
        text(a+sz/2,b+.64*sz,str(start+j),sz*.41,'M',ink if col in [mint,amber,white,pale] else basecol,'center')
def box(y,title,txt,height=77):
    rect(48,y,516,height,pale,8)
    text(62,y+22,title,12.4,'SB',teal)
    p(62,y+30,txt,487,10.8,14,ink,y+height-4)
def end():c.showPage()
header(1,'Main result','One safe turn','Can we fix a dial before finding a working combination? On two constructed 3-SAT locks, the answer is yes. The number of other dials we need to read can be proved exactly.')
rect(48,156,516,203,ink,10)
text(66,180,'27 DIALS    /    81 CLAUSES    /    1,221 WORKING KEYS',9.6,'M',mint)
for j in range(3):grid(67+168*j,195,9*j+1,35,{1:mint,21:mint,24:mint,18:amber},'#29505A',white)
rect(68,327,10,10,mint,2);text(85,336,'Read dials 1, 21 and 24',10.5,'S',white)
rect(284,327,10,10,amber,2);text(301,336,'Set dial 18 to 1',10.5,'S',white)
h(391,'How can a turn be safe without a key?')
p(48,403,'Imagine that someone has a working key but will not show it to us. We give them a rule that turns their key into one with dial 18 on. If the rule works for every possible key, we can safely commit to 18 being on, even before we know any other setting.',limit=467)
p(48,471,'The rule reads three other dials, leaves them unchanged and uses their values to decide which bits to flip. The three readings are hypothetical. Our solver checks all eight cases and commits just the target dial.',limit=529)
table(540,['Lock','Working keys','Fewest dials read','Keys left after the turn'],
      [('18 dials','92','1','60'),('27 dials','1,221','3','864')],[102,110,138,166],lh=26,right=(1,2,3),hi=(1,))
box(641,'What the minimum means','The minimum applies to one fixed flip pattern per reading of a fixed set of unchanged dials. Other algorithms can use different information. The 27-dial lock even accepts the all-zero key. Its value is as a test of the repair rule.',83)
end()
header(2,'Discovery','A turn found from the clauses','We designed this test after inspecting the solutions. In a new run, the program used the clauses alone to set dial 1 on. It left the second nine-dial grid unchanged.')
for i,(tag,bits) in enumerate([('0',[1,3,5,6,7,8]),('1',[1,2,7,8])]):
    x=48+264*i
    rect(x,157,252,155,bg,8)
    text(x+13,178,'IF DIAL 4 IS '+tag,10,'M',teal)
    grid(x+13,189,1,31,{**{j:mint for j in bits},1:amber,4:dark},white,white)
    text(x+125,209,'Flip these dials',10.7,'SB')
    text(x+125,229,'1, 3, 5, 6,' if i==0 else '1, 2, 7, 8',11,'M',teal)
    if i==0:text(x+125,244,'7, 8',11,'M',teal)
    text(x+125,273,'Keys changed',9.7,'S',slate)
    text(x+125,292,'24' if i==0 else '8',14,'SB')
p(48,325,'Only keys with dial 1 off need a change. The 60 keys with dial 1 already on stay as they are. The other 32 map into those 60. Several old keys may lead to the same result.',limit=375)
h(393,'Why the algorithm proposes these flips')
p(48,407,'Each row and column of a grid must contain an even number of ones. Four ordinary three-literal clauses exclude the four odd patterns on each triple. Extra clauses connect the dials. Flipping an even number in each row and column keeps all parity checks intact.',limit=473)
p(48,476,'The program groups clauses by their variables, detects parity tables and solves the corresponding linear equations over bits. It tries each basis vector and each pairwise sum. On this lock, eight basis vectors yield 36 candidate flip patterns.',limit=536)
h(559,'How it checks the other clauses')
p(48,571,'For every clause a flip could change, assume the old key satisfies the formula but the new clause fails. A flipped literal must have been true and an untouched one false. The program requires a contradiction for each such assumption. If any check is inconclusive, it skips the pattern.',limit=634)
box(644,'What actually ran','The first move took 460 calls to the inference routine without any call producing a complete key. Six flip decisions interleaved with repairs produced 101000101101000101 in 1,302 calls. Direct search took eight calls.',82)
end()
header(3,'Certificate','The eight cases for dial 18','In the 27-dial example, every row and column of three grids has even parity. Nine more clauses link the grids. The following table is a certificate for one safe setting.')
p(48,154,'If dial 18 is already on, leave the key alone. Otherwise read dials 1, 21 and 24 in that order. Reverse every bit listed in the matching row. All rows include dial 18, and none changes a dial that was read.',limit=218)
rows=[('000','11, 12, 17, 18','66'),('001','11, 12, 17, 18','72'),('010','11, 12, 17, 18, 19, 20, 22, 23','69'),('011','11, 12, 17, 18, 19, 20, 22, 23','39'),('100','2, 3, 4, 6, 7, 8, 11, 12, 17, 18, 22, 23, 25, 26','13'),('101','10, 12, 13, 14, 17, 18','36'),('110','10, 12, 16, 18','48'),('111','14, 15, 17, 18, 22, 23, 25, 26','14')]
table(219,['Reading','Dials to flip when dial 18 is off','Keys changed'],rows,[73,350,93],lh=23.5,sz=9.7,mono=(0,1),right=(2,),hi=(0,))
p(48,445,'For example, the all-zero key has reading 000. Flipping dials 11, 12, 17 and 18 turns on four corners of a rectangle in the middle grid. Every affected row and column still has even parity.',limit=497)
h(518,'Why this proves the setting is safe')
p(48,531,'Let S be the set of working keys. For each reading g, let m(g) be its flip pattern. The circled plus means XOR, the operation that flips exactly the designated bits.',limit=574)
rect(48,578,516,39,ink,6)
text(306,603,'x ∈ S  and  x₁₈ = 0    ⇒    x ⊕ m(g) ∈ S  and  (x ⊕ m(g))₁₈ = 1',12,'D',mint,'center')
p(48,630,'The 357 keys with dial 18 off all map into the 864 keys with it on. This proves that at least one solution survives whenever the starting formula has a solution.',limit=670)
p(48,677,'<b>Discovery and checking have different costs.</b> An exhaustive analysis found this table. A separate checker used only the clauses and the table to derive 188 contradictions. It also rejected a deliberately damaged row.',516,10.8,14.5,slate,736)
end()
header(4,'Minimality','Why fewer readings fail','We tested every target dial, both desired values and every subset of the other dials as possible readings. The argument below applies only to the stated flip rule.')
h(170,'A finite test for every possible flip pattern')
p(48,183,'Fix a target, a desired value and a group of dials to read. Within one reading, let A contain the keys needing a change and B those already at the desired value. A single flip pattern must carry all of A into B. Two observations make the test exact.',limit=238)
p(48,245,'<b>1. Count the keys.</b> Flipping the same bits twice restores the input, so a fixed flip maps different inputs to different outputs. If A is larger than B, the rule fails. Adding more readings only splits that group. At least one smaller group must still have a deficit.',limit=307)
p(48,314,'<b>2. Test all remaining choices.</b> Pick a single key a in A. Any successful pattern takes a to some b in B. The pattern is then exactly a XOR b. Try each b and check every key in A. A reading with no source keys needs no repair.',limit=376)
table(385,['Dials read','Target and reading-set choices','Choices that work'],[
    ('0','54','0'),('1','1,404','0'),('2','17,550','0'),('3','140,400','3'),('All sizes, 0 to 26','3,623,878,656','1,201,192')],[134,220,162],lh=23.4,right=(1,2),hi=(3,))
p(48,540,'There are 54 choices of target dial and desired bit. Each has 26 other dials that could be read. Each choice counts once, even when more than one table works for that choice.',limit=591)
h(612,'Two independent checks')
p(48,625,'One C++ implementation pruned 3,620,692,644 choices by counting. It rejected another 1,984,820 by testing translations. A second grouped equivalent readings using the parity structure and checked 5,805,000 groups with their multiplicities. Both returned the same total and minimum.',limit=693)
p(48,697,'The proof uses complete solution sets on these finite examples. This exhaustive discovery procedure can grow exponentially with the input.',516,10.5,14,slate,737)
end()
header(5,'Experiments','The solver was finding keys','A failed attempt to prove a branch impossible sometimes produced a complete key. The old routine reported only that the proof failed. Saving that key changed the outcome.')
h(170,'The same 120 recorded stopping points')
p(48,183,'The earlier repair stage found 29 keys and proved four locks impossible. It left 87 undecided. Every one of those 87 had produced a key during a proof attempt. The revised routine restores prior choices, fills unused dials with zero and verifies every original clause before returning a key.',limit=249)
table(258,['Method','120 saved cases','100 new cases'],[
 ('Repairs, then pair trials','120  /  164,354','99  /  173,632'),
 ('Keep a verified key immediately','120  /  33,759','100  /  66,665'),
 ('Unrestricted direct search','120  /  1,117','100  /  1,209')],[238,139,139],lh=25.5,right=(1,2),hi=(1,),mono=(1,2))
p(48,368,'Each cell gives decisions / calls to P2. P2 propagates forced values, then tries each unassigned bit both ways with unit propagation. When one setting contradicts the clauses, it commits the other and repeats. Calls vary in cost. These are not time measurements.',516,10.5,14.3,slate,420)
p(48,430,'Keeping keys cut calls by 79.5% on the saved cases. The new sample used 100 unfiltered 64-dial formulas with 256 distinct signed triples each, seed 321947. It yielded 92 keys and eight impossibilities. Direct search used the fewest calls in both comparisons.',limit=490)
h(512,'What the two repair tests added')
p(48,525,'To isolate their mathematical effect, we deliberately ignored incidental keys and tried two rules on the same 87 stalls. After each new turn we resumed the earlier repair procedure. A separate exhaustive audit checked all 356 accepted turns.',limit=582)
table(593,['Rule','First move','Moves checked','Locks finished'],[
 ('Two overwrites selected by a dial','79','202','55'),('Repair a clause only if it breaks','73','154','18')],[229,83,107,97],lh=23,right=(1,2,3),sz=10)
p(48,677,'These two groups overlap. The first rule proved a move in just four cases before its own probes saw a key. The second did so in 13. The earlier proof routine had already encountered a key in all 87 cases.',516,10.7,14.5,slate,734)
end()
header(6,'Proof boundary','What a general proof still needs','The experiments establish that some safe settings admit short, checkable certificates. A general decision procedure must also find a route forward on every input.')
h(170,'A useful reduction')
p(48,184,'Start with any 3-SAT instance H. Introduce a switch s and a fresh variable y for each clause. Replace each clause with the following pair, using a different y each time.',limit=222)
rect(48,231,516,49,ink,6)
text(306,261,'(a ∨ b ∨ c)     ↦     (¬s ∨ a ∨ y) ∧ (¬y ∨ b ∨ c)',14,'D',mint,'center')
p(48,294,'<b>When s is off,</b> setting every y to zero satisfies both clauses, whatever the original dials do. A known working key is available immediately.',limit=335)
p(48,344,'<b>When s is on,</b> a true a lets us set y to zero. If a is false, y must be one and either b or c must be true. Thus the on branch works exactly when H has a solution.',limit=388)
p(48,393,'A general test for whether this particular switch can safely be turned on would decide arbitrary 3-SAT. An algorithm free to choose a different dial can evade this one test. It still has to keep making progress as the formula shrinks.',limit=453)
box(464,'The missing theorem','Find some safe unset bit for every satisfiable remainder in deterministic polynomial time, with a polynomial bound on impossible inputs too. Repeating that choice at most once per dial and verifying the final key would decide 3-SAT. Its NP-completeness would then imply P = NP.',92)
h(584,'Reproduction and related work')
p(48,595,'Start with <b>python demo.py</b> for the 18-dial discovery and <b>python verify27.py</b> for the eight-row proof. The accompanying archive contains the cases, checks and complete audit instructions. The study makes no claim of priority for conditional repairs.',516,10.7,14.3,slate,646)
links=[
('Boolean Lock Lab · Note 07 and original cases','https://github.com/helenristov/pnp-lab/tree/main/experiments/proof-gaps'),
('Bordeaux, Cadoli and Mancini · A Unifying Framework for Structural Properties of CSPs','https://cse.unl.edu/~choueiry/Documents/Bordeaux-Cadoli-Mancini-JAIR2008.pdf'),
('Heule, Kiesl and Biere · Short Proofs Without New Variables','https://www.cs.cmu.edu/~mheule/publications/spr.pdf'),
('Trevisan · Computational complexity notes, 3-SAT and Cook’s theorem','https://theory.stanford.edu/~trevisan/notes/complexitynotes01.pdf'),
('Clay Mathematics Institute · P versus NP','https://www.claymath.org/millennium/p-vs-np/')]
for i,(s,url) in enumerate(links):
    y=663+15*i
    text(48,y,str(i+1).zfill(2),8.6,'M',slate)
    text(69,y,s,9.5,'S',teal)
    c.linkURL(url,(67,792-y-3,564,792-y+10),relative=0,thickness=0)
end()
c.save()
