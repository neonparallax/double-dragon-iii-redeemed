# Double Dragon III: Core (checkpoints + 1 continue + counter) and Pit Damage, US + Rosetta Stone T-Eng
import zlib
from asm import assemble
H=16
TABLE=[0,0,2, 3,4, 5,6,6, 8,9, 10,11,11,11,11]   # restart area for each area: mission start, or its building entrance
V={
 'US': dict(base='us_h.nes', tbl=0x9CBB, refill=0x9C81, hp=0x54, go_hook=0xF089, start_cont=0x1E26B,
            m4=0x1CE0, m1chk=0x16F9, draw_hook=0xF39F, drawer=0xF3B9,
            pick=0xF6EA, try_=0xF6FB, rr=0xF719, ctr=0xF72E, e12=0xFCCF, eland=0x9A23, kill12=0x8630),
 'JP': dict(base='tr_h.nes', tbl=0x9D93, refill=0x9D59, hp=0x5E, go_hook=0xF08C, start_cont=0x1E276,
            m4=0x1938, m1chk=0x17D2, draw_hook=0xF0AD, drawer=0xF3E0,
            pick=0xFCCF, try_=0xF731, rr=0x8988, ctr=0xAB49, trk=0xCE45, eland=0x9A18, kill12=0x8640),
}
def build(ver,comps,dst=None,dmg=0x0C,base=None):
    v=V[ver]; d=bytearray(base if base is not None else open(v['base'],'rb').read()); US=ver=='US'
    def off(bank,cpu):
        base={14:0xC000,15:0xE000,13:0xA000}.get(bank,0x8000)
        return H+bank*0x2000+(cpu-base)
    def w(bank,cpu,bs,expect=None,free=False):
        o=off(bank,cpu)
        if expect is not None: assert d[o:o+len(expect)]==bytes(expect),(ver,bank,hex(cpu),d[o:o+len(expect)].hex())
        if free: assert all(b==0xFF for b in d[o:o+len(bs)]),(ver,bank,hex(cpu),'not free')
        d[o:o+len(bs)]=bytes(bs)
    if US:  # US: new code lives in the debug-menu block, dead in retail ($F6E5 LDA $FFF6 / BPL $F74E; $FFF6 = 00)
        assert d[off(15,0xF6E5):off(15,0xF6EA)]==bytes([0xAD,0xF6,0xFF,0x10,0x64]) and d[H+0x1FFF6]==0 and d[off(15,0xF74E)]==0x60
    if 'C' in comps:
        # 1) restart table: building-entrance checkpoints
        t=off(12,v['tbl']); assert list(d[t:t+15])==[0,0,0,3,3,5,5,5,8,8,10,10,10,10,10]; d[t:t+15]=bytes(TABLE)
        # 2) every continue refills health + weapons like a mission start (checkpoints aren't mission starts)
        rr,_=assemble(v['rr'],[('abs',0xBD,v['tbl']),[0x48],('abs',0x20,v['refill']),
            [0xA9,v['hp'], 0x8D,0x5D,0x04, 0x8D,0x5E,0x04, 0x68, 0x60]])
        if US: assert v['rr']+len(rr)<=v['ctr']; w(15,v['rr'],rr)
        else: assert len(rr)<=24; w(12,v['rr'],rr,free=True)
        w(15,v['go_hook'],[0x20,v['rr']&0xff,v['rr']>>8],[0xBD,v['tbl']&0xff,v['tbl']>>8])
        # 3) 1 continue from the start; Mission 4 adds the original's 1; continue offered in Mission 1 too
        o=H+v['start_cont']; assert d[o-1:o+4]==bytes([0xA9,0x00,0x8D,0x70,0x04]); d[o]=0x01
        o=H+13*0x2000+v['m4']; assert d[o:o+5]==bytes([0xA9,0x01,0x8D,0x70,0x04]); d[o:o+5]=bytes([0xEE,0x70,0x04,0xEA,0xEA])
        o=H+12*0x2000+v['m1chk']; assert d[o:o+2]==bytes([0xF0,0x06]); d[o:o+2]=bytes([0xEA,0xEA])
        # 4) counter: "CONTINUE n" (n = continues you have now, including the one on offer), written while the screen is off
        digit=[0xAD,0x02,0x20, 0xA9,0x21,0x8D,0x06,0x20, 0xA9,0x14,0x8D,0x06,0x20, 0xAD,0x70,0x04, 0x18,0x69,0x31, 0x8D,0x07,0x20]
        if US:   # generic screen loader: only on the continue screen ($35 bit 4)
            ct,_=assemble(v['ctr'],[('abs',0x20,v['drawer']),[0xA5,0x35,0x29,0x10],('br',0xF0,'r'),digit,('label','r'),[0x60]])
            assert v['ctr']+len(ct)<=0xF74E,len(ct); w(15,v['ctr'],ct)
            w(15,v['draw_hook'],[0x20,v['ctr']&0xff,v['ctr']>>8],[0x20,v['drawer']&0xff,v['drawer']>>8])
        else:    # T-Eng draws the continue screen with its own call; banks 12/13 are mapped there
            ct,_=assemble(v['ctr'],[('abs',0x20,v['drawer']),digit,[0x60]])
            assert v['ctr']+len(ct)<=0xAB85; w(13,v['ctr'],ct,free=True)
            w(15,v['draw_hook'],[0x20,v['ctr']&0xff,v['ctr']>>8],[0x20,v['drawer']&0xff,v['drawer']>>8])
    if 'P' in comps:
        T=v['try_']
        tr,_=assemble(T,[[0xE0,0x02],('br',0xB0,'no'),[0xBD,0x5D,0x04, 0xC9,dmg+1],('br',0x90,'no'),
            [0xE9,dmg, 0xB4,0x74, 0x99,0xD8,0x04, 0xA9,0xC0, 0x99,0xD3,0x04, 0xA9,0x00, 0x95,0x3C, 0x60],
            ('label','no'),[0x18,0x60] if US else [0xA9,0x00, 0x18, 0x60]])
        P=v['pick']
        pk,_=assemble(P,[[0x95,0xE9, 0xA0,0x03],('label','l'),[0xB9,0xD3,0x04, 0xC9,0xC0],('br',0xF0,'f'),
            [0x88],('br',0x10,'l'),[0xA0,0x03],('label','f'),[0x60]])
        if US:
            assert P+len(pk)<=T and T+len(tr)<=v['rr'],(len(pk),len(tr))
            w(15,P,pk); w(15,T,tr)
            e12,_=assemble(v['e12'],[('abs',0x20,T),('br',0xB0,'r'),[0xA9,0x00,0x95,0x3C,0x9D,0x5D,0x04],
                ('abs',0x4C,0x8637),('label','r'),[0x60]])
            w(15,v['e12'],e12,free=True)
            w(12,v['kill12'],[0x4C,v['e12']&0xff,v['e12']>>8],[0xA9,0x00,0x95])
            w(15,0xF7B6,[0x20,P&0xff,P>>8,0xEA],[0x95,0xE9,0xA0,0x03])
        else:
            assert T+len(tr)<=0xF758; w(15,T,tr,free=True)
            K=v['trk']
            tk,_=assemble(K,[('abs',0x20,T),('br',0xB0,'r'),[0x95,0x3C, 0x9D,0x5D,0x04],('label','r'),[0x60]])
            assert len(tk)<=11; w(14,K,tk,free=True)
            w(12,v['kill12'],[0x20,K&0xff,K>>8, 0xB0,0xFA, 0xEA,0xEA],[0xA9,0x00,0x95,0x3C,0x9D,0x5D,0x04])
            assert len(pk)<=17; w(15,P,pk,free=True)
            w(15,0xF7B4,[0x20,P&0xff,P>>8,0xEA],[0x95,0xE9,0xA0,0x03])
        el,L=assemble(v['eland'],[('label','e7'),('abs',0x20,T),('br',0xB0,'r'),('abs',0x4C,0x838D),
            ('label','e6'),('abs',0x20,T),('br',0xB0,'r'),('abs',0x4C,0x8393),('label','r'),[0x60]])
        o8=H+8*0x2000+(v['eland']-0x8000); assert all(b==0xFF for b in d[o8:o8+len(el)]); d[o8:o8+len(el)]=bytes(el)
        o8=H+8*0x2000+0x31A; assert d[o8:o8+6]==bytes([0x4C,0x8D,0x83,0x4C,0x93,0x83])
        d[o8:o8+6]=bytes([0x4C,L['e7']&0xff,L['e7']>>8, 0x4C,L['e6']&0xff,L['e6']>>8])
    if dst: open(dst,'wb').write(d)
    return bytes(d)
def ips(a,b):
    recs=[];i=0
    while i<len(a):
        if a[i]!=b[i]:
            j=i
            while j<len(a) and a[j]!=b[j]: j+=1
            recs.append((i,b[i:j])); i=j
        else: i+=1
    return b'PATCH'+b''.join(o.to_bytes(3,'big')+len(x).to_bytes(2,'big')+x for o,x in recs)+b'EOF'
def apply(rom,p):
    r=bytearray(rom); i=5
    while p[i:i+3]!=b'EOF':
        o=int.from_bytes(p[i:i+3],'big'); n=int.from_bytes(p[i+3:i+5],'big'); r[o:o+n]=p[i+5:i+5+n]; i+=5+n
    return bytes(r)
if __name__=='__main__':
    for ver in V:
        base=open(V[ver]['base'],'rb').read()
        pC=ips(base,build(ver,'C')); pP=ips(base,build(ver,'P'))
        assert apply(apply(base,pC),pP)==build(ver,'CP')==apply(apply(base,pP),pC)
        for c in ('C','P','CP'): build(ver,c,f'core_{ver}_{c}.nes')
        print(ver,'OK  core patch',len(pC),'bytes, pit patch',len(pP),'bytes; C+P combine in either order')
