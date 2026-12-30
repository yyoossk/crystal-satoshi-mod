import sys; sys.path.insert(0,'/home/claude/w/tools')
from lib import *
rom=open(sys.argv[1],'rb').read()
G=0x94000
def hdr(g,n):
    gp=rom[G+2*(g-1)]|rom[G+2*(g-1)+1]<<8
    return fo(0x25,gp)+9*(n-1)
for spec in sys.argv[2:]:
    g,n=map(int,spec.split(':'))
    h=hdr(g,n); a=attrs(rom,h); ev=parse_events(rom,a['scbank'],a['events'])
    print('== %d:%d hdr %s scbank %02X events %04X scripts %04X'%(g,n,rom[h:h+9].hex(),a['scbank'],a['events'],a['scripts']))
    for o,w in ev['warps']: print(' warp y%d x%d -> #%d %d:%d'%(w[0],w[1],w[2],w[3],w[4]))
    for o,c in ev['coords']: print(' coord', c.hex())
    for o,bg in ev['bgs']: print(' bg', bg.hex())
    for o,ob in ev['objs']: print(' obj spr %02X y%d x%d mv%02X typ%02X ptr %04X flag %04X'%(ob[0],ob[1]-4,ob[2]-4,ob[3],ob[8],ob[9]|ob[10]<<8,ob[11]|ob[12]<<8))
