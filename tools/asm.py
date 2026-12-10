# tiny 6502 assembler: list of items: bytes, ('label',name), ('br',opcode,label), ('abs',opcode,label_or_addr)
def assemble(org,items):
    labels={}; pc=org
    for it in items:
        if isinstance(it,tuple) and it[0]=='label': labels[it[1]]=pc
        elif isinstance(it,tuple) and it[0]=='br': pc+=2
        elif isinstance(it,tuple) and it[0]=='abs': pc+=3
        else: pc+=len(it)
    out=[]; pc=org
    for it in items:
        if isinstance(it,tuple) and it[0]=='label': continue
        if isinstance(it,tuple) and it[0]=='br':
            t=labels[it[2]]; off=t-(pc+2); assert -128<=off<=127,(it,off); out+=[it[1],off&0xff]; pc+=2
        elif isinstance(it,tuple) and it[0]=='abs':
            t=labels[it[2]] if isinstance(it[2],str) else it[2]; out+=[it[1],t&0xff,t>>8]; pc+=3
        else: out+=list(it); pc+=len(it)
    return out,labels
