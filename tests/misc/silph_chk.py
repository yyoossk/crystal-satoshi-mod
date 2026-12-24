import sys; sys.path.insert(0,'/home/claude/w/tools')
from lib import *
import mapdb_jp
import portmaps as PM
from portlib import Space
rom=bytearray(open(sys.argv[1],'rb').read())
TS=PM.Tilesets(rom,Space(rom))
for g,m in [(22,52),(23,36),(24,23),(25,10),(26,22),(26,23)]:
    h=mapdb_jp.header(rom,g,m); a=attrs(rom,h); ts=rom[h+1]
    ev=parse_events(rom,a['scbank'],a['events'])
    bo=fo(a['blkbank'],a['blk']); co=TS.coll_off(ts)
    out=[]
    for _,w in ev['warps']:
        y,x=w[0],w[1]; blk=rom[bo+(y//2)*a['w']+(x//2)]; q=(y%2)*2+(x%2)
        out.append('(%d,%d)->%d:%d b%02X q%d c%02X'%(x,y,w[3],w[4],blk,q,rom[co+4*blk+q]))
    # where are blocks 7c/7d/24
    pos=[(i%a['w'],i//a['w'],hex(rom[bo+i])) for i in range(a['w']*a['h']) if rom[bo+i] in (0x24,0x7c,0x7d)]
    print(g,m,'ts',ts,a['w'],a['h'],out,pos)
co=TS.coll_off(34)
for b in (0x24,0x7c,0x7d): print(hex(b),rom[co+4*b:co+4*b+4].hex())
co=TS.coll_off(36)
for b in (0x1d,0x1e): print('36',hex(b),rom[co+4*b:co+4*b+4].hex())
