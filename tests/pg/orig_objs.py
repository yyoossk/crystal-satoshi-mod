import sys; sys.path.insert(0,'/home/claude/w/tools')
from lib import *
O=open('/home/claude/w/crystal/Pocket Monsters - Crystal Version (Japan).gbc','rb').read()
M=open('/tmp/pg/t145.gbc','rb').read()
G=0x94000
def hdr(rom,g,n):
    gp=rom[G+2*(g-1)]|rom[G+2*(g-1)+1]<<8
    return fo(0x25,gp)+9*(n-1)
for nm in sys.argv[1:]:
    g,n=mapid(nm); a=attrs(O,hdr(O,g,n)); ev=parse_events(O,a['scbank'],a['events'])
    print('==',nm,(g,n),'scbank %02X'%a['scbank'])
    for i,(_,o) in enumerate(ev['objs']):
        p=o[9]|o[10]<<8; so=fo(a['scbank'],p); same = O[so:so+24]==M[so:so+24]
        print('  #%d spr %02X (%d,%d) mv%02X rad%02X pal%02X sight%d ptr %04X flag %04X intact=%s  %s'%(i+1,o[0],o[2]-4,o[1]-4,o[3],o[4],o[7],o[8],p,o[11]|o[12]<<8,same,O[so:so+16].hex()))
