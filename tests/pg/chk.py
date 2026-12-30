import sys; sys.path.insert(0,'/home/claude/w/tools')
from lib import *
O=open('/home/claude/w/crystal/Pocket Monsters - Crystal Version (Japan).gbc','rb').read()
M=open('/tmp/pg/t145.gbc','rb').read()
G=0x94000
def hdr(rom,g,n):
    gp=rom[G+2*(g-1)]|rom[G+2*(g-1)+1]<<8
    return fo(0x25,gp)+9*(n-1)
def evs(rom,g,n):
    a=attrs(rom,hdr(rom,g,n)); return a, parse_events(rom,a['scbank'],a['events'])
# all warps in MOD -> reverse index
ngroups=26
warpsto={}
for g in range(1,ngroups+1):
    gp=M[G+2*(g-1)]|M[G+2*(g-1)+1]<<8
    nxt=M[G+2*g]|M[G+2*g+1]<<8 if g<ngroups else None
    cnt = ((nxt-gp)//9) if nxt and nxt>gp else 160
    for n in range(1,cnt+1):
        try:
            a,ev=evs(M,g,n)
            for _,w in ev['warps']: warpsto.setdefault((w[3],w[4]),set()).add((g,n))
        except Exception: pass
names=sys.argv[1:]
for nm in names:
    try: g,n=mapid(nm)
    except Exception as e: print(nm,'no id'); continue
    ao,eo=evs(O,g,n); am,em=evs(M,g,n)
    om=[(o[0],o[1]-4,o[2]-4,o[9]|o[10]<<8,o[11]|o[12]<<8) for _,o in eo['objs']]
    mm=[(o[0],o[1]-4,o[2]-4,o[9]|o[10]<<8,o[11]|o[12]<<8) for _,o in em['objs']]
    same = ao['scbank']==am['scbank']
    keep=[o for o in om if o in mm]
    print('%-26s %2d:%-3d scbank O%02X M%02X  objs O%d M%d same %d  reached-from %s'%(nm,g,n,ao['scbank'],am['scbank'],len(om),len(mm),len(keep),sorted(warpsto.get((g,n),[]))[:4]))
