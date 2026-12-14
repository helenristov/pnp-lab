"""Generate the README illustration from two checked pairs of complete keys."""
from pathlib import Path
from grids import make, true, literal_bits
from demo import Simple
from flips import find
from html import escape

INK = '#12353e'
TEAL = '#006b60'
LIGHT = '#c1f3df'
GOLD = '#ffce76'
WHITE = '#ffffff'
SLATE = '#536973'
STYLE = 'font-family="DejaVu Sans, Arial, sans-serif"'
ROWS = ('000000000110110000', '011110101110110000')


def draw():
    formula = make(True)
    (t, g, masks), _ = find(Simple(formula))
    assert (t, g) == (1, 4)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 352" role="img">',
           '<title>Two repairs that set dial 1 on</title>',
           '<desc>In each example, both the starting combination and its repaired version pass all 57 clauses. Only the first nine dials change. The final nine are 110110000.</desc>']

    def rect(x,y,w,h,color,r=6):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')

    def word(x,y,label,size=17,color=INK,bold=False,center=False):
        weight = 700 if bold else 400
        anchor = 'middle' if center else 'start'
        svg.append(f'<text x="{x}" y="{y}" {STYLE} text-anchor="{anchor}" '
                   f'font-weight="{weight}" font-size="{size}" fill="{color}">{escape(str(label))}</text>')

    rect(0,0,920,352,'#f0f6f5',14)
    word(26,35,'Two ways to set dial 1 to 1',22,INK,True)
    word(26,62,'Each row shows the first nine bits of a working key. The last nine stay at 110110000.',16,SLATE)
    for j in range(9):
        word(236+j*73,99,'Dial '+str(j+1),15,SLATE,True,True)
    for h,key in enumerate(ROWS):
        x = int(key[::-1],2)
        y = x ^ masks[h]
        assert not true(x,t) and true(y,t)
        assert true(x,g) == true(y,g) == bool(h) and x >> 9 == y >> 9
        assert all(any(true(a,v) for v in c) for a in (x,y) for c in formula)
        start = 111+100*h
        word(26,start+46,'Dial 4 = '+str(h),17,INK,True)
        for k,z in enumerate([x,y]):
            off = start+41*k
            word(124,off+24,['Before','After'][k],15,TEAL if k else SLATE,bool(k))
            for j in range(9):
                changed = j+1 in literal_bits(masks[h],18)
                color = GOLD if j+1==g else LIGHT if k and changed else WHITE
                rect(205+73*j,off,62,35,color)
                word(236+73*j,off+25,int(true(z,j+1)),22,TEAL if k and changed else INK,True,True)
        if not h:rect(26,198,866,1,'#c9dcda',0)
    rect(205,313,18,18,GOLD,4)
    word(233,328,'Read and leave unchanged',15)
    rect(493,313,18,18,LIGHT,4)
    word(522,328,'Flip this bit',15)
    return '\n'.join(svg+['</svg>',''])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    Path(__file__).with_name('turn.svg').write_text(draw(),encoding='utf-8')
