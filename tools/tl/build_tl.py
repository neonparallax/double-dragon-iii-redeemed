import sys, zlib, textwrap
sys.path.insert(0,'tl'); sys.path.insert(0,'.')
from lower import code, apply_font as _apply_font
from script import DIALOGUE
from asm import assemble
from build_screens import build_pair, DESC
from safewrap import wrap as safe_wrap
H=16
B=lambda bank: H+bank*0x2000            # file offset of an 8K PRG bank (128K layout)
W=28
TEXT_PAIR=8                              # new pair: bank16 = copy of bank12, bank17 = text
def enc(s): return bytes(code(c) for c in s)

def apply_font(r):
    _apply_font(r, H+0x20000+0x10000)    # font page = CHR $10000 (MMC3 R0/R1 = $40/$42 under the text split)

def dialogue_lines(k):
    s,t=DIALOGUE[k]
    L=safe_wrap(f'{s}: {t}',W,4)
    assert len(L)<=4,(k,L)
    return L

def build_text_bank():
    """bank 17 contents (mapped at $A000) and the 28x4 pointer table"""
    bank=bytearray(b'\xff'*0x2000); pos=0; ptrs=[]; cache={}
    def put(line):
        nonlocal pos
        if line in cache: return cache[line]
        b=bytes([len(line)])+enc(line)
        a=0xA000+pos; bank[pos:pos+len(b)]=b; pos+=len(b); cache[line]=a; return a
    blank=put(' ')
    for k in range(28):
        L=dialogue_lines(k)
        for i in range(4): ptrs.append(put(L[i]) if i<len(L) else blank)
    bank[0x1FFF]=TEXT_PAIR
    return bank,ptrs,pos

def build(base='jp_h.nes'):
    r=bytearray(open(base,'rb').read()); assert len(r)==H+0x40000
    apply_font(r)
    tb,ptrs,tused=build_text_bank()
    # pointer table at $8F95 (bank 12)
    o=B(12)+0x0F95
    for k,a in enumerate(ptrs): r[o+2*k]=a&0xff; r[o+2*k+1]=a>>8
    # stub in bank 12, in the old Japanese string area ($9075..$9765 now free)
    STUB=0x9075
    code_=bytes([0x48, 0xAD,0xFF,0xBF, 0x48, 0xA9,TEXT_PAIR, 0x20,0x1B,0xFF,
                         0xBA, 0xBD,0x02,0x01, 0x20,0xE5,0x8E,
                         0x68, 0x20,0x1B,0xFF, 0x68, 0xAA, 0xBD, (STUB+27)&0xff, (STUB+27)>>8, 0x60])
    dur=bytes(min(255,max(117,117+int(2.2*(sum(len(l) for l in dialogue_lines(k))-40)))) for k in range(28))
    assert len(code_)==27; code_=code_+dur
    r[B(12)+STUB-0x8000:B(12)+STUB-0x8000+len(code_)]=code_
    for i in range(B(12)+STUB-0x8000+len(code_), B(12)+0x1765): r[i]=0xFF
    # call site: $8EB3 JSR $8EE5 -> JSR STUB
    o=B(12)+0x0EB3; assert r[o:o+3]==bytes([0x20,0xE5,0x8E]); r[o+1]=STUB&0xff; r[o+2]=STUB>>8
    # draw the 4 text rows at rows 25-28 ($2322..) instead of 24-27: row 24 sits under the status-bar split
    o=B(12)+0x0EFD; assert r[o:o+2]==bytes([0xA9,0x02]); r[o+1]=0x22
    o=B(12)+0x0EB8; assert r[o:o+2]==bytes([0xA9,0x75]); r[o:o+2]=bytes([0xEA,0xEA])
    # A or B (either controller, new press) skips to the next box: $8EBD DEC $FA -> JSR SKIP
    # (DEC $FA / BNE $8EE4=RTS replaced by JSR SKIP / NOP; SKIP drops its return address while the box is still up)
    SK=0x90B0; sk=bytes([0xA5,0x97,0x05,0x98,0x29,0xC0,0xF0,0x04,0xA9,0x01,0x85,0xFA,0xC6,0xFA,0xF0,0x02,0x68,0x68,0x60])
    o=B(12)+SK-0x8000; assert r[o:o+len(sk)]==b'\xff'*len(sk); r[o:o+len(sk)]=sk
    o=B(12)+0x0EBD; assert r[o:o+4]==bytes([0xC6,0xFA,0xD0,0x23]); r[o:o+4]=bytes([0x20,SK&0xff,SK>>8,0xEA])
    # story screens -> pair 9
    P=bytes(r[H:H+0x20000])
    sb,patches,hp,rep,used=build_pair(P)
    for idx,ptr in patches.items():
        if not isinstance(idx,int): continue
        o=H+DESC+8*idx; r[o]=ptr&0xff; r[o+1]=ptr>>8; r[o+7]=9
    # Hiruko speech: intercept drawer indexes 3/4 at $F3E0; new code in the freed $F4B7 area
    desc2p=bytearray(r[H+DESC+8*6:H+DESC+8*6+8]); p2=patches['6_2P']; desc2p[0]=p2&0xff; desc2p[1]=p2>>8; desc2p[7]=9
    PROG='''[
        [0xC9,0x03],('br',0xF0,'hir'),[0xC9,0x04],('br',0xF0,'hir'),
        [0x0A,0xAA,0xBD,0x17,0xF4,0x4C,0xE5,0xF3],
        ('label','hir'),[0x38,0xE9,0x03,0x0A,0xAA],('abs',0xBD,'ptab'),[0x85,0x29],('abs',0xBD,'ptab1'),[0x85,0x2A],
        [0xAD,0xFF,0xBF,0x48,0xA9,0x09,0x20,0x1B,0xFF,0x20,0xEC,0xF3,0x68,0x20,0x1B,0xFF,0x60],
        ('label','ptab'),[hp[0]&0xff],('label','ptab1'),[hp[0]>>8,hp[1]&0xff,hp[1]>>8],
        # opening: 2-player version of the 'two years later' screen ($F65B LDA #$38 / JSR $F696 -> JSR sel)
        ('label','sel'),[0xA5,0x34],('br',0x30,'two'),[0xA9,0x38,0x4C,0x96,0xF6],
        ('label','two'),('abs',0x20,'cbx'),[0x4C,0x99,0xF6],
        ('label','cbx'),[0xA9,0x38,0x85,0x19,0xAD,0xFF,0xBF,0x48,0x20,0xE3,0xFC,0x20,0xCB,0xFE,
                         0xA5,0xA0,0x29,0xFB,0x85,0xA0,0x8D,0x00,0x20,0xA9,0x00,0x8D,0x01,0x20],
        [0xA9,DLO,0x85,0x29,0xA9,DHI,0x85,0x2A,0x4C,0x95,0xCB],
        ('label','desc'),list(desc2p)]'''
    DLO=DHI=0; code,L=assemble(0xF4B7,eval(PROG)); DLO=L['desc']&0xff; DHI=L['desc']>>8
    code,L=assemble(0xF4B7,eval(PROG)); code=bytes(code)
    o=B(15)+0x165B; assert r[o:o+5]==bytes([0xA9,0x38,0x20,0x96,0xF6]); r[o:o+5]=bytes([0x20,L['sel']&0xff,L['sel']>>8,0xEA,0xEA])
    o=B(15)+0x14B7; end=B(15)+0x1550
    assert len(code)<=end-o, len(code)
    r[o:o+len(code)]=code
    for i in range(o+len(code),end): r[i]=0xFF
    o=B(15)+0x13E0; assert r[o:o+3]==bytes([0x0A,0xAA,0xBD]); r[o:o+3]=bytes([0x4C,0xB7,0xF4])
    ending(r,P,sb,patches,used)
    return r,tb,tused,sb,rep

def ending(r,P,sb,patches,used):
    """Epilogues: Billy, Jimmy, Chin, Ranzou (Jimmy moved up from last). In a 2P game where the other brother
    has died (fighter flag $04D3 Billy / $04D4 Jimmy, bit 7 clear) Billy/Jimmy get the 'alone' screen.
    The fixed-bank list at $EFB8-$EFDF becomes a call into pair 9, where the logic and the two new
    descriptors live (all ending screens are in pair 9, so the descriptors stay mapped)."""
    F032,F035,CB95=0xF032,0xF035,0xCB95
    def prog(DB,DJ):
        return [
        ('label','end'),
        [0xAD,0xD3,0x04],('br',0x10,'sB'),                 # LDA Billy flag; BPL skip
        [0xA6,0x34],('br',0x10,'nB'),                      # LDX $34; BPL (1P) -> normal
        [0xAE,0xD4,0x04],('br',0x30,'nB'),                 # LDX Jimmy flag; BMI (alive) -> normal
        [0xA9,0x3B],('abs',0x20,'alt'),('abs',0x20,F035),('abs',0x4C,'sB'),
        ('label','nB'),[0xA9,0x3B],('abs',0x20,F032),
        ('label','sB'),
        [0xAD,0xD4,0x04],('br',0x10,'sJ'),                 # LDA Jimmy flag; BPL skip (always clear in 1P)
        [0xAE,0xD3,0x04],('br',0x30,'nJ'),                 # LDX Billy flag; BMI (alive) -> normal
        [0xA9,0x3C],('abs',0x20,'alt'),('abs',0x20,F035),('abs',0x4C,'sJ'),
        ('label','nJ'),[0xA9,0x3C],('abs',0x20,F032),
        ('label','sJ'),
        [0xAD,0xD6,0x04],('br',0x10,'sC'),[0xA9,0x3D],('abs',0x20,F032),
        ('label','sC'),
        [0xAD,0xD5,0x04],('br',0x10,'sR'),[0xA9,0x3E],('abs',0x20,F032),
        ('label','sR'),[0x60],
        # alt: like $CB76 (A = screen id) but with our own descriptor; same as the 2P opening's cbx
        ('label','alt'),[0x85,0x19,0xAD,0xFF,0xBF,0x48,0x20,0xE3,0xFC,0x20,0xCB,0xFE,
                         0xA5,0xA0,0x29,0xFB,0x85,0xA0,0x8D,0x00,0x20,0xA9,0x00,0x8D,0x01,0x20],
        [0xA2,DB&0xFF,0xA5,0x19,0xC9,0x3B,0xF0,0x02,0xA2,DJ&0xFF,0x86,0x29,0xA9,DB>>8,0x85,0x2A],('abs',0x4C,CB95),
        ('label','descB'),list(desc(9)),('label','descJ'),list(desc(10))]
    def desc(i):
        d=bytearray(P[DESC+8*i:DESC+8*i+8]); p=patches[f'{i}_alone']; d[0]=p&0xFF; d[1]=p>>8; d[7]=9; return d
    org=0x8000+used
    code,L=assemble(org,prog(0,0)); code,L2=assemble(org,prog(L['descB'],L['descJ'])); assert L==L2
    assert L['descB']>>8==L['descJ']>>8, 'descriptors must share a page'
    assert used+len(code)<0x3FFF; sb[used:used+len(code)]=bytes(code)
    # fixed bank: $EFB8 (after the treasure screen) -> switch to pair 9, JSR end, switch back, go on at $EFE0 (prophecy)
    o=B(15)+0x0FB8
    assert r[o:o+3]==bytes([0xAD,0xD3,0x04]) and r[B(15)+0x0FE0:B(15)+0x0FE2]==bytes([0xA9,0x3F])
    tr=bytes([0xAD,0xFF,0xBF,0x48,0xA9,0x09,0x20,0x1B,0xFF,0x20,L['end']&0xFF,L['end']>>8,0x68,0x20,0x1B,0xFF,0x4C,0xE0,0xEF])
    r[o:B(15)+0x0FE0]=tr+b'\xff'*(0x28-len(tr))

def expand(r,tb,sb):
    """128K -> 256K PRG: banks 0-15 as is, 16 = copy of 12, 17 = text, 18-29 free, 30-31 = copy of 14-15"""
    prg=bytes(r[H:H+0x20000]); chr_=bytes(r[H+0x20000:])
    bk=lambda n: prg[n*0x2000:(n+1)*0x2000]
    new=bytearray(prg)+bk(12)+tb+sb+b'\xff'*0x2000*10+bk(14)+bk(15)
    assert len(new)==0x40000
    hdr=bytearray(r[:H]); hdr[4]=16
    return bytes(hdr)+bytes(new)+chr_

if __name__=='__main__':
    r,tb,used,sb,rep=build()
    out=expand(r,tb,sb)
    for x in rep: print(x)
    open('tl/dd3_tl_test.nes','wb').write(out)
    print('text bytes used',used,'of 8191; crc',format(zlib.crc32(out[H:]),'08X'))

def variants():
    """translation only, + Redeemed (Core), + Redeemed + Pit Damage; all expanded to 256K PRG"""
    import build_core
    r,tb,used,sb,rep=build()
    out={'TL':expand(r,tb,sb)}
    for tag,comps in (('TL+C','C'),('TL+CP','CP')):
        d=build_core.build('JP',comps,base=bytes(r))
        out[tag]=expand(bytearray(d),tb,sb)
    out['TL+C Practice']=practice(out['TL+C'])
    return out

def practice(rom):
    """test build: tomb checkpoint, 8 starting continues, Mission 4 keeps your continues, debug keys on"""
    p=bytearray(rom)
    def put(bank,off,old,new):
        o=H+bank*0x2000+off; assert p[o:o+len(old)]==bytes(old),(bank,hex(off)); p[o:o+len(new)]=bytes(new)
    for b in (12,16): put(b,0x1DA1,[0x0B],[0x0E])           # Mission 5 checkpoint at the tomb
    put(13,0x1938,[0xEE,0x70,0x04],[0xEA,0xEA,0xEA])         # Mission 4 doesn't reset continues
    for b in (15,31): put(b,0x0276,[0x01],[0x08])            # 8 continues at start
    # Technos debug keys (while paused, controller 1): A = clear stage, Up/Down = defeat enemy 1/2,
    # Left = full health, Right = lose a life, B = ($4D3-6 = $80).  $FFF6 bit 7 turns them on;
    # the RTS at $A1F8 had cut off everything but A.
    for b in (15,31): put(b,0x1FF6,[0x00],[0x80])
    put(13,0x01F8,[0x60],[0xEA])
    put(13,0x01DC,[0xA5,0x99,0x29,0x10,0xF0,0x5D],[0xEA]*6)  # drop the extra-controller requirement: pause on controller 1 is enough
    return bytes(p)
