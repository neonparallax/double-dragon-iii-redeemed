import textwrap, sys
sys.path.insert(0,'tl')
from lower import code, apply_font
_r=bytearray(open('jp_h.nes','rb').read()); _c=16+0x20000+0x10000
apply_font(_r,_c)
def _row(ch,y):
    if ch==' ': return 0
    o=_c+code(ch)*16; return _r[o+y]|_r[o+8+y]
def clashes(above,below):
    """(clashes with a capital/digit/symbol underneath, all clashes): a descender's bottom row touching the top row below"""
    hard=soft=0
    for a,b in zip(above,below):
        if _row(a,7) & _row(b,0):
            soft+=1
            if b.isupper() or b.isdigit(): hard+=1
    return hard,soft
def collide(above,below): return clashes(above,below)[1]>0
def wrap(text,width=28,maxlines=4):
    best=None
    for w in range(width,18,-1):
        L=[l.replace('~',' ') for l in textwrap.wrap(text,w)]
        if len(L)>maxlines: continue
        h=s=0
        for i in range(len(L)-1):
            a,b=clashes(L[i],L[i+1]); h+=a; s+=b
        score=(h,s,width-w)
        if best is None or score<best[0]: best=(score,L)
        if h==0 and s==0: break
    if best is None or best[0][0]>0: raise ValueError('no wrap without a capital clash: '+text)
    return best[1]
