import sys, textwrap
sys.path.insert(0,'tl'); sys.path.insert(0,'.')
from screens import decode
from lower import code
from script import SCREENS, HIRUKO_LABEL, HIRUKO_SPEECH, SCREEN6_2P, ENDING_ALONE
from safewrap import wrap as safe_wrap, collide
DESC=0x1CAF6           # PRG offset of the screen descriptor table (bank 14, $CAF6)
PAIR=9                 # new pair: banks 18 ($8000) + 19 ($A000)
KANA=set(range(0x81,0xC1))|set(range(0xC1,0xFA))|{0x2A,0x28,0x29}
W=28
def enc(s,space=0x00): return [space if c==' ' else code(c) for c in s]

def wrap(paras, gap=False):
    out=[]
    for k,p in enumerate(paras):
        if gap and k: out.append('')
        out+=safe_wrap(p,W,8)
    return out

def text_rows(nt):
    rows=[]
    for r in range(17,27):
        row=[nt.get(0x2000+r*32+c,0) for c in range(32)]
        if sum(x in KANA for x in row)>=2: rows.append(r)
    return rows

def layout(nt, heading, paras):
    jp=text_rows(nt)                     # rows holding Japanese text (incl. dakuten rows)
    first=min(jp); last=max(jp)
    for r in range(first-1, last+1):
        for c in range(32):
            if nt.get(0x2000+r*32+c,0) in KANA or r in jp: nt[0x2000+r*32+c]=0x00
    lines=([heading,""] if heading else [])+wrap(paras, gap=len(paras)>1)
    textr=[r for r in jp if any(nt_orig_has(r) for _ in [0])] if False else None
    n=len(lines)
    if first+1+2*(n-1)<=24: top,step=first+1,2          # spaced like the Japanese when it fits
    else:
        top,step=first,1
        if top+n-1>25: top=25-(n-1)
    width=max(len(l) for l in lines); col=(32-width)//2
    assert top+step*(n-1)<=25 and top>=17,(lines,top,step)
    for i,l in enumerate(lines):
        r=top+step*i; c0=(32-len(l))//2 if (heading and i==0) else col
        for k,v in enumerate(enc(l)): nt[0x2000+r*32+c0+k]=v
    return lines,top,step

def encode(nt_items):
    """flat re-encode: one address command per contiguous span, then literal/run chunks"""
    out=bytearray(); items=sorted(nt_items)
    spans=[]; cur=None
    for a,v in items:
        if cur and a==cur[0]+len(cur[1]): cur[1].append(v)
        else:
            cur=[a,[v]]; spans.append(cur)
    for a,vals in spans:
        out+=bytes([0x00,a>>8,a&0xFF]); i=0
        while i<len(vals):
            r=1
            while i+r<len(vals) and vals[i+r]==vals[i] and r<63: r+=1
            if r>=3: out+=bytes([r,vals[i]]); i+=r; continue
            j=i; lit=[]
            while j<len(vals) and len(lit)<63:
                r2=1
                while j+r2<len(vals) and vals[j+r2]==vals[j] and r2<3: r2+=1
                if r2>=3: break
                lit.append(vals[j]); j+=1
            out+=bytes([0x40|len(lit)])+bytes(lit); i=j
    return bytes(out+b'\x00\x00')

def drawer_string(lines, first_row, clear_rows):
    """F3E0 format: [lo][hi] tiles (01 = next segment, 00 = end); spaces must be 0x20"""
    out=bytearray()
    for k,r in enumerate(clear_rows):
        a=0x2000+r*32+2
        l=lines[k] if k<len(lines) else ''
        width=28; col=2
        s=l.ljust(width)
        if out: out.append(0x01)
        out+=bytes([a&0xFF,a>>8])+bytes(enc(s,0x20))
    return bytes(out+b'\x00')

def build_pair(P):
    """returns (bank18+bank19 bytearray, descriptor patches {index: new ptr}, hiruko pointers, report, bytes used)"""
    data=bytearray(); org=0x8000; patches={}; report=[]
    for idx,(heading,paras) in SCREENS.items():
        d=P[DESC+8*idx:DESC+8*idx+8]; ptr=d[0]|d[1]<<8; pair=d[7]
        w=decode(P,pair,ptr); nt={}
        for a,v in w: nt[a]=v
        lines,top,step=layout(nt,heading,paras)
        blob=encode(nt.items())
        patches[idx]=org+len(data); data+=blob
        report.append((idx,lines,top,step,len(blob)))
    # 2-player copy of screen 6
    d=P[DESC+8*6:DESC+8*6+8]; w=decode(P,d[7],d[0]|d[1]<<8); nt={}
    for a,v in w: nt[a]=v
    lines,top,step=layout(nt,*SCREEN6_2P)
    blob=encode(nt.items()); patches['6_2P']=org+len(data); data+=blob; report.append(('6_2P',lines,top,step,len(blob)))
    # 2-player endings when the other brother has died: same pictures as descriptors 9/10, new text
    for idx,(heading,paras) in ENDING_ALONE.items():
        d=P[DESC+8*idx:DESC+8*idx+8]; w=decode(P,d[7],d[0]|d[1]<<8); nt={}
        for a,v in w: nt[a]=v
        lines,top,step=layout(nt,heading,paras)
        blob=encode(nt.items()); patches[f'{idx}_alone']=org+len(data); data+=blob; report.append((f'{idx}_alone',lines,top,step,len(blob)))
    # Hiruko label on descriptor 7's picture screen
    d=P[DESC+8*7:DESC+8*7+8]; w=decode(P,d[7],d[0]|d[1]<<8); nt={}
    for a,v in w: nt[a]=v
    for c in range(32): 
        if nt.get(0x2000+18*32+c,0) in KANA: nt[0x2000+18*32+c]=0
    l=HIRUKO_LABEL; c0=(32-len(l))//2
    for k,v in enumerate(enc(l)): nt[0x2000+18*32+c0+k]=v
    blob=encode(nt.items()); patches[7]=org+len(data); data+=blob; report.append((7,[l],18,1,len(blob)))
    # Hiruko speech (drawer screens 3, 4)
    hp=[]
    for s in HIRUKO_SPEECH:
        L=safe_wrap(s,W,5)
        blob=drawer_string(L,20,[20,21,22,23,24])
        hp.append(org+len(data)); data+=blob; report.append(('hiruko',L,20,1,len(blob)))
    assert len(data)<0x3FFF
    banks=bytearray(data)+b'\xff'*(0x4000-len(data)); banks[0x3FFF]=PAIR
    return banks,patches,hp,report,len(data)
