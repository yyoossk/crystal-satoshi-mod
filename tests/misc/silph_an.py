import sys; sys.path.insert(0,'/home/claude/w/tools')
from lib import *
import mapdb_jp
import portmaps as PM
from portlib import Space
rom=bytearray(open(sys.argv[1],'rb').read())
TS=PM.Tilesets(rom,Space(rom))
ids=[('1F',(25,None))]
names=['%dF'%i for i in range(2,12)]+['Elev']
for i,n in enumerate(names):
    h=mapdb_jp.header(rom,26,26+i)
    a=attrs(rom,h); ts=rom[h+1]
    ev=parse_events(rom,a['scbank'],a['events'])
    bo=fo(a['blkbank'],a['blk']); co=TS.coll_off(ts)
    out=[]
    for _,w in ev['warps']:
        y,x=w[0],w[1]
        blk=rom[bo+(y//2)*a['w']+(x//2)]; q=(y%2)*2+(x%2)
        out.append('(%d,%d)->%d:%d b%02X q%d c%02X'%(x,y,w[3],w[4],blk,q,rom[co+4*blk+q]))
    print(n,'ts',ts,'w',a['w'],'|',' ; '.join(out))
