"""Regenerate the illustrated note with ReportLab and the specified open fonts."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from typeset import prepare

dest = prepare("Compact-Repairs.pdf")
c=Canvas(str(dest),pagesize=(612,792),pageCompression=1)
c.setTitle('Can we discover a compact repair? | Boolean Lock Lab')
c.setSubject('Compact repair functions, the fixed-target equivalence, and 130 missed one-dial repairs')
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
    text(48,39,'BOOLEAN LOCK LAB   /   RESEARCH NOTE 10',9.0,'M',teal)
    text(564,39,sect.upper(),9,'M',slate,'right');line(48,51,564,51)
    text(47,92,title,25 if len(title)<34 else 23,'LB')
    p(48,107,desc,516,12.3,17.3,slate,149)
    line(48,747,564,747)
    text(48,767,'DEC 2026     /     EXPLORATORY STUDY     /     PREPARED WITH CHATGPT',8,'M',slate)
    text(564,767,'%02d  /  11'%n,9,'M',teal,'right')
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



def brace(x,mid):
    # Left brace grouping the two possible outputs.
    c.saveState()
    c.setLineWidth(1.45)
    c.setStrokeColor(HexColor(mint))
    c.setLineCap(1)
    m=792-mid
    b=c.beginPath()
    b.moveTo(x+13,m+24)
    b.curveTo(x+5,m+24,x+7,m+17,x+7,m+10)
    b.curveTo(x+7,m+5,x+6,m+1,x,m)
    b.curveTo(x+6,m-1,x+7,m-5,x+7,m-10)
    b.curveTo(x+7,m-17,x+5,m-24,x+13,m-24)
    c.drawPath(b,stroke=1,fill=0)
    c.restoreState()

header(1,'Research summary','Can we discover a compact repair?',
       'Every solvable Boolean lock has a short repair rule. Can a single algorithm always find one in polynomial time using only the clauses?')
h(171,'A short rule can contain the whole answer')
small(181,'A working key satisfies every clause. Suppose 0101 is one such key. We can now repair any working key x so its first dial is 0 and the lock still opens.',221)
rect(48,230,516,83,ink,9)
text(75,277,'R(x) =',18,'D',white)
brace(148,271)
text(177,263,'x',15.2,'D',mint)
text(177,289,'0101',15.0,'M',mint)
text(245,263,'if x₁ = 0',12.3,'D',white)
text(245,289,'if x₁ = 1',12.3,'D',white)
line(339,244,339,299,'#42686A',.8)
text(358,263,'Keep the current key.',11.2,'S',white)
text(358,289,'Use the stored key.',11.2,'S',white)
small(324,'For n dials, the circuit needs only O(n) gates to choose between the input and a stored key. Writing down the rule is easy once we have a key. Finding the key was the original problem.',364)
h(388,'Why one safe turn would be enough')
small(399,'A safe turn fixes one dial in a way that leaves at least one working key. The algorithm must choose that dial and its value from the clauses alone, without being given a key. Repeat the procedure on the remaining clauses. After at most n turns, check the resulting combination against the original lock.',452)
rect(48,462,516,44,pale,7)
eq(489,'Polynomial-time discovery of a fixed-target repair   ⇔   P = NP',12.8,teal)
small(516,'This equivalence requires one deterministic algorithm that runs in polynomial time on all inputs and succeeds on every solvable lock. The reverse direction uses a SAT solver to find the stored key. Page 2 gives both arguments. [1–3]',569)
h(591,'What if we already know a working key?')
small(602,'We built a family of locks that open with all zeros. A rule that changes at most one fifth of the dials on every key would expose a solution to a hidden 3-SAT problem whenever it has one. Pages 7–9 show why even this extra information can leave a hard problem.',656)
box(661,'What the experiments tell us',
    'The search certified a one-dial repair on 136 of 266 eligible locks. Page 10 examines one of the 130 misses. This preliminary study has not been peer reviewed. P versus NP remains open.',74)
end()

header(2,'Main equivalence','A short description always exists',
       'A key is a bit string that makes every clause true. A safe turn sets one dial to a fixed value while keeping at least one key whenever the original lock had a key.')
sub(167,'What the finder must return')
small(180,'Let S be the keys of a formula F on n ≥ 1 dials. From F alone the finder must name an unset dial i, a value b and a Boolean circuit R. For every key x in S, the output must be a key with dial i set to b. Keys that already have b stay unchanged. The choice of i and b is independent of the input key x.',245)
mathbar(253,'∀ x ∈ S      R(x) ∈ S,      R(x)ᵢ = b,      (xᵢ = b  ⇒  R(x) = x)',12.6)
sub(325,'Existence for each solvable lock')
small(337,'Choose any working key w, take any dial and set b to its value in w. Use x unchanged if that dial already has b. Otherwise output w. A bank of n two-way selectors implements this rule in linear circuit size. The rule can depend on F through w. Existence alone supplies no way to get w.',403)
h(423,'A uniform finder and a SAT solver imply each other')
small(436,'<b>Finder to solver.</b> Assume one deterministic algorithm runs in polynomial time on every input and returns a correct turn and circuit whenever a key exists. Start with F. Commit the named bit, simplify the clauses and repeat. We never need to evaluate the repair circuit. Its guarantee tells us that each restriction preserves at least one key.',511)
small(518,'After at most n turns, check the resulting string against the original formula. Reject a contradiction, malformed answer or failed check. If F had a key, the guarantee preserves one throughout. If F had none, no string can pass. This decides 3-SAT in polynomial time. [1, 2]',582)
small(590,'<b>Solver to finder.</b> If P = NP, test one value of each remaining dial with a polynomial SAT decision procedure. Keep that value if possible and otherwise choose the other. Once a key is known, build the linear circuit above. This is the usual SAT self-reduction. [2, 3]',657)
note(671,'We allow clauses of up to three literals after a turn. With a strict triple interface, pad each short clause with all sign patterns of enough other remaining dials. This introduces no fresh dials. Finish by inspection below three remaining dials. A rule allowed to pick its target after seeing x would not justify a fixed choice.',738)
end()

header(3,'A concrete improvement','Repairing the four-dial lock',
       'Note 09 found a lock with six keys. No conditional XOR rule preserving its readings covered them all. We relaxed that restriction. A repair may now change a dial it has inspected. [4]')
rect(48,158,516,172,ink,9)
text(66,182,'SET DIAL 1 TO 0   /   THE THREE KEYS THAT NEED A CHANGE',9.5,'M',mint)
for j,(old,new,info) in enumerate([('1011','0001','Turn off 1 and 3'),('1101','0001','Turn off 1 and 2'),('1110','0110','Turn off 1 only')]):
    a=195+41*j
    bits(67,a,old)
    text(214,a+18,'→',16,'D',mint,'center')
    bits(242,a,new,[i for i in range(4) if old[i]!=new[i]])
    text(392,a+18,info,11.4,'S',white)
small(344,'The three other keys, 0000, 0001 and 0110, stay as they are. Two source keys may now have the same output. The earlier rule preserved the readings identifying a branch, so different branches could never merge this way.',401)
h(419,'How the program discovered the move')
small(432,'Start by turning dial 1 off. If the clause (1 OR 2 OR NOT 3) breaks, turn off dial 3. If (1 OR NOT 2 OR 3) breaks, turn off dial 2. Otherwise stop. The program checks every possible failure directly against the original clauses. A second test replays the changes on all six working keys.',498)
small(505,'For each affected clause, assume a working key could make it fail after the proposed changes. Force the last available option in every nearly failed clause. A contradiction rules out that branch. Otherwise try to repair it by changing another dial. Stop at the change budget and report UNKNOWN if a branch remains uncertified.',576)
table(590,['Original lock','Keys','Fewest changes in worst case','Found at budget ≤ 4'],[
('4 dials','6','2','Yes, set dial 1 off'),
('18 dials','92','4','Yes, set dial 1 on'),
('27 dials','1,221','4','No, search stalled')],[101,76,188,151],lh=23,sz=10.15,right=(1,2),hi=(0,))
note(695,'Exact minima use all keys and require both target values to occur. The 27-dial rule in Note 09 used two readings. Here the cost counts changed bits, including the target. They are different measurements.',738)
end()
header(4,'Experiments','A gap between existence and proof',
       'For each 64-dial formula, we looked for a single dial that we could set to a fixed value on every working key without touching any other dial. Both values had to occur originally.')
sub(168,'How we counted a genuine one-dial repair')
small(181,'For each candidate setting, ask which clauses it could break. Could a valid key make both other options false? If the answer is no for every threatened clause, the setting is safe. The search tries to refute each failure by unit propagation and at most eight successive binary splits per path. It scans every target and direction.',256)
small(259,'The audit then enumerates the working keys. It tests the proposed rules, removes settings that were already forced and determines whether any one-bit repair exists. The solver receives no key list. The classification of a certificate as two-sided uses the audit.',322)
table(333,['100 formulas per row','Solvable','One-bit rule exists','At least one certified','First, before key¹'],[
    ('Earlier sample','92','92','48','4'),
    ('New sample A','87','85','44','6'),
    ('New sample B','90','89','44','7'),
    ('All 300','269','266','136','17')],
    [125,68,111,119,93],lh=25,sz=10.6,right=(1,2,3,4),hi=(3,))
note(470,'¹ The first certified setting in the trial order changed some valid key and came before any proof branch satisfied all clauses. A branch with free dials still counts as a key encounter when every completion works.',516)
h(537,'What a first answer actually meant')
small(550,'In 78 cases the first certificate covered a dial with both values available. The setting was already forced in 146 cases. In 31 the lock had no keys, so a repair promise held vacuously. The search certified no turn in 45 cases. The 31 impossible locks were identified by the independent audit.',612)
small(620,'Of the 78 genuine first certificates, 17 came before any key encounter. Nine of these were pure literals, where no clause opposed the chosen value. The other eight needed reasoning about clauses. This ordering measures a particular implementation, with lower dial IDs tried first and 0 before 1.',685)
note(697,'The first two batches informed the follow-up test. The last 100 were generated after fixing the depth and search procedure. Each batch has 256 distinct signed triples per formula.',735)
end()

header(5,'A positive result','When the target is already known',
       'Let the radius of a repair be the largest number of dials changed on any working key, including the target. We can construct a fast evaluator if a suitable target is supplied.')
sub(165,'A rule for a proposed target and change budget r')
small(178,'Given a working input x, return it unchanged if it already has the desired setting. Otherwise change the target. If all clauses hold, return the new key. If one fails, try each as-yet unchanged variable in that clause, recursively. Never reverse an earlier change. Stop at r changes.',244)
rect(48,251,516,117,bg,8)
label(64,273,'Example   /   why the search has at most two children')
text(69,304,'Old clause',11,'S',slate)
text(169,304,'(1 OR 0 OR 0)',12,'M',ink)
text(323,304,'Turn off the first bit.',11,'S',ink)
text(69,340,'Failed clause',11,'S',slate)
text(169,340,'(0 OR 0 OR 0)',12,'M',ink)
text(323,340,'Try bit 2 or bit 3.',11.2,'SB',teal)
small(382,'<b>Why this is complete for a given key.</b> The old key satisfied the clause, so at least one of its dials has already changed. At most two are left. If a valid destination within budget exists, at least one of those two must change on a path to that destination. One branch therefore stays consistent with it. [5]',455)
mathbar(466,'1 + 2 + 4 + ⋯ + 2ʳ⁻¹ = 2ʳ − 1   trial assignments at most',12.5)
small(525,'With n variables and m clauses, one trial takes O(n + m) steps, up to indexing costs. This is polynomial for r bounded by a constant times log n. A fixed program plus the formula describes the evaluator. At this radius, even unrolling its bounded computation gives a polynomial-size circuit.',604)
box(620,'The missing guarantee',
    'The program can return failure for a bad target. It must also start from a working key. To certify a turn from the clauses alone, we need to know that the program succeeds on every possible source key. This is the universal condition tested on pages 4 and 6.',100)
end()

header(6,'A fixed change budget','Even a one-bit test can encode UNSAT',
       'For any fixed positive radius r, deciding whether some fixed target works within r changes is coNP-complete. This holds even for solvable locks where every bit can take both values.')
sub(168,'Why failure can have a short certificate')
small(180,'For each of the 2n signed targets, give one working source key that cannot reach the requested value within r changes. Check each source and all changes of at most r bits. This takes polynomial time at fixed r. Such a list exists exactly when every target fails. This puts the decision problem in coNP.',247)
sub(264,'Build a lock from an arbitrary 3-SAT instance H')
small(277,'Give every bit except u a group of r + 1 equal copies, counting the original. These groups cannot change within budget. Two control bits s and t select the mode. Add the first pair of clauses below. For each original clause (a OR b OR c), add the next four clauses with private helpers w and v.',341)
eq(364,'(s ∨ t ∨ ¬u)       (¬s ∨ ¬t ∨ u)',13,teal)
eq(391,'(s ∨ t ∨ w)    (¬s ∨ ¬t ∨ w)    (¬w ∨ a ∨ v)    (¬v ∨ b ∨ c)',12.4)
table(412,['Controls','Constraint on u','Constraint on the original variables'],[
    ('s ≠ t','Either value','Any assignment works with helpers off.'),
    ('s = t = 0','Must be 0','Each w is 1, so H must hold.'),
    ('s = t = 1','Must be 1','Each w is 1, so H must hold.')],
    [93,124,299],lh=24,sz=10.6,hi=(0,))
small(520,'In the unequal mode the original variables are free with helpers off. Each helper can also be 1 by setting that clause’s w and v to 1, making b true and leaving all other helpers off. Both values occur for every dial. For equal controls, a valid choice of v exists precisely when its original clause holds.',586)
small(595,'<b>If H is impossible,</b> all keys use unequal controls, so u alone can always be turned. <b>If H has a key,</b> both equal modes exist and force opposite values of u. Neither direction works on every key. No other bit can change within budget. This reduces the complement of 3-SAT to the stated test. [2]',664)
note(677,'Every equality uses two implications. Replace a binary clause B by (B OR u) and (B OR NOT u), preserving three distinct variables per clause. This proof concerns deciding existence. An algorithm promised that a good target exists might behave arbitrarily outside that promise. Page 8 treats that separate problem.',735)
end()
header(7,'A growing change budget','A lock with a known working key',
       'We construct a solvable lock with an easy starting key. Any repair that preserves enough of its bits reveals a solution to a hidden 3-SAT problem.')
sub(167,'The construction')
small(179,'Take H with p variables and m clauses, each on three distinct variables. Use one switch h, the p original bits and two private helper bits w and v per clause. These D bits can change together. Add two control groups g and z of L equal copies each. Let N be the total number of dials.',244)
mathbar(255,'D = p + 2m + 1          L = 2D          N = 2L + D = 5D',13.5)
rect(48,314,516,97,ink,8)
text(65,336,'AT MOST D DIALS MAY CHANGE',9,'M',mint)
for x,w,s,col in [(66,96,'D data bits',amber),(165,189,'2D copies of g',mint),(357,189,'2D copies of z',mint)]:
    rect(x,349,w,28,col,4)
    text(x+w/2,367,s,10.7,'SB',ink,'center')
text(66,397,'Changing a control would require changing every copy, which exceeds the budget.',10.45,'S',white)
small(427,'Enforce g implies h. For each clause (a OR b OR c) of H, add three clauses. Here a, b and c are signed literals. The new variables w and v belong only to that clause and its control constraints.',475)
eq(497,'(g ∨ ¬h ∨ w)       (¬w ∨ a ∨ v)       (¬v ∨ b ∨ c)',13.5,teal)
small(513,'If g is on, also require every original bit to equal z. Pin both helpers of each clause to the truth value of b under that assignment. Conditional equality is just two implications guarded by the literal NOT g. As on page 6, use an unrelated bit to pad each binary clause.',576)
table(588,['g','h','What the clauses allow'],[
('0','0','Any original assignment works with both helpers off in every clause.'),
('0','1','Every w is on. Some choice of the v bits works exactly when H holds.'),
('1','1','The data are pinned by z. Each choice of z yields a valid key.'),
('1','0','Impossible because g implies h.')],
[35,35,446],lh=22,sz=10.35,mono=(0,1),hi=(1,))
note(710,'The all-zero key and the two pinned keys together show that every dial can take both values.',738)
end()

header(8,'Proof of the separation','A small repair reveals the hidden key',
       'The algorithm can choose any target. It must return a circuit that changes at most D of the N = 5D bits on every key whenever such a circuit exists.')
sub(167,'Only one direction could work within budget')
small(179,'Changing g or z takes 2D flips. A key with g on pins every original and helper bit. For each possible target among those bits, choose z so that its initial value is the opposite of the request. Changing it would require a control change. Those same pinned keys rule out setting h to 0. Only h = 1 remains.',247)
sub(265,'If H has a key')
small(278,'Store a satisfying assignment of H. On an input with h off, g must be off. Set h to 1, write the stored assignment, set each w to 1, and set v to 0 if a holds and to 1 otherwise. The final clause then holds because H does. Preserve the control groups and leave keys with h on alone. This uses at most D changes and linear circuit size.',357)
sub(371,'If H has no key')
small(384,'The mode g = 0, h = 1 disappears, so every key has h = g. To change h or g requires 2D + 1 flips. To change an original or helper bit from its pinned value costs at least one flip plus a control group. Changing z on a pinned key must also change data or g. Every target therefore has a source needing at least 2D + 1 changes.',460)
small(468,'That bound is attained. Set h and every copy of g to 0 whenever h is on. All the pinning constraints switch off, the first clause of every triple is satisfied, and the other two remain true. This fallback works for either truth status of H.',523)
mathbar(535,'H satisfiable   ⇒   ρ ≤ D              H unsatisfiable   ⇒   ρ = 2D + 1',12.3)
h(608,'Why a guaranteed finder would decide 3-SAT')
small(621,'Run the finder on the constructed lock. Apply its output to the known zero key. If H has a key, any correct low-change rule must set h to 1 while g stays 0. The original bits now satisfy H. Extract them and check H directly. If H has no key, no proposed answer can pass this check.',682)
note(691,'Here ρ is the minimum possible worst-case change count. The finder must halt in polynomial time, even outside its promise, where malformed answers can be rejected. The next page changes the length of the control groups to test how much a larger allowance helps.',739)
end()

header(9,'Approximating a repair','Would a looser budget help?',
       'Suppose a program can use up to ten times the smallest possible number of changes. Longer groups of linked dials still force its answer to reveal a solution of H.')
sub(167,'Allow any fixed factor C of at least one')
small(180,'For simplicity take C to be an integer, rounding up if necessary. Keep all the rules on page 7. Give each control group L copies, where L exceeds C times the number of data bits. Count every copy as a separate dial.',239)
mathbar(244,'L = (C + 1)D             N = (2C + 3)D             Cρ ≤ CD < L   if H is SAT',12.0)
small(305,'If H has a solution, the repair that writes it still costs at most D. Any rule within factor C of the optimum must preserve both control groups on every key. The two pinned keys therefore exclude every target except h = 1. Apply the rule to the zero key and read a solution of H, just as on page 8.',375)
small(382,'If H has no solution, no extracted string can pass the final check. The constructed lock itself is always solvable. For fixed C its size grows linearly with the hidden instance. A polynomial-time program with this approximation guarantee on every such lock would decide 3-SAT.',449)
h(470,'An example with ten times the allowance')
table(484,['Hidden formula','D','Control length L','Total dials','10D','Result within 10D'],
    [('7 clauses','18','198','414','180','Reveals 111'),
     ('8 clauses','20','220','460','200','No such rule')],
    [110,39,98,77,55,137],lh=24,sz=10.1,mono=(1,2,3,4),right=(1,2,3,4),hi=(0,))
small(570,'Each clause rules out one of the eight three-bit combinations. The seven-clause example leaves only 111. Adding the eighth rules it out. Both larger locks open with all zeros. The program stretch.py checks these examples for C equal to 1, 2, 5 and 10.',634)
box(646,'What is being approximated',
    'The cost is the worst number of dials changed by a valid repair. This argument gives no bound on approximating the fraction of satisfied clauses, reading dials, or solving an arbitrary lock by other means.',82)
end()


header(10,'Results and next question','The 130 repairs the search missed',
       'A one-dial repair can be as simple as “turn dial 5 off.” The work lies in proving that this instruction will keep every working key valid.')
label(48,170,'300 locks   /   64 dials and 256 clauses per lock')
small(181,'Two independent programs counted 7,678,499 working keys and agreed on each lock’s total. Of the 269 solvable locks, 266 had a dial that took both values and could always be set one way without changing any other dial.',238)
split=516*136/266
rect(48,243,split,38,teal)
rect(48+split,243,516-split,38,amber)
text(48+split/2,267,'136 certified by the search',12,'SB',white,'center')
text(48+split+(516-split)/2,267,'130 missed by the search',12,'SB',ink,'center')
note(291,'The search used only the clauses and allowed at most eight binary splits per path. A separate audit listed the keys to identify the locks where a repair existed but the search failed to certify one.',337)
sub(358,'How often did the proof arrive before a solution?')
small(369,'In 78 trials the first certified turn involved a dial with both values available. In just <b>17</b> of those trials, the proof arrived before any search branch satisfied all clauses. The count depends on trial order. The full rerun reproduced all 11 experiment files.',425)
rect(48,435,516,167,bg,8)
label(64,457,'One missed case   /   prior-001')
text(64,482,'Turn dial 5 off',15.3,'SB',ink)
text(548,481,'3,332 working keys',11,'M',teal,'right')
p(64,493,'Exactly 800 keys had dial 5 on. Turning it off kept all 800 valid. The other 2,532 stayed unchanged. Only two clauses could fail when dial 5 turned off.',483,11.15,15.2,ink,529)
eq(547,'(x₅ ∨ ¬x₂₂ ∨ x₃₇)                 (x₅ ∨ ¬x₂₂ ∨ ¬x₅₉)',14.1,teal)
p(64,558,'If dial 22 is off, both clauses still hold. If dial 22 is on, the proof must show that dial 37 is on and dial 59 is off. Every working key passed this test. The bounded search could not prove it.',483,10.95,14.4,ink,599)
h(632,'Can we prove these relationships directly?')
small(644,'The next step is to compare the 130 misses with the 136 successes. Look for short chains of clauses that force the required settings, then test those patterns on fresh locks without listing the keys. A general proof would also need a polynomial bound on the work at every turn.',704)
note(709,'Even certifying all 130 repairs would leave the general problem open. We make no claim of priority.',740)
end()

header(11,'Reproducibility and context' ,'What the evidence supports',
       'The companion experiments include Python code, inputs, generators, certificates, two independent enumerators and examples of both reductions.')
sub(166,'Control checks')
table(178,['Experiment','Result'],[
('Independent census','7,678,499 keys across 300 locks. Per-lock counts agreed.'),
('Small random formulas','180 truth tables and 200,100 checks of individual moves.'),
('Fixed budget of one change','256 hidden formulas. Only the impossible one allowed the move.'),
('Growing budget','256 hidden formulas. All cases matched the extraction test.'),
('One-bit proof depth 0, 2, 4, 6, 8','53, 56, 60, 73, 136 locks had a certified two-sided turn.')],
[185,331],lh=24,sz=9.9)
small(335,'Each reduction test used every subset of the eight possible signed triples on the same three variables. There were 255 solvable inputs and one impossible input. The general claims follow from the proofs. The sample exercises only a narrow case.',397)
small(403,'The 300-formula audit found two locks needing two changes and one needing three among targets with both values present. The other 266 solvable locks needed one. These are exact minima on the audited inputs. They do not estimate how much work is needed for arbitrary formulas.',465)
sub(480,'Selected references and related methods')
refs=[
('[1] Clay Mathematics Institute · P vs NP','https://www.claymath.org/millennium/p-vs-np/','Problem status'),
('[2] Har-Peled · NP Completeness I, Theorem 1.3.2','https://courses.grainger.illinois.edu/cs573/fa2013/lec/lec/01_npc.pdf','3-SAT completeness'),
('[3] Illinois CS 473 · Self-Reduction, Proposition 24.3.3','https://courses.grainger.illinois.edu/cs473/sp2011/Lectures/24_notes.pdf','Recovering a witness'),
('[4] Boolean Lock Lab · The Information Cost of a Safe Turn','https://github.com/helenristov/pnp-lab/tree/2e516eb934e6ce0e8b07c21d4cad06e54e4dcff8/experiments/safe-turns','Earlier model and inputs'),
('[5] Moser & Scheder · A Full Derandomization of Schöning’s k-SAT Algorithm','https://page.math.tu-berlin.de/~felsner/SemWS17-18/k-sat-Moser-Scheder.pdf','Hamming-ball search'),
('[6] Ginsberg, Parkes & Roy · Supermodels and Robustness','https://cdn.aaai.org/AAAI/1998/AAAI98-047.pdf','Repairing small changes'),
('[7] Akshay et al. · What’s Hard about Boolean Functional Synthesis','https://arxiv.org/abs/1804.05507','Circuit synthesis'),
('[8] Anders, Codel & Heule · Simplify, Order, Break, Repeat','https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2026.4','SAT proof methods')]
for j,(title,link,desc) in enumerate(refs):
    url(48,502+j*20,title,link,10)
    text(564,502+j*20,desc,9.1,'S',slate,'right')
note(665,'Robust SAT often seeks one key that tolerates many disturbances [6]. Here a single chosen turn must work for every key. General synthesis studies a broader input-output relation [7]. The lab proofs adapt standard self-reduction and local-search reasoning. The papers cited supply context for these questions and do not report the lab’s experiments.',736)
end()
c.save()
