import zlib
def _vlq(n):
    out=bytearray()
    while True:
        x=n&0x7f; n>>=7
        if n==0: out.append(0x80|x); break
        out.append(x); n-=1
    return bytes(out)
def make(src,dst,meta=b''):
    assert len(src)==len(dst)
    p=bytearray(b'BPS1'+_vlq(len(src))+_vlq(len(dst))+_vlq(len(meta))+meta)
    i=0;n=len(dst)
    while i<n:
        j=i
        while j<n and src[j]==dst[j]: j+=1
        if j>i: p+=_vlq(((j-i-1)<<2)|0); i=j; continue      # SourceRead
        while j<n and src[j]!=dst[j]: j+=1
        p+=_vlq(((j-i-1)<<2)|1)+dst[i:j]; i=j                 # TargetRead
    p+=zlib.crc32(src).to_bytes(4,'little')+zlib.crc32(dst).to_bytes(4,'little')
    p+=zlib.crc32(bytes(p)).to_bytes(4,'little')
    return bytes(p)
def apply(src,p):   # independent full BPS applier (all four actions), with checksum checks
    def rd(pos):
        data=0;shift=1
        while True:
            x=p[pos];pos+=1;data+=(x&0x7f)*shift
            if x&0x80: return data,pos
            shift<<=7;data+=shift
    assert p[:4]==b'BPS1'; pos=4
    ss,pos=rd(pos); ts,pos=rd(pos); ms,pos=rd(pos); pos+=ms
    assert zlib.crc32(p[:-4])==int.from_bytes(p[-4:],'little'),'patch crc'
    assert zlib.crc32(src)==int.from_bytes(p[-12:-8],'little'),'wrong source ROM'
    out=bytearray(); so=to=0
    while pos<len(p)-12:
        d,pos=rd(pos); cmd=d&3; ln=(d>>2)+1
        if cmd==0: out+=src[len(out):len(out)+ln]
        elif cmd==1: out+=p[pos:pos+ln]; pos+=ln
        elif cmd==2:
            o,pos=rd(pos); so+=(-1 if o&1 else 1)*(o>>1); out+=src[so:so+ln]; so+=ln
        else:
            o,pos=rd(pos); to+=(-1 if o&1 else 1)*(o>>1)
            for _ in range(ln): out.append(out[to]); to+=1
    assert len(out)==ts and zlib.crc32(out)==int.from_bytes(p[-8:-4],'little'),'target crc'
    return bytes(out)

def make_any(src,dst,meta=b'',k=8):
    """BPS for files of any size: greedy longest match, using SourceRead (same offset), SourceCopy (moved or
    shifted source data) and TargetCopy (runs), else TargetRead. Used for unheadered 256K -> headered 384K."""
    src=bytes(src); dst=bytes(dst)
    idx={}
    for i in range(0,len(src)-k+1):
        idx.setdefault(src[i:i+k],[]).append(i)
    def run(a,ai,b,bi):                      # length of a[ai:] == b[bi:]
        n=0; la=len(a); lb=len(b)
        while ai+n<la and bi+n<lb:
            c=min(256,la-ai-n,lb-bi-n)
            if a[ai+n:ai+n+c]==b[bi+n:bi+n+c]: n+=c; continue
            while a[ai+n]==b[bi+n]: n+=1
            break
        return n
    p=bytearray(b'BPS1'+_vlq(len(src))+_vlq(len(dst))+_vlq(len(meta))+meta)
    so=to=0; lit=bytearray(); i=0; n=len(dst)
    def flush():
        nonlocal lit
        if lit: p.extend(_vlq(((len(lit)-1)<<2)|1)+lit); lit=bytearray()
    def off(d): return _vlq((abs(d)<<1)|(1 if d<0 else 0))
    while i<n:
        best=(0,None,None)
        if i<len(src):
            L=run(src,i,dst,i)
            if L>best[0]: best=(L,'read',i)
        if so<len(src):
            L=run(src,so,dst,i)
            if L>best[0]: best=(L,'scopy',so)
        for c in idx.get(dst[i:i+k],[])[:32]:
            L=run(src,c,dst,i)
            if L>best[0]: best=(L,'scopy',c)
        if i>0 and dst[i]==dst[i-1]:
            j=i
            while j<n and dst[j]==dst[i-1]: j+=1
            if j-i>best[0]: best=(j-i,'tcopy',i-1)
        L,kind,at=best
        if L<4 or (kind!='read' and L<k):
            lit.append(dst[i]); i+=1; continue
        flush()
        if kind=='read': p.extend(_vlq(((L-1)<<2)|0))
        elif kind=='scopy': p.extend(_vlq(((L-1)<<2)|2)+off(at-so)); so=at+L
        else:
            # TargetCopy reads behind the write head byte by byte, so a run from i-1 repeats one byte
            p.extend(_vlq(((L-1)<<2)|3)+off(at-to)); to=at+L
        i+=L
    flush()
    p+=zlib.crc32(src).to_bytes(4,'little')+zlib.crc32(dst).to_bytes(4,'little')
    p+=zlib.crc32(bytes(p)).to_bytes(4,'little')
    return bytes(p)
