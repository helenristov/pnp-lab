from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from xml.sax.saxutils import escape
import re
from typeset import prepare

W,H=612,792
L,R=48,564
U=R-L
navy='#112C34'; ink='#1B3036'; muted='#455E65'; teal='#006C65'; turquoise='#6CE6CB'; mint='#DDF6EF'; paper='#FFFFFF'; line='#C8D8D8'; lavender='#EDEAF6'; purple='#6C4488'; fog='#F0F5F5'; rust='#9D422D'
c=canvas.Canvas(prepare('Safe-Groups.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('How many dials can we set safely? | Boolean Lock Lab')
c.setAuthor('Boolean Lock Lab | Analysis prepared with ChatGPT')
c.setSubject('Bounded autarkies and conditional choices in 3-SAT, with a sharp bound for a parity construction.')
def col(h): return HexColor(h)
def rect(x,y,w,h,color,rad=0):
 c.setFillColor(col(color))
 c.roundRect(x,H-y-h,w,h,rad,stroke=0,fill=1)
def rule(y,x=L,w=U,color=line,s=.65):
 c.setStrokeColor(col(color));c.setLineWidth(s);c.line(x,H-y,x+w,H-y)
def txt(x,y,s,font='S',sz=11,color=ink,align='left'):
 face=fm.getFont(font).face
 missing=[a for a in s if ord(a) not in face.charWidths]
 if missing: print('missing',font,missing)
 c.setFillColor(col(color)); c.setFont(font,sz)
 if align=='right': c.drawRightString(x,H-y,s)
 elif align=='center': c.drawCentredString(x,H-y,s)
 else: c.drawString(x,H-y,s)
def p(y,s,fs=11.05,leading=15.65,f='L',x=L,w=U,color=ink,align=TA_LEFT):
 s=re.sub(r'\{([^}]+)\}',lambda m:'<font name="D" size="%.2f">%s</font>'%(fs*.963,m.group(1)),s)
 s=re.sub(r'`([^`]+)`',lambda m:'<font name="M" size="%.2f">%s</font>'%(fs*1.02,m.group(1)),s)
 st=ParagraphStyle('body',fontName=f,fontSize=fs,leading=leading,textColor=col(color),alignment=align,splitLongWords=0,allowWidows=1,allowOrphans=1)
 a=Paragraph(s,st)
 _,h=a.wrap(w,H*2)
 a.drawOn(c,x,H-y-h)
 return y+h
def sub(y,s):
 txt(L,y+14,s,'SB',15.1,navy)
 return y+21
def head(n,topic):
 c.bookmarkPage('pg'+str(n));c.addOutlineEntry(topic,'pg'+str(n))
 rect(L,26,5,11,teal);rect(L+7,30,5,7,purple);rect(L+14,23,5,14,teal)
 txt(L+28,36,'BOOLEAN LOCK LAB','SB',9.6,teal)
 txt(L+130,36,'/   RESEARCH NOTE  04','M',8.6,muted)
 txt(R,36,topic.upper(),'M',8.7,muted,'right')
 rule(47)
 rule(751)
 txt(L,768,'13 DEC 2026     /     EXPLORATORY ANALYSIS','M',8.1,muted)
 txt(R,768,f'{n:02d}  /  06','M',8.8,teal,'right')
def end(n,y):
 print('page',n,'ends at',round(y,1));c.showPage()
def title(s,sz=26.8):
 assert fm.stringWidth(s,'LB',sz)<U,(s,fm.stringWidth(s,'LB',sz))
 txt(L,84,s,'LB',sz,navy)
def caption(y,s):
 return p(y,s,9.7,12.5,'S',color=muted)
def step(y,i,name,s):
 txt(L,y+11,str(i).zfill(2),'M',11,teal)
 return p(y,'<b>'+name+'</b> '+s,10.8,14.7,'S',x=L+28,w=U-28)+7
def box(y,h,fill=fog):
 rect(L,y,U,h,fill,6)
def center(y,s,sz=12.5,color=teal):
 txt(W/2,y,s,'D',sz,color,'center')
def cite(y,num,s,url):
 txt(L,y+9,'['+str(num)+']','M',8.5,teal)
 bottom=p(y,s,9.05,11.3,'S',x=L+20,w=U-22,color=muted)
 c.linkURL(url,(L,H-bottom-1,R,H-y+2),relative=0,thickness=0)
 return bottom+2.5
def note(y,body,fs=11.2):
 height=Paragraph(re.sub(r'[{}]','',body),ParagraphStyle('measure',fontName='S',fontSize=fs,leading=15.3)).wrap(U-32,1000)[1]+22
 box(y,height,mint)
 bottom=p(y+9,body,fs,15.3,'S',x=L+14,w=U-28,color=navy)
 return max(bottom+10,y+height)
def table(y,heads,rows,widths,ht=24):
 assert sum(widths)==U
 for j,row in enumerate([heads]+rows):
  rect(L,y,U,ht,navy if j==0 else (fog if j%2 else paper),2)
  x=L
  for i,(a,width) in enumerate(zip(row,widths)):
   font='SB' if j==0 or i==0 else 'S'
   sz=10.3 if j else 9.65
   assert fm.stringWidth(a,font,sz)<width-8,(a,width)
   txt(x+(10 if i==0 else width/2),y+ht/2+3.6,a,font,sz,paper if j==0 else (teal if i==0 else ink),'left' if i==0 else 'center')
   x+=width
  y+=ht
 rule(y)
 return y
def eq(y,s):
 box(y,34,fog)
 center(y+21.6,s,12,navy)
 return y+43

from pathlib import Path
import json,sys
root = Path(__file__).resolve().parents[2] / 'experiments' / 'safe-groups'
sys.path.insert(0,str(root))
from design import PRIVATE
def data(file):
 return json.loads((root/'results'/(file+'.json')).read_text())
threshold = data('threshold')
transforms = data('transforms')
samples = data('sample')
def body(y,s):
 return p(y,s,10.95,15.25)
def tag(y,s,color=teal):
 txt(L,y+10,s.upper(),'SB',9.6,color)
 return y+16

# 1
head(1,'The 28-dial puzzle')
title('How many dials can we set safely?')
y=p(99,'An earlier search stalled on a lock with 26,411 keys. A new search found five dials that settle 18 rules at once. Six moves open the lock.',13,18,'S',color=teal)
y=body(y+11,'A dial reads 0 or 1. Each rule lists three ways to pass, and one is enough. A key must pass every rule. The trick here is to choose a few dials that already pass <i>every rule they appear in</i>. Then the remaining dials can never undo that work.')
y+=12
box(y,113,navy)
txt(L+15,y+18,'FIRST MOVE     /     THE SIX DIALS IN THE FIRST BLOCK','M',8.75,turquoise)
for j,b in enumerate('01000?'):
 x=L+15+j*43
 rect(x,y+31,36,48,('#22454D' if j<5 else '#3C4A5C'),5)
 txt(x+18,y+46,'x'+str(j+5),'M',9.2,'#C2DAD8','center')
 txt(x+18,y+68,b,'M',18,turquoise if j<5 else paper,'center')
txt(L+294,y+46,'18 of 18 rules pass','SB',16,paper)
txt(L+294,y+64,'Dial 10 can be 0 or 1.','S',11.1,turquoise)
txt(L+294,y+79,'Gate 1 can be 0 or 1, too.','S',11.1,turquoise)
txt(L+15,y+99,'Example    (x₆ ∨ x₇ ∨ ¬x₁₀)   passes because x₆ = 1.','D',10.15,paper)
y=body(y+124,'This is an <b>autarky</b> [1]. Any key for the remaining rules can be combined with these five settings. We can lose some original keys in the process. We only need to keep one when a key exists.')
y=body(y+9,'<b>What does that save?</b> Five fixed bits leave {2²³} possible endings. Every one of those 8,388,608 strings already passes the same 18 rules. Only 7,546 pass the remaining 58. We can leave those 18 rules out of every later decision.')
y=sub(y+11,'From 76 rules to a verified key')
rows=[]
for i,s in enumerate(threshold['trace']['steps']):
 v=s['literals']
 span=str(abs(v[0]))+('–'+str(abs(v[-1])) if len(v)>1 else '')
 rows.append([str(i+1),span,''.join(str(int(a>0)) for a in v),str(s['removed']),str(s['remaining'])])
y=table(y+2,['Move','Dials','Set to','Rules removed','Rules left'],rows,[68,112,95,120,121],20.3)
y+=11
box(y,49,mint)
txt(L+13,y+19,'1100    010000    010000    010000    010000','M',13.2,teal)
txt(L+13,y+36,'Four gates, then four six-dial blocks. Unused dials default to zero. All 76 rules pass.','S',10,navy)
y=body(y+61,'The method solves this entire family. It also has a clear limit. On 900 sampled locks with 10 to 64 dials, the combined methods removed no more rules than the simplest one-dial test. A general polynomial-time procedure for choosing a safe move remains out of reach.')
y=caption(y+10,'Boolean Lock Lab  /  Prepared with ChatGPT. This exploratory study follows the 28-dial example in Note 03 [2].')
end(1,y)

# 2
head(2,'Search and minimum size')
title('Finding five dials from the rules')
y=body(100,'The solver receives only the clauses and a size limit k. It has no key, block labels or instructions to start at dial 5. A group is a nonempty choice of active dials together with their values.')
y=step(y+11,1,'Start with a single setting.','Try each dial at 0 and 1. Seek a touched rule with no true chosen literal.')
y=step(y,2,'Repair the first such rule.','At least one literal is already false. That leaves at most two unset dials. Try each way to make one of their literals true. Stop that branch if there is no option or the size limit has been reached.')
y=step(y,3,'Remove the settled rules.','If every touched rule has a true chosen literal, save the group, delete those rules and restart. If all starts fail and rules remain, report UNKNOWN.')
y=body(y+3,'<b>Why it finds a group whenever one fits.</b> Take a qualifying group of size at most k. One start agrees with it. As long as the choices stay inside that group, it must supply a true literal for any rule needing repair. The search tries that branch. It succeeds by size k, possibly earlier.')
y=body(y+9,'The search visits at most {2n(2ᵏ − 1)} nodes per round, with polynomial work per node and at most n successful rounds. The time is polynomial for fixed or logarithmic k. The run on page 1 visited 671 partial choices in total.')
y=body(y+8,'<b>Order.</b> Deleting a fixed group leaves any other valid on its still-active dials. Surviving rules contain no deleted dials. Either order can remove the same union of rules, skipping empty groups. Induction on clause count gives the same final rules for all maximal runs using only fixed groups at the same cap.')
y=sub(y+12,'Why four cannot work on this family')
y=body(y+1,'Take r gates, {r ≥ 3}. Add {gᵢ ∨ gⱼ ∨ ¬gₖ} for each {i &lt; j &lt; k}. Give each gate g six private dials, numbered 1 to 6 within that block. Use these 16 rules, where a minus sign asks for zero.')
y+=9
box(y,72,fog)
for i,row in enumerate(PRIVATE):
 txt(L+14+(i%4)*126,y+16+(i//4)*16,'('+' '.join('%2d'%a for a in row)+')','M',11,navy)
y=body(y+80,'Add {g ∨ ¬x₁ ∨ x₂} and {¬g ∨ ¬x₁ ∨ ¬x₄}. A group choosing only gates cannot settle both connectors of any chosen gate. A group choosing private dials must settle every inner rule it touches in that block, even if it also chooses gates.')
y=body(y+9,'<b>Finite check.</b> On the 16 inner rules, the number of signed groups of sizes 1 to 4 is {12 + 60 + 160 + 240 = 472}. For each, compare the rules containing a chosen dial with those containing a true chosen literal. None match. Conversely, {01000} on the first five settles all 18. Repeat for each block, then set the remaining gates to 1. Thus five is the exact minimum for a first autarky for every r.')
y=caption(y+10,'Independent check on all 28 dials. No hits among 355,376 settings of sizes 1–4. Exactly 20 hits among 3,144,960 settings of size 5. The lower bound concerns autarkies. Even a single setting can still preserve a solution.')
end(2,y)
# 3
head(3,'Conditional settings')
title('Can the answer wait?')
y=body(100,'A helper dial must read 1 exactly when its two neighbors disagree. We can leave it unset until we know the neighbors. This operation is exclusive OR, written XOR or {⊕}.')
y=sub(y+12,'Two ways to remove a group')
y+=4
for i,(a,b,d) in enumerate([('A fixed choice','∃ inside   ∀ outside','One inside setting passes all the rules the group touches, whatever happens outside.'),('A deferred choice','∀ outside   ∃ inside','Every outside setting has a response inside the group that passes all its touched rules.')]):
 x=L+265*i
 rect(x,y,251,99,lavender if i==0 else mint,6)
 txt(x+13,y+21,a,'SB',12.6,purple if i==0 else teal)
 txt(x+13,y+41,b,'D',11,navy)
 p(y+50,d,10.7,13.4,'S',x=x+13,w=226)
y=body(y+110,'Both tests leave outside-only rules to be solved later. Deferral requires an answer even for outside settings that could never open the lock. Preserving just one key would suffice for SAT.')
y=sub(y+12,'A controlled example with 244 dials')
y=body(y+1,'For each of the 27 adjacent pairs of original dials, add eight helpers equal to the XOR of the pair. Link the eight in a loop where each 1 requires the next helper to be 1. These extra implications leave every original key with exactly one extension.')
y+=11
ty=table(y,['Left','Right','Eight helpers'],[['0','0','00000000'],['0','1','11111111'],['1','0','11111111'],['1','1','00000000']],[123,123,270],18.5)
y=body(ty+11,'No single dial qualifies for deferral here. Some outside settings force a helper both ways. Together, the eight helpers always have an answer. The search finds 27 groups and sets aside 216 dials and 1,296 rules. Its remaining 76 rules are the original puzzle.')
y=sub(y+11,'How to discover the table')
y=body(y+1,'Join two dials if they share a rule. Try removing every set of zero, one or two dials from this graph. Examine each connected component left behind. Its only outside neighbors are among the removed dials. Keep candidates with at most two inside literals per touched rule.')
y=body(y+8,'For each of at most four neighbor settings, the inside problem is now 2-SAT. Solve it through the implication graph [3]. If every row passes, store one response per row and remove the touched rules. Each pass costs polynomial time. Restore the groups in reverse order.')
y=caption(y+10,'The one-dial test checks for opposite demands. For each pair of rules asking for different values of the dial, the remaining literals must contain a complementary pair. Otherwise an outside setting can make both demands at once.')
end(3,y)

# 4
head(4,'A sharp lower bound')
title('The same keys can hide every small group',23.2)
y=body(100,'Start with any lock F on {n ≥ 2} dials. Draw a complete graph on vertices 0 through n. Every edge is a dial, for a total of {N = n(n + 1)/2}. Keep F on the n edges from vertex 0, called the star. All other edges are new helpers. Require an even number of ones on every triangle.')
y+=11
box(y,134,fog)
pts=[(145,74),(145,21),(73,111),(217,111)]
for i in (1,2,3):
 for j in range(i+1,4):
  a,b=pts[i],pts[j]
  c.setStrokeColor(col(purple));c.setLineWidth(2.2)
  c.setDash(4,2.4);c.line(a[0],H-y-a[1],b[0],H-y-b[1]);c.setDash()
for i in (1,2,3):
 a,b=pts[0],pts[i]
 c.setStrokeColor(col(teal));c.setLineWidth(2.3);c.line(a[0],H-y-a[1],b[0],H-y-b[1])
for i,(x,dy) in enumerate(pts):
 c.setFillColor(col(navy));c.circle(x,H-y-dy,9,fill=1,stroke=0)
 txt(x,y+dy+3.3,str(i),'SB',9.3,paper,'center')
txt(250,y+23,'ONE EDGE PER DIAL   /   n = 3','M',9.35,muted)
txt(250,y+44,'Solid edges carry the original bits.','SB',11.4,teal)
txt(250,y+62,'Dashed edges carry their pairwise XORs.','SB',11.4,purple)
txt(250,y+87,'y₀ᵢ = xᵢ      yᵢⱼ = xᵢ ⊕ xⱼ','D',11.8,navy)
p(y+97,'Each triangle excludes 001, 010, 100 and 111. Four three-literal clauses enforce exactly this condition.',9.8,12.2,'S',x=250,w=293,color=muted)
y=body(y+145,'The triangles through 0 uniquely determine every helper. The other triangles then pass because each original bit occurs twice in their XOR. Every input key extends in exactly one way. The construction uses four clauses for each triple of vertices and takes polynomial time.')
y=body(y+9,'<b>Fixed groups.</b> If a group chooses any edge of a triangle but leaves an edge unset, the remaining bits can complete it to odd parity. The corresponding failed clause is touched. Thus all three edges must be chosen. This spreads through the complete graph. The only possible nonempty fixed groups are full keys.')
y=sub(y+11,'A deferred group must contain at least N − n edges')
y=body(y+1,'<b>1. One component reaches almost every vertex.</b> Let D be a nonempty deferred set. Take a connected component C of the edges in D containing an edge uv. If two vertices a and b lie outside C, the four edges from u and v to them are outside D. Set their labels to demand opposite values for uv in triangles uva and uvb. Both triangles are touched. This is impossible, so at most one vertex lies outside C.')
y=body(y+9,'<b>2. The touched triangles force every triangle.</b> Write all edge labels as a symmetric bit matrix Y with diagonal zero. For each uv in D the two endpoint rows differ by the same XOR bit {yᵤᵥ} in every column, by the triangle equations. This property passes along paths by XOR. For any u and v in C the difference is again {yᵤᵥ}, by looking in column u. Every triangle has two vertices in C and therefore passes.')
y=body(y+9,'<b>3. Count the outside edges.</b> Every cycle now has even XOR, since edge labels are pairwise XORs of vertex bits. An outside cycle could be assigned odd XOR. Hence the outside edges form a forest and number at most n. The bound is attained by deferring all helpers and leaving the star. No clause of F is touched in this choice.')
y=caption(y+12,'The bound concerns these two safety tests. A solver can still use the triangle equations directly. The next page shows how.')
end(4,y)
# 5
head(5,'Algebra and independent checks')
title('When 378 dials can wait')
y=body(100,'The expanded lock has 406 dials and 14,692 rules. A nonempty fixed group needs all 406 dials. A deferred group needs at least 378. Can we find it from the clauses alone?')
y=sub(y+12,'A test using binary equations')
y=step(y+3,1,'Read each triple.','Four distinct forbidden patterns of the same parity force the opposite parity. Record that equation. Keep the unrecognized clauses separate [4].')
y=step(y,2,'Find the private dials.','Mark dials occurring only in the extracted equations. Use Gaussian elimination modulo two, choosing pivots only in those private columns. All other dials stay as inputs.')
y=step(y,3,'Check for restrictions on the inputs.','Keep the equations in place if a nonzero condition on the inputs or a contradiction survives. Otherwise every input has an extension. Store the pivot rows and reconstruct the helpers after solving the remaining clauses.')
y+=4
box(y,78,navy)
for i,(num,label) in enumerate([('3,654','equations found'),('378','independent pivots'),('28','original dials left')]):
 x=L+86+172*i
 txt(x,y+34,num,'M',21,turquoise,'center')
 txt(x,y+56,label,'S',10.6,paper,'center')
y=body(y+91,'All 14,616 triangle clauses could be removed. The five-dial method solved the remaining 76 rules. Restoring the helper bits produced a key that passed all 14,692 rules. The same procedure worked on five copies with the dial labels, polarities, rules and literal order shuffled.')
y=body(y+9,'<b>Control.</b> We also expanded the two 31-dial cases S and U from Note 03 to 496 dials. The algebra removed 465 helpers from each. Both original problems still remained undecided. The earlier probe with a two-dial budget then found a key for S and proved U impossible.')
y=sub(y+11,'Checking the bound independently')
y=body(y+1,'With only the triangle rules, a nonempty deferred set works exactly when its outside edges form a forest. Page 4 proves necessity. For sufficiency, put 0 at one root of each tree and propagate vertex bits along the edges using XOR. Label every edge by the XOR of its endpoints. This extends any outside setting [5].')
rows=[]
for d in transforms['enumeration']:
 rows.append([str(d['originals']+1),str(d['dials']),f"{sum(d['tested'].values()):,}",str(d['minimum']),str(d['passed'][str(d['minimum'])])])
y=table(y+10,['Vertices','Dials','Sets tested','Minimum size','Sets at minimum'],rows,[84,75,110,113,134],19.8)
y=caption(y+9,'We checked all nonempty sets and all full bit strings on these graphs directly against the clauses, without elimination. Every classification agreed with the forest test. Adding F may invalidate particular forests. The star still works.')
end(5,y)

# 6
head(6,'Evidence and limits')
title('Where the shortcut stops')
y=body(100,'Removing the triangle helpers leaves the original problem intact. The next two checks test how often these methods help when the structure is different.')
y=sub(y+11,'A two-key lock that defeats the combined method')
y=body(y+1,'Arrange at least six dials in a ring. Require each 1 to imply a 1 on the next dial. Write each implication as two clauses by adding the next-but-one dial once with each sign. The only keys are all zeros and all ones. Either value of any one dial keeps a key possible.')
y=body(y+8,'A fixed 1 forces the whole ring forward and a fixed 0 forces it backward. A deferred run between two distinct outside dials fails if the preceding dial is 1 and the following dial is 0. With at most one outside dial, some rule has all three dials inside, so the table test skips it. There is no full parity pattern. At limit five the tests stall on 6, 12, 30 and 60 dials. Raising the limit to six opens the six-dial ring. Combining each padded pair exposes an easy 2-SAT problem at every size.')
y=sub(y+11,'The baseline comparison')
y=body(y+1,'At each of 15 sizes we drew 100 formulas, each with 4n distinct signed triples on n dials. A separate exact counter checked satisfiability and each recovered key was verified. The baseline repeatedly sets a dial that occurs with only one sign. The combined run uses parity, tables, groups of up to five and single-dial deferral, without the earlier probe.')
stats=[]
for label,start,stop in [('4–5',4,5),('6–9',6,9),('10–16',10,16),('20–64',20,64),('Total',4,64)]:
 use=[v for k,v in samples.items() if start<=int(k)<=stop]
 stats.append([label,f'{len(use)*100:,}']+[f"{sum(v[s] for v in use):,}" for s in ('sat','pure_any','all_any','all_extra','all_full')])
y=table(y+10,['Dials','Locks','Has key','Baseline','Combined','More','Solved'],stats,[77,70,72,80,88,62,67],19.2)
y=caption(y+6,'Baseline and Combined count locks with any deletion. More counts inputs where Combined deleted more clauses. Solved means all clauses were removed and a key verified. At n ≤ 5 the group can cover the entire lock.')
y+=10
y=note(y,'<b>What would prove P = NP?</b> A deterministic polynomial-time rule that always sets a new dial and preserves a key whenever one exists would suffice. Repeat on each residual formula, then check the key. Our tests can stall on solvable locks. P versus NP stays open [6].',10.65)
y=tag(y+10,'Sources   /   select a line to open')
refs=[
 ('Heule and van Maaren, Look-Ahead Based SAT Solvers, §5.4.2. Autarkies and their use in SAT.', 'https://www.cs.cmu.edu/~mheule/publications/p01c05_lah.pdf#page=22'),
 ('Boolean Lock Lab, Can we open any 3-SAT lock? Note 03, pp. 2–4. Prior experiment and block construction.', 'https://github.com/helenristov/pnp-lab/blob/91cb9b9344b060a0afe0f10852ef59d1b7ebdb59/papers/One-Safe-Dial.pdf'),
 ('Aspvall, Plass and Tarjan (1979), A linear-time algorithm for testing the truth of certain quantified Boolean formulas.', 'https://doi.org/10.1016/0020-0190(79)90002-4'),
 ('Soos and Bryant (2023), Proof Generation for CDCL Solvers Using Gauss-Jordan Elimination. Background on XOR in SAT.', 'https://arxiv.org/abs/2304.04292'),
 ('Cornell University, Positive and Negative Relationships. Structural balance in complete signed graphs.', 'https://courses.cit.cornell.edu/info204_2007sp/balance.pdf'),
 ('Clay Mathematics Institute, P vs NP. Statement of the general problem.', 'https://www.claymath.org/millennium/p-vs-np/')]
for i,(s,url) in enumerate(refs):
 y=cite(y,i+1,s,url)
end(6,y)
c.save()
