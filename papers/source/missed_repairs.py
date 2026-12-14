"""Regenerate the illustrated note with ReportLab and the specified open fonts."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from typeset import prepare

dest = prepare("The-130-Missed-Repairs.pdf")
c=Canvas(str(dest),pagesize=(612,792),pageCompression=1)
c.setTitle('The 130 missed repairs | Boolean Lock Lab')
c.setSubject('Two kinds of clause support and bounded proofs on 500 Boolean locks')
c.setCreator('Boolean Lock Lab / Research note 10')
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
    text(48,39,'BOOLEAN LOCK LAB   /   RESEARCH NOTE 11',9.0,'M',teal)
    text(564,39,sect.upper(),9,'M',slate,'right');line(48,51,564,51)
    text(47,92,title,25 if len(title)<34 else 23,'LB')
    p(48,107,desc,516,12.3,17.3,slate,149)
    line(48,747,564,747)
    text(48,767,'DEC 2026     /     EXPLORATORY STUDY     /     PREPARED WITH CHATGPT',8,'M',slate)
    text(564,767,'%02d  /  05'%n,9,'M',teal,'right')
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



header(1,'Findings','The 130 missed repairs',
       'We recovered a safe one-dial turn on all 130 previously missed locks. The most useful clue was which other dials could keep a clause true after the turn.')
rect(48,158,516,154,ink,9)
text(65,181,'TWO WAYS A TURN CAN BE SAFE   /   130 LOCKS',9.5,'M',mint)
cut=482*79/130
rect(65,197,cut,36,mint)
rect(65+cut,197,482-cut,36,amber)
text(65+cut/2,220,'79   Forced settings suffice',11.8,'SB',ink,'center')
text(65+cut+(482-cut)/2,220,'51   A pair is needed',11.8,'SB',ink,'center')
p(65,247,'In 79 locks, at least one repair was protected entirely by dials that always had the same value. In 51, every genuine repair relied on at least one pair of dials that could vary individually but could never fail together.',482,11,14.6,white,302)
h(343,'What counted as a repair')
small(354,'A key is a bit string satisfying all the clauses. We fix one dial to 0 or 1 and leave every other dial alone. Every working key must still open the lock after the move. We count it only if some keys need the change and some already have the requested value.',410)
small(419,'Note 10 found 266 locks with this property among 300 formulas with 64 dials. Its search certified a turn on 136. This study examines all 130 misses and tests the revised method on 200 fresh formulas.',457)
h(481,'What made the difference')
small(492,'At each split the earlier search considered only the variables in one short clause. Scoring every unset dial instead recovered 126 cases within the original eight-split limit. Allowing nine splits per path recovered the final four. Both searches received only the clauses.',547)
small(558,'Across the two fresh samples, 177 locks had a genuine one-dial repair. The new search certified one on 172. Five still exceeded the limit. The broader search did more work per trial.',605)
box(624,'Finding a proof before finding a key',
    'The 130 count scans all candidate turns. Trying the least disruptive turns first, the first proof was genuine and came before any complete solution on 32 of the 130 locks. A successful scan alone tells us little about the speed of finding a key.',88)
note(720,'Exploratory results. This study has not been peer reviewed and leaves P versus NP open.',740)
end()

header(2,'Worked examples','What protects a clause?',
       'A clause needs at least one true literal. A literal is a dial or its negation. When turning a dial would remove one way to satisfy a clause, the remaining two literals must cover every key.')
label(48,169,'Case A   /   prior-001   /   set dial 5 to 0')
h(197,'Dial 22 is always off')
small(207,'Only clauses 117 and 187 can lose a true literal when dial 5 is switched off. Note 10 left open what happens if dial 22 is on.',246)
mathbar(254,'(x₅ ∨ ¬x₂₂ ∨ x₃₇)               (x₅ ∨ ¬x₂₂ ∨ ¬x₅₉)',14.8)
small(310,'We can now rule out that possibility. Assuming dial 22 is on leads to a contradiction on every branch of a depth-seven tree. Therefore ¬x₂₂ is true in both clauses on every working key. Dials 37 and 59 can be ignored for this turn.',362)
note(370,'Of the 3,332 keys counted in Note 10, 800 needed this change and 2,532 were already on the requested side. The new proof uses the clauses alone. A literal true in every key is called a backbone literal. [2]',405)
line(48,415,564,415)
label(48,439,'Case B   /   additional-027   /   set dial 57 to 0')
h(466,'Two dials can vary without failing together')
small(477,'No dial is forced on this lock. The only threatened clause is number 179, <font name="D">(x₂₇ ∨ x₃₅ ∨ x₅₇)</font>. A proof with nine splits on its longest path rules out the only dangerous pair.',518)
table(529,['Dial 27','Dial 35','Can this pair occur in a working key?'],[
('0','0','No. A contradiction rules it out.'),
('0','1','Yes. Dial 35 keeps the clause true.'),
('1','0','Yes. Dial 27 keeps the clause true.'),
('1','1','Yes. Both dials keep the clause true.')],[90,90,336],lh=24,sz=10.5,mono=(0,1),hi=(0,))
small(664,'Either dial can be off. At least one is on in every key, so dial 57 can be switched off. This is the only genuine one-dial repair on this lock. A method that looked only for forced dials would miss it.',725)
end()

header(3,'Method','How the search proves a turn',
       'Each proposed turn creates a short list of ways the lock could stop working. A proof must rule out every one of them.')
sub(168,'1   Identify the threatened clauses')
small(180,'Let t be the literal we want to make true. For example, t = ¬x₅ means turn dial 5 off. Only clauses containing ¬t can become false. In a three-literal clause with distinct dials, the exact test is',223)
mathbar(228,'t is safe   ⇔   F ⊨ (a ∨ b)   for every clause (¬t ∨ a ∨ b) in F.',12.9)
small(286,'The symbol <font name="D">⊨</font> means that every key of F satisfies the pair. If both a and b could be false, the clause would require ¬t. Turning t on would break it. Conversely, if every such pair holds, every threatened clause survives and the remaining clauses can only stay true. This is a form of fixability. [1, 3]',341)
sub(365,'2   Prove that both alternatives cannot fail')
small(377,'Assume a and b are false. This forces ¬t. Repeatedly set the last remaining option in any clause that needs it. If a contradiction follows, the pair is proved for that branch. Otherwise try both values of another dial. Both branches must fail. Hitting the depth limit leaves the test inconclusive.',433)
sub(455,'3   Choose the next dial across all open clauses')
small(467,'For each unset dial i, count positive and negative occurrences in unsatisfied clauses with two or three options left. Use B for two options and T for three. We choose the highest score. [4]',506)
mathbar(516,'score(i) = (1 + 4Bᵢ⁺ + Tᵢ⁺) (1 + 4Bᵢ⁻ + Tᵢ⁻)',14.4)
small(574,'The earlier method used the same score but only considered dials in the first shortest unresolved clause. The revised method considers every unset dial. Its score favors dials that affect both branches. The depth cap counts binary choices along one path. Forced moves cost no split.',631)
box(649,'A separate choice determines which turn to try first',
    'A target that threatens few clauses has fewer pairs to check. We compared trying dials in numeric order with trying the fewest threatened clauses first. A tie goes to the lower dial number, then to setting 0.',78)
end()
header(4,'Experiments','Where the new search helped',
       'Each count covers locks where a scan found at least one genuine repair. A separate audit checked that both settings occurred in working keys.')
table(157,['Search rule','130 misses','136 earlier hits','New 64-dial','New 80-dial'],[
('Eligible locks','130','136','88','89'),
('One clause, depth 8','0','136','44','31'),
('One clause, depth 9','39','136','60','33'),
('All dials, depth 8','126','136','87','72'),
('All dials, depth 9','130','136','87','85')],[136,86,106,93,95],lh=25,sz=10.35,right=(1,2,3,4),hi=(4,))
note(319,'The original 300 formulas informed the choice of depth nine. We fixed both search rules and both depth limits before generating two more batches of 100 formulas. The 64-dial batch had 88 solvable locks. The 80-dial batch had 92, of which 89 allowed a genuine one-dial turn.',371)
sub(392,'The most revealing comparison is at depth eight')
small(403,'Looking across all dials recovered 126 of 130 misses. Giving the original rule one extra split recovered 39. The broader rule also did more work. On the 130 locks, the full scans went from 479,153 search nodes at local depth eight to 1,057,816 at global depth nine. Individual dial scores rose from 569,972 to 26,921,945, about 47 times as many.',473)
sub(494,'What arrived before a working key?')
table(507,['Depth nine, all dials','First proof genuine','Genuine before a key','Forced before a key'],[
('Numeric order','41','9','29'),
('Fewest threats first','53','32','60')],[134,118,135,129],lh=25,sz=10.35,right=(1,2,3),hi=(1,))
small(593,'Among the 130 misses, trying the fewest threats first produced an early safe turn on 92 locks. In 60 the dial was already forced, leaving 32 genuine early repairs. A branch counts as a key encounter when all clauses hold, even with unset dials. This measures which event came first.',655)
note(673,'The five fresh misses were holdout-090 and larger-025, 041, 042 and 065. A later diagnostic run found proofs at depth ten for three and eleven for two. Other searches may find shallower proofs. We kept all five as misses in the table.',730)
end()

header(5,'Verification and scope','What the results establish',
       'The proof search works from the clauses without listing the keys. The audit separately checks whether a certified turn actually changes any working key.')
sub(172,'How the audit checks the classification')
small(184,'A separate SAT search took individual requests, stopping at the first key for each satisfiable request. A working key on the opposite side of a certified turn shows the turn changes something. For a failed direction, one key that would break after the change is a counterexample.',240)
small(247,'An independent checker replayed both branches of each proof and checked the example keys directly. Across 500 formulas it verified 17,914 contradiction trees and 8,864 witness records. A fresh run reproduced all 12 data files. The complete audit can take exponential time.',306)
table(315,['Structure of the easiest available explanation','130 misses','136 earlier hits'],[
('No clause opposes the setting','0','52'),
('Forced literals suffice for some genuine turn','79','55'),
('Every genuine turn needs a paired condition','51','29')],
[311,91,114],lh=24,sz=10.3,right=(1,2),hi=(2,))
note(420,'Each row excludes the rows above it. Classification uses all possible genuine turns. The search can find a different turn from the one giving the simplest explanation.',459)
sub(479,'Why this leaves P versus NP open')
small(491,'At depth d, one pair test visits at most 2<super>d+1</super> − 1 nodes. The bounded search is polynomial for fixed d but can return no proof. The five fresh misses illustrate the gap. A complete method would need a guaranteed safe move on every solvable residual formula and a polynomial bound on all its work.',561)
sub(585,'Research context and reproducibility')
refs=[
('[1] Bordeaux, Cadoli & Mancini (2008) · Structural properties of CSPs','https://arxiv.org/pdf/1401.3430','Fixability'),
('[2] Dubois & Dequen (2001) · A backbone-search heuristic','https://ijcai.org/proceedings/2001/35','Forced literals'),
('[3] Pollitt et al. · Revisiting Clause Vivification','https://www.cs.cmu.edu/~mheule/publications/PoS25-viv.pdf','Shorter clauses'),
('[4] Heule & van Maaren (2006) · March_dl','https://www.cs.utexas.edu/~marijn/publications/JSAT2_3_Heule.pdf','Branch selection')]
for j,(title,link,desc) in enumerate(refs):
    url(48,607+20*j,title,link,10.3)
    text(564,607+20*j,desc,9.5,'S',slate,'right')
note(685,'These papers provide the established concepts. The data and comparisons here come from the Boolean Lock Lab experiments. The companion archive includes the Note 10 baseline, seeds, executable examples, proof trees and a verifier. No claim of priority is made.',738)
end()
c.save()
