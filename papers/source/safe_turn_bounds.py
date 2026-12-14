"""Regenerate the illustrated note with ReportLab and the specified open fonts."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from typeset import prepare

dest = prepare("Safe-Turn-Bounds.pdf")
c=Canvas(str(dest),pagesize=(612,792),pageCompression=1)
c.setTitle('The information cost of a safe turn | Boolean Lock Lab')
c.setSubject('Adaptive decision trees, conditional repairs and clause queries for 3-SAT')
c.setCreator('Boolean Lock Lab / Research note 09')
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
    text(48,39,'BOOLEAN LOCK LAB   /   RESEARCH NOTE 09',9.0,'M',teal)
    text(564,39,sect.upper(),9,'M',slate,'right');line(48,51,564,51)
    text(47,92,title,25 if len(title)<34 else 23,'LB')
    p(48,107,desc,516,12.3,17.3,slate,149)
    line(48,747,564,747)
    text(48,767,'DEC 2026     /     EXPLORATORY STUDY     /     PREPARED WITH CHATGPT',8,'M',slate)
    text(564,767,'%02d  /  09'%n,9,'M',teal,'right')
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

header(1,'Results at a glance','The information cost of a safe turn',
       'On the lab’s 27-dial lock, letting the first answer choose the next question cuts the worst case from three readings to two. Larger locks reveal a limit to that strategy.')
rect(48,158,516,123,ink,9)
text(66,182,'ONE CONSTRUCTED LOCK   /   101 DIALS   /   200 CLAUSES',9.8,'M',mint)
num(66,221,'40','reads in the worst case')
num(242,221,'30','reads on average')
num(397,221,'20','XOR comparisons')
text(66,264,'The 20 comparisons generate 1,048,576 patterns. The mean assumes uniform source keys.',10.8,'S',white)
h(312,'What counts as a safe turn?')
small(323,'A dial is a bit. A 3-SAT key makes at least one option true in every three-option clause. A <b>safe turn</b> sets one dial so that at least one working key remains whenever there was one to begin with. A forced setting is stronger. Every key already has that value.',380)
small(387,'Imagine handing someone a rule for changing any working key to one with the desired setting. They may inspect other dials and flip a chosen set of bits. If the rule always works, we can commit the target without seeing their key. The readings belong to this hypothetical repair. They are not clues supplied by a physical lock.',462)
h(478,'Three costs that grow differently')
table(491,['What we measure','What we can prove','Page'],[
    ('Dials the repair reads','Exactly 2k on a family with 5k + 1 dials','4–5'),
    ('Information in its output','k bits distinguish all necessary patterns','6'),
    ('Clauses a solver inspects','At least 2n in the worst case with 4n clauses','7')],
    [177,289,50],lh=27,sz=10.1,right=(2,))
box(616,'The limit of the result',
    'A four-dial lock has six keys but no repair of this kind. Even the 101-dial example accepts the all-zero key. These bounds concern the proof of a move under specific rules. The general question of efficient 3-SAT solving remains open.',94)
text(48,730,'Research draft for review   /   Proofs, reproducible experiments and sources on pages 2–9',9.5,'S',slate)
end()

header(2,'A shorter proof on the earlier lock','Let the first answer choose the second',
       'The 27-dial example from Note 08 [1] has 81 clauses and 1,221 working keys. We want dial 18 on. Leave the 864 keys with that setting alone. The other 357 follow this tree.')
rect(48,158,516,132,bg,8)
line(306,203,306,216,teal,1.2)
line(174,216,438,216,teal,1.2)
for x in (174,438):line(x,216,x,247,teal,1.2)
chip(246,174,120,'Read dial 1',ink)
for x,s,a in [(174,'Read dial 21','0'),(438,'Read dial 27','1')]:
    rect(x-12,221,24,18,bg)
    text(x,234,a,10.7,'M',teal,'center')
    chip(x-72,246,144,s)
table(302,['Dial 1','Second reading','Dials to flip together','Keys'],[
    ('0','21 is 0','11, 12, 17, 18','138'),
    ('0','21 is 1','11, 12, 17, 18, 19, 20, 22, 23','108'),
    ('1','27 is 0','14, 15, 17, 18, 22, 23, 25, 26','27'),
    ('1','27 is 1','14, 15, 17, 18','84')],
    [62,122,271,61],lh=24,sz=10.1,mono=(0,2),right=(3,))
small(435,'<b>Why two is optimal.</b> The old rule chose all its dials before reading any. We retested all 19,008 choices of target, direction and up to two fixed dials. Every choice failed. A tree of depth one is itself a fixed choice, so it fails too. The four rows above prove that depth two works.',507)
h(526,'How the program found and checked the tree')
small(537,'The search identified 18 triples constrained by parity. It tried flips of at most four bits preserving those parities and pairwise XORs of such flips, giving 288 candidates. It ranked targets by the sign counts in the remaining clauses and tried different second questions on each branch.',607)
small(609,'To test a row, assume an old key follows that path and one affected clause fails after the flips. That forces three old literal values. Repeatedly force the last remaining option in a clause. A contradiction rules out the failure. The independent pass checked 113 row–clause pairs this way.',680)
p(48,685,'The algorithm was developed after inspecting the example. Its replay reads only clauses. A separate audit enumerated the keys afterward and checked every move. Two readings measure one repair path. Finding the tree took 990 distinct propagation tests.',516,10.1,13.5,slate,733)
end()

header(3,'Definition and obstruction','Six keys that resist every flip rule',
       'A valid setting can be easy to see even when the lab’s rule cannot prove it. The obstruction below is also the building block for the larger examples.')
sub(169,'The repair model')
small(180,'Choose a target dial and desired value. On the opposite side, read other dials, then use one fixed flip pattern per reading. A flip pattern, or <b>mask</b>, toggles selected bits by XOR. It must flip the target, preserve every dial read on that path and take every matching source key to a key.',249)
small(253,'A <b>fixed</b> rule uses the same set of questions every time. An <b>adaptive</b> rule chooses the next question from earlier answers. Its cost is the longest path on a source key. Minimize over targets, values and rules. If none works, the cost is infinite.',315)
sub(334,'The four-dial core A')
p(48,345,'Each triple is a clause. A negative literal is true when its dial is off. A positive one is true when its dial is on.',263,10.9,14.6,ink,398)
rect(48,402,258,100,ink,6)
for j,s in enumerate(['( a,  b, -c)    ( a, -b,  c)','(-a,  b,  c)    (-a,  b,  d)','(-a,  c,  d)    (-b, -c, -d)']):
    text(63,429+24*j,s,11.5,'M',mint)
rect(325,347,239,22,ink)
for j,q in enumerate(['a','b','c','d','b XOR c']):
    text([343,376,409,442,510][j],362,q,9.4,'SB',white,'center')
for i,w in enumerate(['0000','0001','0110','1011','1101','1110']):
    active=w[1]!=w[2]
    rect(325,369+i*22.2,239,22.2,pale if active else (bg if i%2==0 else white))
    for x,q in zip([343,376,409,442,510],w+str(int(active))):
        text(x,384+i*22.2,q,10.8,'M',teal if active else ink,'center')
line(325,502,564,502)
h(532,'Why every target fails')
small(543,'Each dial is on in three keys and off in three. A fixed XOR is reversible. Different leaves stay distinct because read bits are preserved. So the three source keys must map one-to-one onto the three destination keys. Route both sides through the questions for counting. Each leaf and each subtree must contain equal numbers from both sides.',613)
small(612,'<b>No first question is possible.</b> Its “on” branch would contain three keys, an odd number. With no questions, one mask must swap both sides. It pairs up the six keys. Any untouched bit would then have an even count of ones. The mask must flip all four, but 0000 would become 1111, which fails.',685)
p(48,691,'Setting any one of the four dials to 0 still leaves three keys. A broader operation can simply write 0000. The impossibility applies to the conditional XOR proof alone.',516,10.6,14.4,teal,731)
end()
header(4,'Construction and upper bound','Five more dials, two more readings',
       'Use one shared switch t. Attach k independent copies of the core on page 3. Give each copy one additional output dial y. This creates 5k + 1 dials and 10k clauses.')
rect(48,159,516,136,bg,8)
label(64,180,'One block   /   the same switch drives every block')
for i,(v,cap) in enumerate([('a','core'),('b','read'),('c','read'),('d','core'),('y','output')]):
    x=67+i*71
    chip(x,193,54,v,teal if i in (1,2) else amber if i==4 else ink,ink if i==4 else white,14)
    text(x+27,239,cap,9.8,'S',slate,'center')
text(436,205,'t = 0    y = b',11.8,'M',ink)
text(436,228,'t = 1    y = c',11.8,'M',ink)
line(64,250,548,250)
text(65,275,'Example',10.5,'SB',teal)
text(129,275,'1011',11.5,'M',ink)
text(172,275,'has b = 0 and c = 1. Switching t from 0 to 1 must update y here.',10.4,'S',ink)
sub(325,'Add these four clauses to each six-clause core')
eq(354,'(t ∨ ¬y ∨ b)     (t ∨ y ∨ ¬b)     (¬t ∨ ¬y ∨ c)     (¬t ∨ y ∨ ¬c)',12.5)
small(373,'For t = 0 the first pair forces y = b. For t = 1 the last pair forces y = c. Either way, the output follows the chosen input. Each core can still take all six values independently, giving two switch choices times six choices per block. Every dial is on in exactly half the keys.',441)
h(460,'A rule that always works on this family')
small(471,'To turn t on, leave keys with t = 1 alone. Otherwise, flip t and toggle each output y exactly when its two inputs b and c differ. The cores stay unchanged, so every clause still passes. The same repair also works in reverse. The rule reads two dials per block.',535)
table(549,['Blocks k','Dials n','Clauses','Worst reads','Distinct masks needed'],[
    ('1','6','10','2','2'),('2','11','20','4','4'),('5','26','50','10','32'),
    ('20','101','200','40','1,048,576'),('100','501','1,000','200','2 to the power 100')],
    [76,72,81,106,181],lh=22,sz=10.3,right=(0,1,2,3,4),hi=(3,))
p(48,697,'The table gives exact minima for this construction. Page 5 proves the lower bound even if the rule can pick the easiest target. Page 6 explains how a short program generates every mask.',516,10.4,14.2,slate,732)
end()

header(5,'Lower bound','Why no target can do better',
       'Theorem. For every integer k ≥ 1, the minimum worst-case number of readings on this family is 2k, for both fixed and adaptive rules.')
sub(168,'1    Each mask reveals a disagreement in every block')
small(179,'Suppose the switch moves from 0 to 1. Before the turn y equals b. Afterward y must equal the new value of c. Write Δ for the mask, with one bit per dial. Even when the mask changes the core, it must satisfy',235)
eq(257,'b ⊕ Δy = c ⊕ Δc      so      b ⊕ c = Δy ⊕ Δc.',13.4,teal)
small(272,'For the reverse turn, replace Δc on the right by Δb. In either direction each block’s disagreement is determined by the mask. Both disagreement values occur independently across blocks. At least 2 to the power k distinct masks are necessary.',334)
sub(349,'2    One question can leave a block ambiguous')
small(360,'Take a source key with b different from c in every block. At a fixed switch setting, any single local dial splits the six rows into groups of three. Only two rows disagree. The same observed value therefore also occurs in an agreeing row. If a path reads at most one dial in this block, swap to such a row. The path is unchanged but the required disagreement changes. This is impossible. Every block needs at least two readings on that path.',453)
sub(473,'3    Choosing a different target cannot avoid the bound')
small(484,'Suppose the target is local to one block. By the balance argument on page 3, a first reading inside that block must divide both target sides equally within each branch. Before that reading, only outside facts are known. They may bias t, but all six local core rows remain equally available for each possible t.',555)
small(559,'A different local dial would need to agree with the target half the time. Each pair among a, b, c, d agrees on either two or four of the six rows. For y paired with a, b, c or d, the counts at t = 0 and t = 1 are respectively (4, 4), (6, 4), (4, 6), (2, 2). No mixture reaches three. A local reading is impossible.',635)
small(639,'Now fix a leaf and compatible outside values, including t. The leaf’s mask swaps the two sides bijectively, so applying it in either direction preserves the leaf’s keys. All six local core rows occur. Its core mask must therefore preserve A, which page 3 rules out for any nonzero mask. With core 0000, y must stay 0 for either switch value. Thus no local bit can be the target.',733)
end()

header(6,'Average and information content','How much can we compress?',
       'Fix the direction of the switch. For averages only, sample a working key uniformly from the side that needs to move. Different distributions can change these averages.')
h(168,'An adaptive rule saves a quarter of the readings')
small(180,'The six rows on page 3 also obey a second identity. The input dials b and c disagree exactly when a and d are both 1. This gives two ways to compute the same output flip.',225)
rect(48,233,516,88,ink,7)
text(65,255,'FIXED QUESTIONS',9,'M',mint)
text(65,278,'Read b and c.',12,'SB',white)
text(65,299,'Flip y if they differ.',11,'S',white)
line(271,248,271,306,'#40666C')
text(290,255,'ADAPTIVE QUESTIONS',9,'M',mint)
text(290,278,'Read a. If it is 0, stop this block.',11.8,'SB',white)
text(290,299,'Otherwise read d and flip y if d is 1.',11,'S',white)
small(335,'Each block requires at least one reading. Its identity is chosen using only other blocks, so either answer still has probability one half. A single reading cannot certify disagreement, since only two rows disagree. At least one of the two answers needs another reading. The displayed strategy attains the minimum of 1.5k reads on average, while the worst case stays at 2k.',416)
h(437,'The information in the output')
small(448,'For each block, disagreement occurs with probability 1/3. The k events are independent. Since a mask determines them all, its Shannon entropy is at least their joint entropy. The rule on page 4 uses exactly one mask per disagreement vector, so the lower bound is attained. [3]',508)
eq(532,'min H(mask) = k h₂(1/3) ≈ 0.9183 k bits',13.8,teal)
eq(554,'h₂(p) = −p log₂(p) − (1 − p) log₂(1 − p)',10.6,slate)
small(570,'For 101 dials that is 18.37 bits of entropy. A fixed-length label needs 20 bits to distinguish all possible masks. The repair still needs 30 raw readings on average. These quantities describe different resources.',630)
box(644,'A million patterns can fit in a short rule',
    'For k = 20, one switch flip and 20 XOR comparisons generate all 1,048,576 masks. Listing the input and output dial indices costs O(k log n) bits. A large table alone gives no lower bound on the size of a program that computes its entries.',86)
end()
header(7,'Input access','What must a solver actually inspect?',
       'Change the question. A deterministic solver gets a list of m clauses on n dials. It may inspect one indexed clause at a time. It must name any safe dial and value on every solvable input.')
sub(169,'A worst-case lower bound of half the input')
small(180,'Give the solver n, m and unlimited computation between inspections, with no precomputed index of clause contents. For n at least six, arrange the dials in a cycle. Use two clauses for each adjacent pair, with indices wrapping around.',239)
eq(263,'(¬xᵢ ∨ xᵢ₊₁ ∨ xᵢ₊₂)     (¬xᵢ ∨ xᵢ₊₁ ∨ ¬xᵢ₊₂)',13.2,teal)
small(280,'Together they force each 1 to be followed by a 1. Only the all-zero and all-one keys survive. Add 2n distinct extra triples on unused sets of three variables. Give each at least one positive and one negative literal, so both keys survive. There are now 4n clauses.',342)
rect(48,356,516,108,bg,8)
label(64,376,'One unread slot can reverse every safe choice')
for row,signs,key,col in [(0,'( a,  b,  c)','111111',teal),(1,'(-a, -b, -c)','000000',ink)]:
    y=389+row*34
    text(65,y+17,signs,11.4,'M',ink)
    text(181,y+17,'Only this key remains',10.6,'S',slate)
    for j,value in enumerate(key):
        rect(321+27*j,y,23,23,col,4)
        text(332.5+27*j,y+15.5,value,10.6,'M',white,'center')
    text(496,y+16,'n = 6',9.1,'M',slate)
small(480,'Replace one hidden extra clause with an all-positive or all-negative triple on the same variables. The two possibilities require opposite answers at every dial. Until the last possible slot is inspected, identical replies to earlier probes can leave both inputs possible. Hence at least 2n inspections are necessary in the worst case. Reading all 4n suffices if computation is free. [2]',562)
small(573,'<b>Dense inputs.</b> Use all C(n, 3) − n unused triples instead. This forces a cubic number of probes. There are at most 8 C(n, 3) distinct signed triples on three different variables, so this order is tight for lists without duplicates. Repeated clauses, indexing or preprocessing change the model.',643)
box(653,'Access and computation',
    'This counts whole clauses queried. It gives no exponential time lower bound. A solver may take a long time to reason about the list even after it has read every clause.',75)
end()

header(8,'Scope of the proofs','Where the argument stops',
       'One route to P = NP would be an efficient method for choosing a safe setting on every solvable residual formula. The bounds here isolate obstacles to specific methods.')
sub(168,'A linear bound where a flip rule exists')
small(179,'An available repair never needs to ask more than n − 1 different questions along a path. Repeated questions add no information. For an arbitrary n at least six, take k = floor((n − 1)/5) and fill the remaining positions with up to four copies of a from the first block.',243)
small(248,'For each copy p, enforce equality with the two implications between a and p. Replace each binary clause B by the pair (B OR b) and (B OR NOT b) on another core bit b. A copy can replace a reading of a and vice versa. Making a copy the target forces a to change too. No copy of the target can be a preserved reading. The old rule extends by leaving all copies alone.',326)
small(332,'Thus the largest <b>finite</b> minimum grows linearly in n. The core on page 3 can also be padded with copies at every size from four onward. All six keys remain balanced and the same obstruction holds. There is no finite bound for this repair model on all solvable inputs.',394)
sub(412,'A particular safe setting can encode a whole SAT problem')
small(424,'Given an arbitrary 3-SAT instance H, introduce a switch s and replace each clause (a OR b OR c) by the pair below, with a private helper w for that clause. The letters a, b and c may be signed literals.',472)
eq(494,'(¬s ∨ a ∨ w)     (¬w ∨ b ∨ c)',13,teal)
small(508,'At s = 0 take every w = 0, giving a known working key. At s = 1 the two clauses can be satisfied over w exactly when the original clause holds. Thus deciding if this <b>specified</b> turn is safe on a solvable lock is NP-hard. A working key witnesses a yes answer. [6]',571)
sub(588,'What if the solver chooses any dial?')
small(599,'Suppose a deterministic algorithm runs in polynomial time on all inputs and always returns a safe setting on satisfiable nonempty instances. Repeat on the simplified formula, allowing clauses of up to three literals. After at most n turns, verify the key. On malformed output or a contradiction, reject. Satisfiable inputs stay satisfiable, and impossible inputs cannot pass verification.',682)
p(48,687,'This would decide 3-SAT in polynomial time. In the other direction, a polynomial SAT decider could test either value. The missing step is a general discovery guarantee, including the work spent on failed candidates. [6, 7]',516,10.45,14.1,teal,735)
end()

header(9,'Evidence and sources','What was checked',
       'The general bounds follow from the proofs. Finite tests check the examples and the code. The companion archive includes all inputs, scripts, expected outputs and a reproduction guide.')
table(159,['Check','Observed result'],[
    ('Every nonempty key set on 1–3 bits','All 273 admit a fixed repair.'),
    ('Five small formulas on 4–11 dials','24,032 fixed choices and exact adaptive optimization.'),
    ('Original 18- and 27-dial locks','Adaptive minima of one and two readings.'),
    ('20 new encodings of each old lock','40 of 40 clause-only searches certified a turn.'),
    ('New family, 6 to 5,001 dials','400 of 400 shuffled encodings recognized.'),
    ('Original 100 controls, 64 dials each','Neither structural detector found a turn.'),
    ('Clause probes, 6 through 10 dials','355 pairs required opposite settings at every dial.')],
    [209,307],lh=23.5,sz=10.0)
small(361,'The selector detector on the new family tries candidate switches. Each affected output must occur only in four clauses, with a pair enforcing a signed input under each switch value. All switch clauses must be covered and inputs must stay unchanged. This syntactic check runs in polynomial time. It does not enumerate keys. The audit then checked 6,600 source-key repairs and 400 controls missing one switch clause.',439)
small(446,'Relabelings permute variables, signs, clauses and literal order. They preserve structure. A failed test means UNKNOWN. Counts describe these detectors on original formulas, before the full lab solver runs. The experiments give no general success rate.',503)
sub(521,'Related work and project inputs')
refs=[
 ('[1] Boolean Lock Lab · One Safe Turn, Note 08','https://github.com/helenristov/pnp-lab/tree/073970091e1d440ad30b2215e8272bf160ac68cc/experiments/conditional-repairs','Original model and data'),
 ('[2] Buhrman & de Wolf · Decision tree complexity survey','https://homepages.cwi.nl/~rdewolf/publ/other/tcs.pdf','Query models'),
 ('[3] Stanford EE276 · Entropy, relative entropy and mutual information','https://web.stanford.edu/class/ee276/files/previous_notes/lecture_2.pdf','Information measures'),
 ('[4] Bordeaux, Cadoli & Mancini · Structural properties of CSPs','https://cse.unl.edu/~choueiry/Documents/Bordeaux-Cadoli-Mancini-JAIR2008.pdf','Fixability and removability'),
 ('[5] Akshay et al. · What’s hard about Boolean functional synthesis','https://arxiv.org/abs/1804.05507','Synthesizing functions'),
 ('[6] Har-Peled · NP Completeness I, Theorem 1.3.2','https://courses.grainger.illinois.edu/cs573/fa2013/lec/lec/01_npc.pdf','3-SAT completeness'),
 ('[7] Clay Mathematics Institute · P vs NP','https://www.claymath.org/millennium/p-vs-np/','Open problem'),
 ('[8] Bonacina et al. · Conditional Autarkies','https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2026.8','Related redundancy proofs')]
for j,(title,link,desc) in enumerate(refs):
    url(48,543+j*19.8,title,link,10.2)
    text(564,543+j*19.8,desc,9.1,'S',slate,'right')
p(48,700,'Related work covers fixing a value [4], constructing output functions [5] and conditional proof rules [8]. The specific bounds here are unreviewed lab arguments. We make no priority claim.',516,10.1,13.2,slate,734)
end()
c.save()
