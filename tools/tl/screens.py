# Exact model of the screen decoder at $CBED (bank 14). Returns the ordered list of PPU writes.
H=16
def prg(rom): return rom[H:H+0x20000] if len(rom)>=H+0x40000 and rom[4]==8 else rom[H:H+rom[4]*0x4000]
def read_cpu(P,pair,addr):
    return P[pair*0x4000+(addr-0x8000)]
def decode(P,pair,ptr):
    writes=[]; st={'addr':0x2000}
    def run(p):
        i=0
        def get():
            nonlocal i
            b=read_cpu(P,pair,p+i); i+=1; return b
        while True:
            c=get()
            if c==0:
                c2=get()
                if c2==0: return
                if (c2&0xF0)==0x20: st['addr']=(c2<<8)|get(); continue
                lo=get(); run((c2<<8)|lo); continue
            n=c&0x3F; kind=c>>6
            if kind==0:
                v=get()
                for _ in range(c): writes.append((st['addr'],v)); st['addr']+=1
            elif kind==1:
                for _ in range(n): writes.append((st['addr'],get())); st['addr']+=1
            elif kind==2:
                rep=get(); v=get()
                for _ in range(rep*n): writes.append((st['addr'],v)); st['addr']+=1
            else:
                rep=get(); start=i
                for _ in range(rep):
                    i=start
                    for _ in range(n): writes.append((st['addr'],get())); st['addr']+=1
    run(ptr); return writes
def descriptors(P):
    out=[]
    for k in range(40):
        o=0x1CAF6-0x0+0  # placeholder
    return out
