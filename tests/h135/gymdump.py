import sys; sys.path.insert(0,'/home/claude/w/tools')
from lib import *
from evedit import MapEvents
from jpchar import decode
rom=bytearray(open(sys.argv[1],'rb').read())
def txt(b,a):
    o=fo(b,a)
    if rom[o]!=0: return None
    seg=rom[o+1:o+500]
    e=seg.index(0x57) if 0x57 in seg else 200
    return decode(bytes(seg[:e]))
seen=set()
def walk(b,a,depth=0,span=200):
    if (b,a) in seen or depth>3: return
    seen.add((b,a)); o=fo(b,a)
    i=o
    while i<o+span:
        op=rom[i]
        if op in (0x4C,0x4D,0x63,0x50,0x51,0x52):
            p=rom[i+1]|rom[i+2]<<8
            if 0x4000<=p<0x8000:
                t=txt(b,p)
                if t and len(t)>3 and (b,p) not in seen: seen.add((b,p)); print('  %02X:%04X op%02X'%(b,p,op), t.replace('\n',' / '))
        if op==0x04 and 0x20<=rom[i+1]<0x100:
            p=rom[i+2]|rom[i+3]<<8
            if 0x4000<=p<0x8000: walk(rom[i+1],p,depth+1)
        if op==0x90 and i>o+150: break
        i+=1
for g in sys.argv[2:]:
    me=MapEvents(rom,g); print('==',g)
    for ob,ref in me.objs[:1]:
        if ref[0]=='far': walk(ref[1],ref[2],span=260)
        else: walk(me.sb,ref[1],span=260)
